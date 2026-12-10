import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import URLError
from sauce_ai.catalog import CATALOG, reference_cases, STORIES
from sauce_ai.storage import Store
from sauce_ai.validation import validate_case, parse_response, executable
from sauce_ai.runner import prepare_run, read_junit, expand_cases, execute_run
from sauce_ai.gemini import generate


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.store=Store(self.root/'test.sqlite3')
        self.store.seed()

    def tearDown(self):
        self.tmp.cleanup()

    def approve(self,ids=None):
        self.store.review(ids or [c['id'] for c in self.store.cases()],
                          'test reviewer',semantic_confirmed=True)

    def test_reference_catalog_meets_minimum_and_contains_no_fake_ai_origin(self):
        cases=reference_cases()
        self.assertEqual(32,len([c for c in cases if c['suite']=='functional']))
        self.assertEqual(40,len(cases))
        self.assertEqual({'reference'},{c['origin'] for c in cases})
        for case in cases:
            validate_case(case)
        self.assertEqual({'functional','cross_browser','responsive','performance'},{c['suite'] for c in cases})

    def test_checkout_decision_table_covers_all_eight_conditions(self):
        cases=[c for k,c in CATALOG.items() if k.startswith('checkout_') and k[-3:].isdigit()]
        self.assertEqual(8,len(cases))
        self.assertEqual(7,len([c for c in cases if c['test_type']=='negative']))
        combinations={tuple(bool(c['test_data'][k]) for k in ('first_name','last_name','postal_code')) for c in cases}
        self.assertEqual(8,len(combinations))

    def test_drafts_and_unreviewed_semantics_are_blocked(self):
        with self.assertRaises(ValueError):
            prepare_run(self.store)
        with self.assertRaises(ValueError):
            self.store.review(['TC-LOGIN_VALID'],'Alice')
        with self.assertRaises(ValueError):
            self.store.review(['TC-LOGIN_VALID'],'',semantic_confirmed=True)

    def test_approved_plan_expands_real_browsers_and_screen_sizes(self):
        self.approve()
        with patch('sauce_ai.runner.REPORTS',self.root/'reports'):
            run=prepare_run(self.store)
            plan=json.loads((self.root/'reports'/run['id']/'plan.json').read_text())
        self.assertEqual(45,run['planned'])
        cross=[c for c in plan['executions'] if c['suite']=='cross_browser']
        self.assertEqual(6,len(cross))
        self.assertEqual({'chrome','firefox'},{c['browser'] for c in cross})
        self.assertEqual([[375,812],[768,1024],[1440,900]],
                         [c['viewport'] for c in plan['executions'] if c['suite']=='responsive'])

    def test_editing_case_removes_approval(self):
        self.approve(['TC-LOGIN_VALID'])
        case=next(c for c in self.store.cases() if c['id']=='TC-LOGIN_VALID')
        self.store.save_cases([dict(case,objective='Changed objective')])
        modified=next(c for c in self.store.cases() if c['id']=='TC-LOGIN_VALID')
        self.assertEqual('draft',modified['status'])
        self.assertNotIn('reviewer',modified)
        with self.assertRaises(ValueError):
            executable(modified)

    def test_changed_requirement_or_script_requires_new_review(self):
        self.approve(['TC-LOGIN_VALID'])
        case=next(c for c in self.store.cases() if c['id']=='TC-LOGIN_VALID')
        stories=copy.deepcopy(self.store.stories())
        stories[0]['criteria']['AC-01-1']='A different result.'
        with self.assertRaises(ValueError):
            executable(case,stories)
        changed=dict(CATALOG['login_valid'],expected_result='Changed contract')
        with patch.dict(CATALOG,{'login_valid':changed}):
            with self.assertRaises(ValueError):
                executable(case)

    def test_unknown_acceptance_criterion_and_wrong_script_data_are_rejected(self):
        for changes in ({'acceptance_criterion':'AC-INVENTED'}, {'test_data':{'username':'different'}},
                        {'automation_id':'hallucinated'}, {'steps':[]}, {'objective':None}):
            with self.subTest(changes=changes),self.assertRaises(ValueError):
                validate_case(dict(CATALOG['login_valid'],**changes))

    def test_parser_handles_fences_but_refuses_truncation_duplicates_and_wrong_types(self):
        case=dict(CATALOG['login_valid'])
        case['test_data']=json.dumps(case['test_data'])
        raw=json.dumps({'test_cases':[case]})
        self.assertEqual({'username':'standard_user','password':'secret_sauce'},
                         parse_response('```json\n'+raw+'\n```')[0]['test_data'])
        for raw in ('{"test_cases":[', '[]', '{}', 'null', json.dumps([case,case]),json.dumps([dict(case,steps='click')])):
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                parse_response(raw)

    def test_manual_case_cannot_be_executed_by_reusing_another_script(self):
        case=dict(CATALOG['login_valid'],id='TC-MANUAL',automation_id=None)
        self.store.save_cases([case])
        self.approve(['TC-MANUAL'])
        with self.assertRaises(ValueError):
            prepare_run(self.store,case_ids=['TC-MANUAL'])

    def test_selected_draft_or_wrong_suite_is_not_silently_ignored(self):
        self.approve(['TC-LOGIN_VALID'])
        for kwargs in ({'case_ids':['TC-LOGIN_VALID','TC-EMPTY_BOTH']},
                       {'suite':'responsive','case_ids':['TC-LOGIN_VALID']}, {'case_ids':['does-not-exist']}):
            with self.subTest(kwargs=kwargs),self.assertRaises(ValueError):
                prepare_run(self.store,**kwargs)

    def test_missing_junit_is_an_error_for_every_planned_execution(self):
        executions=expand_cases([dict(CATALOG['login_valid'])])
        results=read_junit(self.root/'absent.xml',executions)
        self.assertEqual(1,len(results))
        self.assertEqual('error',results[0]['status'])

    def test_junit_preserves_failure_error_skip_and_missing_results(self):
        executions=expand_cases([dict(CATALOG[k]) for k in ('login_valid','wrong_password','unknown_user','locked_user','empty_both')])
        ids=[c['execution_id'] for c in executions]
        xml='<testsuite>'
        for eid,tag in zip(ids,('','failure','error','skipped')):
            xml+=f'<testcase name="test[{eid}]" time="1.5">'+(f'<{tag} message="reason">details</{tag}>' if tag else '')+'</testcase>'
        xml+='</testsuite>'
        file=self.root/'junit.xml'
        file.write_text(xml)
        results=read_junit(file,executions)
        self.assertEqual(['passed','failed','error','skipped','error'],[r['status'] for r in results])

    def test_gemini_network_failure_does_not_create_reference_cases_as_generated(self):
        before=self.store.cases()
        with patch('sauce_ai.gemini.DATA',self.root/'data'),patch('sauce_ai.gemini.urlopen',side_effect=URLError('offline')):
            with self.assertRaises(ValueError):
                generate(self.store,'US-01',1,'test-key')
        self.assertEqual(before,self.store.cases())
        metadata=json.loads(next((self.root/'data'/'generations').glob('*/metadata.json')).read_text())
        self.assertEqual('error',metadata['status'])
        self.assertNotIn('test-key',json.dumps(metadata))

    def test_realistic_gemini_payload_is_saved_as_draft_with_provenance(self):
        case=dict(CATALOG['login_valid'])
        case['test_data']=json.dumps(case['test_data'])
        answer={'candidates':[{'finishReason':'STOP','content':{'parts':[{'text':json.dumps({'test_cases':[case]})}]}}]}
        class Response:
            def __enter__(self):
                import io
                return io.StringIO(json.dumps(answer))
            def __exit__(self,*args):
                pass
        with patch('sauce_ai.gemini.DATA',self.root/'data'),patch('sauce_ai.gemini.urlopen',return_value=Response()):
            cases=generate(self.store,'US-01',1,'test-key')
        self.assertEqual('gemini',cases[0]['origin'])
        saved=next(c for c in self.store.cases() if c['id']==cases[0]['id'])
        self.assertEqual('draft',saved['status'])
        self.assertTrue(saved['generation_id'])
        self.assertEqual(41,len(self.store.cases()))

    def test_truncated_gemini_finish_reason_is_rejected_even_if_json_parses(self):
        import io
        answer={'candidates':[{'finishReason':'MAX_TOKENS','content':{'parts':[{'text':'{"test_cases": []}'}]}}]}
        class Response:
            def __enter__(self): return io.StringIO(json.dumps(answer))
            def __exit__(self,*args): pass
        with patch('sauce_ai.gemini.DATA',self.root/'data'),patch('sauce_ai.gemini.urlopen',return_value=Response()),self.assertRaises(ValueError):
            generate(self.store,'US-01',1,'test-key')
        self.assertEqual(40,len(self.store.cases()))


if __name__=='__main__':
    unittest.main()
