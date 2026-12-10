'Structural validation, traceability, and automation contract checks.'
import hashlib
import json
import re
from .catalog import CATALOG, STORIES
from .config import SUITES, ROOT

FIELDS = ('id', 'user_story_id', 'objective', 'preconditions', 'test_data', 'steps',
          'expected_result', 'test_type', 'technique', 'acceptance_criterion', 'suite')
TECHNIQUES = ('equivalence_partitioning', 'boundary_value_analysis', 'decision_table',
              'state_transition', 'use_case', 'robustness')


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(',', ':')).encode()).hexdigest()


def story_digest(story_id, stories=STORIES):
    return digest(next(s for s in stories if s['id'] == story_id))


def automation_digest(aid):
    contract=CATALOG.get(aid)
    if contract is None:
        return digest(None)
    files=['sauce_ai/pages.py','sauce_ai/scenarios.py','tests/conftest.py',
           'tests/'+contract['suite']+'/test_'+contract['suite']+'.py']
    return digest({'contract':contract,'sources':{
        name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in files}})


def validate_stories(stories):
    if not isinstance(stories, list) or not stories:
        raise ValueError('The requirements list is empty.')
    ids = set()
    for s in stories:
        if not isinstance(s, dict):
            raise ValueError('A User Story must be an object.')
        if not re.fullmatch(r'US-\d{2}', str(s.get('id', ''))) or s['id'] in ids:
            raise ValueError('Invalid or duplicate User Story ID.')
        ids.add(s['id'])
        for field in ('title', 'story'):
            if not isinstance(s.get(field), str) or not s[field].strip():
                raise ValueError('Empty User Story field: ' + field)
        if not isinstance(s.get('criteria'), dict) or not s['criteria']:
            raise ValueError('Missing acceptance criteria.')
        if not all(isinstance(k,str) and isinstance(v,str) and v.strip() for k,v in s['criteria'].items()):
            raise ValueError('Criteria must map an ID to text.')
        if not isinstance(s.get('rules'), list) or not all(isinstance(v,str) for v in s['rules']):
            raise ValueError('Invalid business rules.')
    return stories


def validate_case(case, stories=STORIES):
    if not isinstance(case, dict):
        raise ValueError('A test case must be a JSON object.')
    for field in FIELDS:
        if field not in case:
            raise ValueError('Missing required field: ' + field)
    for field in set(FIELDS) - {'test_data', 'steps'}:
        if not isinstance(case[field], str) or not case[field].strip():
            raise ValueError('Empty or invalid text field: ' + field)
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,100}', case['id']):
        raise ValueError('Invalid test case ID.')
    story = next((s for s in stories if s['id'] == case['user_story_id']), None)
    if story is None or case['acceptance_criterion'] not in story['criteria']:
        raise ValueError('Unknown User Story or acceptance criterion.')
    if case['test_type'] not in ('positive', 'negative'):
        raise ValueError('test_type must be positive or negative.')
    if case['technique'] not in TECHNIQUES or case['suite'] not in SUITES:
        raise ValueError('Unknown technique or suite.')
    if not isinstance(case['test_data'], dict):
        raise ValueError('test_data must be a JSON object.')
    if not isinstance(case['steps'], list) or not case['steps'] or not all(isinstance(v,str) and v.strip() for v in case['steps']):
        raise ValueError('Missing or invalid steps.')
    aid = case.get('automation_id')
    if aid is not None and (not isinstance(aid,str) or aid not in CATALOG):
        raise ValueError('Unknown automation_id; use null for a manual test case.')
    if aid:
        contract = CATALOG[aid]
        for field in ('user_story_id','acceptance_criterion','test_data','test_type','suite'):
            if case[field] != contract[field]:
                raise ValueError('Mismatch with script ' + aid + ' : ' + field)
    return case


def parse_response(raw, stories=STORIES):
    raw = raw.strip()
    if raw.startswith('```'):
        raw = re.sub(r'^```(?:json)?\s*|\s*```$', '', raw)
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f'Invalid or truncated JSON: line {exc.lineno}, column {exc.colno}.') from exc
    cases = payload.get('test_cases') if isinstance(payload,dict) else payload
    if not isinstance(cases,list) or not cases:
        raise ValueError('The response must contain test_cases as a nonempty list.')
    seen = set()
    for case in cases:
        if isinstance(case,dict) and isinstance(case.get('test_data'),str):
            try:
                case['test_data'] = json.loads(case['test_data'])
            except json.JSONDecodeError as exc:
                raise ValueError('test_data contains invalid JSON.') from exc
        validate_case(case,stories)
        if case['id'] in seen:
            raise ValueError('Duplicate test case ID in the response.')
        seen.add(case['id'])
    return cases


def executable(case, stories=STORIES):
    validate_case(case, stories)
    if case.get('status') != 'approved' or not case.get('reviewer') or not case.get('reviewed_at'):
        raise ValueError('Test case not approved: ' + case['id'])
    if case.get('requirements_hash') != story_digest(case['user_story_id'],stories):
        raise ValueError('Requirements changed: a new review is required.')
    contract=CATALOG.get(case.get('automation_id'))
    if contract is None:
        raise ValueError('Manual test case without a script: ' + case['id'])
    if case.get('contract_hash') != automation_digest(case['automation_id']):
        raise ValueError('Automation source changed: a new review is required.')
    return case
