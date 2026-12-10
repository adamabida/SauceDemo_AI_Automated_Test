'Approved execution plans, isolated pytest runs, and reports from actual results.'
import csv
import html
import io
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import uuid
import xml.etree.ElementTree as ET
from collections import Counter
from .config import ROOT, REPORTS, SUITES
from .storage import now
from .validation import executable


def expand_cases(cases,browser='chrome'):
    expanded=[]
    for case in cases:
        variants=[(browser,None)]
        if case['suite']=='cross_browser':
            variants=[('chrome',None),('firefox',None)]
        elif case['suite']=='responsive':
            variants=[(browser,v) for v in case['test_data']['viewports']]
        for name,viewport in variants:
            eid=case['id']+'-'+name+('-'+str(viewport[0]) if viewport else '')
            expanded.append(dict(case,browser=name,viewport=viewport,execution_id=eid))
    return expanded


def prepare_run(store,suite='all',browser='chrome',case_ids=None,headed=False):
    if suite not in ('all',)+SUITES or browser not in ('chrome','firefox'):
        raise ValueError('Invalid suite or browser.')
    cases=store.cases()
    if case_ids is not None:
        if not case_ids or not set(case_ids).issubset({c['id'] for c in cases}):
            raise ValueError('Unknown or empty test case selection.')
        cases=[c for c in cases if c['id'] in case_ids]
        if suite!='all' and any(c['suite']!=suite for c in cases):
            raise ValueError('The selection contains a case from another suite.')
    else:
        cases=[c for c in cases if c.get('status')=='approved' and (suite=='all' or c['suite']==suite)]
    if not cases:
        raise ValueError('No approved test cases. Review them before execution.')
    for case in cases:
        executable(case,store.stories())
    rid=time.strftime('%Y%m%dT%H%M%S',time.gmtime())+'-'+uuid.uuid4().hex[:8]
    directory=REPORTS/rid
    directory.mkdir(parents=True,exist_ok=False)
    executions=expand_cases(cases,browser)
    plan={'id':rid,'created_at':now(),'stories':store.stories(),'executions':executions}
    (directory/'plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
    run={'id':rid,'started_at':now(),'suite':suite,'browser':browser,'headed':bool(headed),
         'status':'running','planned':len(executions),'results':[],'counts':{},'target':'https://www.saucedemo.com/'}
    store.save_run(run)
    return run


def read_junit(path,executions):
    by_id={c['execution_id']:c for c in executions}
    results=[]
    seen=set()
    if Path(path).exists():
        try:
            root=ET.parse(path).getroot()
        except ET.ParseError:
            root=ET.Element('invalid')
        for test in root.iter('testcase'):
            props={p.get('name'):p.get('value','') for p in test.iter('property')}
            eid=props.get('execution_id')
            if not eid:
                eid=next((key for key in by_id if '['+key+']' in test.get('name','')),None)
            status='passed'
            message=''
            for tag,kind in [('error','error'),('failure','failed'),('skipped','skipped')]:
                node=test.find(tag)
                if node is not None:
                    status=kind
                    message=(node.get('message','')+'\n'+(node.text or '')).strip()
                    break
            if eid in seen:
                                                                                        
                                                                                          
                status='error'
                message='Duplicate JUnit result. '+message
            if eid:
                seen.add(eid)
            spec=by_id.get(eid,{})
            try:
                seconds=float(test.get('time','0'))
            except ValueError:
                seconds=0.0
                status='error'
            results.append({'execution_id':eid or test.get('name','unknown'),'case_id':spec.get('id'),
                'automation_id':spec.get('automation_id'),'suite':spec.get('suite','collection'),
                'browser':spec.get('browser',props.get('browser','')),'viewport':spec.get('viewport'),
                'status':status,'seconds':seconds,'message':message[:12000],
                'screenshot':props.get('screenshot',''),'properties':props})
    for eid in by_id.keys()-seen:
        c=by_id[eid]
        results.append({'execution_id':eid,'case_id':c['id'],'automation_id':c['automation_id'],
            'suite':c['suite'],'browser':c['browser'],'viewport':c['viewport'],'status':'error','seconds':0,
            'message':'No JUnit result: test not executed or process interrupted. See execution.log.',
            'screenshot':'','properties':{}})
    return results


def csv_text(cases):
    stream=io.StringIO(newline='')
    fields=['id','user_story_id','objective','preconditions','test_data','steps','expected_result',
            'test_type','technique','acceptance_criterion','suite','automation_id','origin','status','reviewer','reviewed_at']
    writer=csv.DictWriter(stream,fieldnames=fields,extrasaction='ignore')
    writer.writeheader()
    for case in cases:
        row=dict(case)
        for key in ('test_data','steps'):
            row[key]=json.dumps(row.get(key),ensure_ascii=False)
                                                                                   
        writer.writerow({k:("'"+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v) for k,v in row.items()})
    return '\ufeff'+stream.getvalue()


def report_html(run):
    esc=lambda value:html.escape(str(value))
    rows=[]
    for r in run['results']:
        shot=r.get('screenshot','')
        link=f'<a href="{esc(shot)}">Capture</a>' if shot and Path(shot).name==shot else ''
        rows.append('<tr><td>'+esc(r['execution_id'])+'</td><td>'+esc(r['browser'])+'</td><td>'+esc(r.get('viewport') or 'desktop')+
                    '</td><td class="'+esc(r['status'])+'">'+esc(r['status'])+'</td><td>'+f"{r['seconds']:.2f}"+
                    '</td><td><details><summary>Details</summary><pre>'+esc(r['message'])+'</pre></details>'+link+'</td></tr>')
    return '''<!doctype html><html lang="en"><meta charset="utf-8"><title>Execution report</title>
    <style>body{font:15px system-ui;margin:40px;color:#102234}h1{font-size:30px}table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #ddd;padding:12px;text-align:left;vertical-align:top}pre{white-space:pre-wrap;max-width:600px}.passed{color:#087b68}.failed,.error{color:#b52c3b}a{color:#175ba1}</style>
    <h1>SauceDemo report</h1>'''+f'<p>Execution {esc(run["id"])} · {esc(run["started_at"])} · status: <b>{esc(run["status"])}</b></p>'+\
    f'<p>Actual pytest/Selenium results : {esc(run["counts"])}. pytest exit code : {esc(run.get("pytest_exit_code"))}.</p>'+\
    '<p>A failure indicates a potential issue to investigate; a setup error may be caused by the environment.</p>'+\
    '<table><thead><tr><th>Test</th><th>Browser</th><th>Viewport</th><th>Result</th><th>Seconds</th><th>Diagnostic</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></html>'


def execute_run(store,run):
    directory=REPORTS/run['id']
    plan=json.loads((directory/'plan.json').read_text(encoding='utf-8'))
    suites=sorted({c['suite'] for c in plan['executions']})
    command=[sys.executable,'-m','pytest','-q','--tb=short','--plan',str(directory/'plan.json'),
             '--junitxml',str(directory/'junit.xml')]
    if run.get('headed'):
        command.append('--headed')
    command.extend('tests/'+s for s in suites)
    env=dict(os.environ,RUN_DIRECTORY=str(directory),PYTHONUNBUFFERED='1')
    started=time.perf_counter()
    returncode=-1
    try:
        with (directory/'execution.log').open('w',encoding='utf-8') as log:
            process=subprocess.Popen(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,
                                     start_new_session=os.name!='nt')
            try:
                returncode=process.wait(timeout=1200)
            except subprocess.TimeoutExpired:
                if os.name!='nt':
                    os.killpg(process.pid,signal.SIGTERM)
                else:
                    process.kill()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    if os.name!='nt':
                        os.killpg(process.pid,signal.SIGKILL)
                    else:
                        process.kill()
                    process.wait()
                log.write('\nMaximum execution time of 20 minutes exceeded.\n')
    except OSError as exc:
        (directory/'execution.log').write_text(type(exc).__name__+': '+str(exc),encoding='utf-8')
    results=read_junit(directory/'junit.xml',plan['executions'])
    counts=dict(Counter(r['status'] for r in results))
    status='passed'
    if returncode not in (0,1) or counts.get('error'):
        status='error'
    elif counts.get('failed'):
        status='failed'
    elif returncode!=0:
        status='error'
    elif counts.get('skipped'):
        status='incomplete'
    run.update(status=status,finished_at=now(),seconds=round(time.perf_counter()-started,3),
               pytest_exit_code=returncode,results=results,counts=counts)
    run['anomalies']=[{'execution_id':r['execution_id'],'classification':
        'potential issue to investigate' if r['status']=='failed' else 'test or environment error',
        'message':r['message']} for r in results if r['status'] in ('failed','error')]
    (directory/'results.json').write_text(json.dumps(run,ensure_ascii=False,indent=2),encoding='utf-8')
    (directory/'report.html').write_text(report_html(run),encoding='utf-8')
    (directory/'cases.json').write_text(json.dumps(plan['executions'],ensure_ascii=False,indent=2),encoding='utf-8')
    (directory/'cases.csv').write_text(csv_text(plan['executions']),encoding='utf-8')
    store.save_run(run)
    return run
