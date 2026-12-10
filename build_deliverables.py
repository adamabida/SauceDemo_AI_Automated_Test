"""Build the English report, diagram, and ten-minute presentation without dependencies."""
from pathlib import Path
import html
import json
from sauce_ai.catalog import CATALOG, STORIES

ROOT=Path(__file__).resolve().parent
DOCS=ROOT/'docs'
E=lambda value:html.escape(str(value))


def table(headers,rows):
    return '<table><thead><tr>'+''.join('<th>'+E(v)+'</th>' for v in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+E(v)+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table>'


def architecture():
    boxes=[(335,20,'Local interface / CLI','Selection, review, and history'),
           (25,145,'Requirements','Stories, criteria, and rules'),
           (335,145,'Gemini REST','Prompt and JSON output'),
           (645,145,'Validation and review','Structure, meaning, decision'),
           (335,270,'SQLite and audit','Cases, statuses, and hashes'),
           (335,390,'Plan and pytest','Four Selenium suites'),
           (645,390,'SauceDemo','Chrome and Firefox'),
           (25,390,'Reports','JUnit, screenshots, issues')]
    paths=['M335 52 H140 V145','M255 182 H335','M565 182 H645','M760 220 V305 H565','M450 340 V390','M565 428 H645','M335 428 H255']
    shapes=''.join(f'<path d="{p}" fill="none" stroke="#397f72" stroke-width="2.5" marker-end="url(#arrow)"/>' for p in paths)
    for x,y,title,subtitle in boxes:
        shapes+=f'<rect x="{x}" y="{y}" width="230" height="75" rx="7" fill="#edf5f2" stroke="#9cbcaf"/><text x="{x+115}" y="{y+29}" text-anchor="middle" font-size="18" font-weight="bold">{E(title)}</text><text x="{x+115}" y="{y+53}" text-anchor="middle" font-size="12" fill="#57716b">{E(subtitle)}</text>'
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 500" role="img" aria-label="Platform architecture"><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto"><path d="M0 0 L0 6 L8 3 Z" fill="#397f72"/></marker></defs><g font-family="Arial,sans-serif" fill="#163a36">'+shapes+'</g></svg>'


def report():
    pages=[]
    def add(title,body):pages.append((title,body))
    add('Intelligent test automation for SauceDemo',
        '<p class="kicker">Design and implementation report</p><p>ISTQB Software Testing Project<br>Faculty of Sciences of Sfax<br>Academic year 2026–2027</p>'
        '<h2>Objective</h2><p>Implement a platform that turns User Stories into structured black-box test cases with Gemini, supports review before execution, and runs reusable Python/Selenium scenarios against the SauceDemo standard catalogue.</p>'+
        table(['Component','Deliverable'],[('Requirements','6 User Stories with acceptance criteria and business rules'),('Test design','40 authored reference cases, including 32 distinct functional scenarios'),('Automation','4 suites and 45 planned executions including browser/viewport variants'),('Platform','English interface, Gemini generation, review, SQLite, audit, and reports'),('Documents','Report, JSON/CSV exports, and ten-minute presentation')])+
        '<h2>Verification status</h2><p>15 internal checks pass and pytest collects all 45 browser executions. The checkout journey was inspected separately in a browser. Live Gemini and Selenium attempts could not complete because the build environment prohibits network connections and local sockets. Browser execution and actual Gemini generation remain to be verified from a normal terminal.</p>'
        '<p>Authored cases have origin <code>reference</code> and a named assistant technical review. They are explicitly separate from actual Gemini output. No successful Selenium result or actual Gemini response is fabricated.</p>')
    add('Target application and requirements',
        '<p><a href="https://www.saucedemo.com/">SauceDemo</a> is a Web demonstration application. The standard journey covers signing in, browsing six products, managing a cart, and completing an order without real payment.</p>'+
        table(['Story','Customer need','Acceptance criteria'],[(s['id'],s['story'],', '.join(s['criteria'])) for s in STORIES])+
        '<h2>Scope and rules</h2><p>The nominal account is <code>standard_user</code>, using the published demo password <code>secret_sauce</code>. The <code>locked_out_user</code> account covers access refusal. Login fields and the three customer-information fields are mandatory.</p>'
        '<p>The reference tax is 8%, rounded to cents. Backpack and Bike Light produce a USD 39.98 subtotal, USD 3.20 tax, and USD 43.18 total. The separately observed Backpack journey displayed USD 29.99, USD 2.40, and USD 32.39.</p>'
        '<p>No test invents registration, maximum input lengths, postal-format validation, or a rule forbidding an empty cart. The dynamic catalogue and other accounts that simulate defects are outside the standard scope.</p>')
    add('Solution architecture',architecture()+table(['Module','Responsibility'],[
        ('catalog.py','Requirements and stable automation contracts'),('gemini.py','English prompt, REST API, schema, response checks, and provenance'),('validation.py / storage.py','Consistency checks, named review, hashes, SQLite, and audit'),('pages.py / scenarios.py','Selectors and interactions separated from business assertions'),('runner.py / tests/','Approved plans, four suites, JUnit parsing, and missing-result detection'),('server.py / web/','Local interface and execution tracking')])+
        '<p>The interface and CLI use the same services. Generation calls the LLM, while execution runs existing reviewed scripts. pytest and Selenium assertions supply the results. The launcher keeps its Linux virtual environment under the home cache so a shared-drive source folder does not need virtual-environment symlinks.</p>')
    sample={k:CATALOG['empty_password'][k] for k in ('id','user_story_id','objective','preconditions','test_data','steps','expected_result','test_type','technique','acceptance_criterion')}
    add('Gemini generation and review',
        '<h2>Prompt engineering</h2><p>Each request supplies one story, its criteria and rules, and the available script contracts. The prompt explicitly requests English natural-language fields and structured JSON. It covers positive/negative scenarios and relevant black-box techniques, prohibits undocumented constraints, and forbids claims that tests were executed or approved.</p>'
        '<p>The REST client uses the configured <code>gemini-flash-latest</code> model and <code>generateContent</code>. It requests a response schema, uses a timeout and bounded transient-error retries, and rejects truncated output, unknown references, inconsistent data, and unexpected case counts.</p>'
        '<h2>Reference case example</h2><pre>'+E(json.dumps(sample,ensure_ascii=False,indent=2))+'</pre>'
        '<h2>Approval</h2><p>A structurally valid Gemini response starts as a draft. A named reviewer compares its data, steps, and expected result against the script contract before approving or rejecting it. A valid JSON structure alone does not establish semantic correctness. Editing a case removes approval. Requirement or automation-source changes require review again.</p>')
    decisions=[]
    for bits in ('000','001','010','011','100','101','110','111'):
        c=CATALOG['checkout_'+bits]
        decisions.append(tuple('Present' if bit=='1' else 'Empty' for bit in bits)+(c['expected_result'],))
    add('Black-box test design',table(['Technique','Project example'],[
        ('Equivalence partitioning','Valid, unknown, and locked accounts; correct and incorrect passwords'),('Boundary values','Empty/nonempty required fields; cart item counts 0, 1, and 2'),('Decision tables','All eight combinations of customer-information field presence'),('State transitions','Sign out, cart changes, refresh, cancellation, and confirmation'),('Use cases and robustness','Complete journeys and repeated cart operations')])+
        '<h2>Customer-information decision table</h2>'+table(['First name','Last name','Postal code','Expected result'],decisions)+
        '<p>All eight combinations of the three binary conditions are covered. If multiple fields are empty, the error priority is first name, last name, then postal code. The 111 case is positive; the other seven cases are negative. This does not imply exhaustive coverage of every possible input string or every application behavior.</p>')
    add('Automation and test suites',table(['Suite','Cases','Executions','Check'],[
        ('Functional',32,32,'Positive and negative business outcomes'),('Cross-browser',3,6,'Three journeys on Chrome and Firefox'),('Responsive',1,3,'375×812, 768×1024, and 1440×900 CSS pixels'),('Performance and robustness',4,4,'Two timing checks and two repeated-operation checks'),('Total',40,45,'Four separate pytest suite folders')])+
        '<h2>Reusable scripts</h2><p>Page Objects centralize data-test selectors, interactions, and explicit waits. Scenario functions implement independent business assertions. Parametrized tests produce distinct case/variant identifiers. Fresh browser sessions isolate cart state and cookies between executions.</p>'
        '<h2>Responsive and browser coverage</h2><p>Cross-browser runs require both Chrome and Firefox. Responsive checks verify the actual CSS width, horizontal overflow, and usable controls throughout checkout. They do not constitute a complete accessibility audit.</p>'
        '<h2>Timing and robustness</h2><p>Default login and checkout budgets are 15 and 30 seconds. They are configurable local exploratory targets, not Sauce Labs SLAs. Measurements include browser and network time. Three add/remove cycles and three cart refreshes check consistency at low volume. This is not server load testing.</p>'
        '<h2>Reporting</h2><p>Each run retains its approved plan, log, JUnit XML, case exports, and HTML/JSON results. Failures capture screenshots when a browser is available. Missing results become errors, and skipped tests prevent an entirely successful status. Reported anomalies remain potential issues until their cause is investigated.</p>')
    add('Verification and submission preparation',table(['Check','Actual observation'],[
        ('Internal workflow tests','15 passed, including validation, review, provenance, mock-response handling, and JUnit parsing'),('pytest collection','45 executions collected, including 32 distinct functional scenarios'),('Browser inspection','Login, cart, required first-name error, overview, and order confirmation inspected'),('Live Selenium','Blocked during setup before browser startup: local sockets prohibited'),('Live Gemini','Network connection blocked; no actual generated cases'),('Local interface','Syntax checked; live server startup blocked by the socket restriction')])+
        '<h2>Complete live validation</h2><ol><li>Run <code>bash start.sh</code> without sudo and open <code>http://127.0.0.1:8765</code>.</li><li>Generate actual English Gemini cases and retain their provenance.</li><li>Review and approve cases, then run all four suites.</li><li>Investigate failures and update this report and the final slide with actual outcomes.</li></ol>'
        '<h2>Reference repository</h2><p>The <a href="https://github.com/sami02042005/intelligent-software-testing-ai">reference repository</a> supplied an example of service separation, an automation registry, and Page Objects. Its To-Do scenarios do not apply to SauceDemo. This project rewrites the target requirements, selectors, and assertions. See THIRD_PARTY.md for attribution.</p>'
        '<h2>Sources</h2><p>Assignment: Project 26-27.pdf, Faculty of Sciences of Sfax, Software Testing, 2026–2027, pages 1–2. Technical sources: <a href="https://ai.google.dev/api/generate-content">Gemini generateContent</a>, <a href="https://ai.google.dev/gemini-api/docs/structured-output">structured output</a>, and <a href="https://www.selenium.dev/documentation/selenium_manager/">Selenium Manager</a>.</p>')
    cases=list(CATALOG.values())
    for offset in range(0,len(cases),20):
        add(f'Appendix: cases {offset+1}–{min(offset+20,len(cases))}',
            '<p>The JSON and CSV exports contain every required field and its review decision. These IDs connect requirements, scripts, and results.</p>'+
            table(['Case ID','Story / criterion','Type / technique'],[(c['id'],c['user_story_id']+' / '+c['acceptance_criterion'],c['test_type']+' / '+c['technique']) for c in cases[offset:offset+20]])+
            '<p>Origin: authored reference, assistant technical review. Actual Gemini outputs receive origin gemini, model details, and a generation ID.</p>')
    css='''@page{size:A4;margin:18mm}*{box-sizing:border-box}body{font:13px/1.6 Arial,sans-serif;color:#1c343b;background:#edf1f2;margin:0}section{max-width:900px;min-height:1100px;margin:22px auto;padding:54px;background:white;page-break-after:always}section:last-child{page-break-after:auto}h1{font-size:29px;line-height:1.2;color:#174e46;margin:8px 0 30px}h2{font-size:18px;color:#174e46;margin:24px 0 8px}table{border-collapse:collapse;width:100%;font-size:11px;margin:15px 0}th,td{text-align:left;padding:8px;border:1px solid #cbd9d5;vertical-align:top}th{background:#e5efeb}pre{font:10px/1.45 monospace;white-space:pre-wrap;background:#f1f5f3;padding:16px}code{font-size:.9em}a{color:#176a5b}.folio,.kicker{font-size:10px;letter-spacing:1px;color:#6b827d}.folio{border-bottom:1px solid #d0dcd8;padding-bottom:10px}svg{width:100%;height:auto}@media print{body{background:white}section{padding:0;min-height:0;margin:0;max-width:none}h1{font-size:25px}h2{font-size:16px}table{font-size:10px}pre{font-size:9px}tr{page-break-inside:avoid}svg{max-height:330px}a{text-decoration:none;color:inherit}}'''
    doc='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Sauce AI project report</title><style>'+css+'</style></head><body>'
    for index,(title,body) in enumerate(pages,1):doc+=f'<section><div class="folio">SAUCE AI / ISTQB PROJECT / {index:02d}</div><h1>{E(title)}</h1>{body}</section>'
    (DOCS/'report_english.html').write_text(doc+'</body></html>',encoding='utf-8')


def presentation():
    slides=[
        ('Intelligent software testing',30,'<p class="lead">Target application: SauceDemo</p><p>ISTQB software testing project<br>Faculty of Sciences of Sfax</p><p class="sub">Python, Gemini, and Selenium</p>',
         'Our project automates the workflow from requirements to tests for a Web application. Gemini proposes structured test cases. After review, Selenium executes reusable scripts against SauceDemo.'),
        ('SauceDemo: a shopping journey',45,'<div class="columns"><div><h2>Features</h2><ul><li>Sign in and sign out</li><li>Browse and sort products</li><li>Add and remove cart items</li><li>Enter information and confirm an order</li></ul></div><div><h2>Scope</h2><p>Standard catalogue<br>Published demo accounts<br>No real payment</p></div></div>',
         'SauceDemo gives us a complete journey that is straightforward to explain. We use the standard catalogue and published demo accounts. Registration and bank payment are outside this scope.'),
        ('Requirements define the assertions',60,'<p class="lead">US-04: enter customer information to continue</p>'+table(['Acceptance criterion','Observable result'],[('First name, last name, and postal code required','Error for the first missing field'),('All three fields present','Order overview opens'),('Cancel','Cart returns without losing items')]),
         'A User Story describes a user need. Acceptance criteria tell us how to recognize a correct result. Our tests check concrete messages, pages, and values, rather than merely clicking controls. Each case links to a story and a criterion.'),
        ('A modular architecture',75,architecture(),
         'Requirements feed the prompt. Gemini returns JSON cases. Validation checks structure and references. Review compares case meaning with the script contract. SQLite stores cases and decisions. The runner prepares an approved plan, pytest executes Selenium scenarios, and JUnit supplies report results.'),
        ('Gemini proposes structured cases',60,'<div class="columns"><div><h2>Inputs</h2><p>User Story<br>Acceptance criteria<br>Business rules<br>Expected output schema</p></div><div><h2>Outputs</h2><p>Objective and preconditions<br>Data and steps<br>Expected result<br>Technique and criterion</p></div></div><p class="sub">The prompt requires English JSON content and documented constraints</p>',
         'We build a prompt for one feature at a time. It asks for relevant positive and negative scenarios and black-box techniques. A schema helps structure the response, but the software still validates it. Key, quota, network, or truncated-output errors remain visible and never produce fabricated Gemini cases.'),
        ('Review authorizes execution',60,table(['State','Rule'],[('Draft','Every AI response starts here'),('Approved','Named reviewer compares the case with the contract'),('Rejected','Inconsistent or out-of-scope case'),('After a change','Review again before execution')])+'<p class="sub">An automation_id maps the case to an existing script</p>',
         'Correct JSON is not enough. Review checks data, steps, and expected results against actual assertions. Required contract fields must match exactly. A new scenario without a script remains manual. Source and requirement hashes prevent reuse of outdated approvals.'),
        ('Black-box test design techniques',60,table(['Technique','Example'],[('Equivalence partitioning','Valid, unknown, and locked accounts'),('Boundary values','Empty/nonempty fields and cart counts 0/1/2'),('Decision table','8 combinations of customer-information fields'),('State transitions','Login, cancellation, and order confirmation')]),
         'Equivalence partitions group inputs expected to behave similarly. Boundaries cover empty versus nonempty required inputs and cart cardinality. Three binary field-presence conditions produce eight combinations: seven refusals and one successful continuation. State transitions check changes between application states. We do not invent undocumented maximum lengths.'),
        ('Four test suites',60,table(['Suite','Planned executions','Check'],[('Functional',32,'Positive and negative business scenarios'),('Cross-browser',6,'3 journeys on Chrome and Firefox'),('Responsive',3,'3 CSS viewport sizes'),('Performance and robustness',4,'Timings and cart consistency')])+'<p class="sub">40 reference cases produce 45 planned variant executions</p>',
         'There are 32 distinct functional cases, exceeding the required minimum of 20 independently of browser variants. Responsive sizes are 375 by 812, 768 by 1024, and 1440 by 900 CSS pixels. Performance checks use configurable local budgets at low volume, rather than measuring server load capacity.'),
        ('Platform demonstration',90,'<ol><li>Open a story and its criteria</li><li>Preview the prompt and generate cases</li><li>Compare a case with its contract and approve it</li><li>Run approved tests</li><li>Inspect the report, log, and potential issues</li></ol>',
         'Prepare the demonstration in a normal terminal before the oral. Show an actual Gemini request and the saved provenance. Review a case with a named reviewer. Run a small selection to fit 90 seconds, then show a complete suite report prepared earlier. If the API fails, show its actual error and keep reference cases clearly distinct from Gemini cases.'),
        ('Verification status',60,table(['Check','Observed result'],[('Internal checks','15 tests pass'),('pytest collection','45 browser executions collected'),('Site inspection','Checkout journey inspected'),('Live Selenium and Gemini','Complete validation in a normal terminal')])+'<p class="sub">The build environment blocks local sockets and API connections</p>',
         'Internal checks pass and pytest recognizes all planned scenarios. Live Selenium startup was blocked before browser launch because local sockets are prohibited. Gemini could not connect. After running locally, replace this slide with actual outcomes and explain any issues found. Collection and mocked-response checks are not evidence of successful browser execution or actual Gemini generation.')
    ]
    css='''*{box-sizing:border-box}body{font-family:Arial,sans-serif;background:#102d33;color:#183e3b;margin:0}main{height:calc(100vh - 62px);display:flex;align-items:center;justify-content:center;padding:20px}.slide{display:none;background:#fafcfb;width:min(1240px,100%);height:min(700px,100%);padding:50px 60px;overflow:auto}.slide.active{display:block}.cover{background:#c7ebdb}.kicker{font-size:13px;letter-spacing:2px;color:#568279;margin:0 0 20px}h1{font-size:42px;font-weight:600;line-height:1.15;margin:0 0 35px;letter-spacing:-1px}h2{font-size:26px;margin:0 0 18px}.cover h1{font-size:58px;max-width:850px;margin-top:55px}.lead{font-size:27px}p,li{font-size:23px;line-height:1.7}ul,ol{padding-left:30px}li{margin:10px 0}.sub{font-size:19px;color:#628279;margin-top:25px}.columns{display:grid;grid-template-columns:1fr 1fr;gap:60px}table{border-collapse:collapse;width:100%;font-size:22px;line-height:1.4}th,td{text-align:left;border-bottom:1px solid #c5d9d1;padding:14px 10px}th{color:#256c5a;background:#eef5f1}svg{height:400px;width:100%}footer{height:62px;display:flex;gap:15px;align-items:center;justify-content:center;color:#b7d6d0;font-size:13px}button{font:inherit;background:#21464b;color:#dff3eb;border:1px solid #40656a;padding:9px 16px;cursor:pointer;border-radius:5px}#notes{position:fixed;left:10%;right:10%;bottom:85px;max-height:35vh;overflow:auto;background:#fff7df;color:#443b20;padding:25px;box-shadow:0 0 40px #102d3399;font-size:18px;line-height:1.7}#notes[hidden]{display:none}@media(max-width:800px){.slide{padding:30px}h1{font-size:30px}.cover h1{font-size:40px}p,li,table{font-size:18px}.columns{gap:25px}.slide{height:100%}svg{height:330px}}@media print{@page{size:landscape;margin:0}body{background:white}main{display:block;height:auto;padding:0}.slide{display:block!important;page-break-after:always;width:100%;height:100vh;padding:45px}footer,#notes{display:none}}'''
    doc='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Sauce AI presentation</title><style>'+css+'</style></head><body><main>'
    notes='# Ten-minute presentation notes\n\nOpen presentation_english.html in a browser. Arrow keys navigate, N shows notes, F toggles fullscreen.\n\n'
    elapsed=0
    for index,(title,duration,body,cue) in enumerate(slides):
        doc+=f'<section class="slide {"active cover" if index==0 else ""}" data-duration="{duration}"><p class="kicker">ISTQB PROJECT / SAUCEDEMO</p><h1>{E(title)}</h1>{body}<template class="notes">{E(cue)}</template></section>'
        fmt=lambda n:f'{n//60:02d}:{n%60:02d}'
        notes+=f'## Slide {index+1}: {title}\n\n{fmt(elapsed)}–{fmt(elapsed+duration)} ({duration} seconds).\n\n{cue}\n\n'
        elapsed+=duration
    assert elapsed==600
    doc+='</main><aside id="notes" hidden></aside><footer><button id="prev">←</button><span id="counter">1 / 10</span><button id="next">→</button><button id="toggle-notes">N: Notes</button><button id="fullscreen">F: Fullscreen</button><span>Arrow keys: navigate / total duration: 10 min</span></footer>'
    doc+='''<script>const slides=[...document.querySelectorAll('.slide')];let index=0;function show(n){index=Math.max(0,Math.min(slides.length-1,n));slides.forEach((s,i)=>s.classList.toggle('active',i===index));document.getElementById('counter').textContent=(index+1)+' / '+slides.length;document.getElementById('notes').textContent='Suggested time: '+slides[index].dataset.duration+' s. '+slides[index].querySelector('.notes').content.textContent;}function notes(){const n=document.getElementById('notes');n.hidden=!n.hidden;}function full(){if(document.fullscreenElement)document.exitFullscreen();else document.documentElement.requestFullscreen().catch(()=>{});}document.getElementById('prev').onclick=()=>show(index-1);document.getElementById('next').onclick=()=>show(index+1);document.getElementById('toggle-notes').onclick=notes;document.getElementById('fullscreen').onclick=full;document.addEventListener('keydown',e=>{if(['ArrowRight','PageDown',' '].includes(e.key)){e.preventDefault();show(index+1);}if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();show(index-1);}if(e.key.toLowerCase()==='n')notes();if(e.key.toLowerCase()==='f')full();});show(0);</script></body></html>'''
    (DOCS/'presentation_english.html').write_text(doc,encoding='utf-8')
    notes+='''## Questions to prepare

- **Why black-box testing?** Tests start from requirements and observable behavior, without using SauceDemo source code.
- **Why validate structured JSON?** Correct formatting does not guarantee a meaningful scenario or a correct script mapping.
- **Does the AI write Python that is automatically executed?** It proposes structured cases. Reviewed scripts implement automation; a new unmapped case stays manual.
- **Case versus execution?** One case may run on two browsers or three viewport sizes. The 32 functional cases are distinct regardless of variants.
- **Should a negative test fail?** No. It passes when the application correctly rejects invalid input with the expected response.
- **Why Page Objects?** They centralize selectors and reusable interactions separately from business assertions.
- **Why explicit waits?** They wait for observable conditions rather than guessing a fixed delay.
- **Why a fresh session?** It isolates carts, cookies, and errors between tests.
- **How are amounts checked?** Decimal arithmetic independently sums item prices, calculates 8% tax rounded to cents, and checks the total.
- **Can a missing result pass?** No. The runner records an error and retains the log.
- **Does a failed assertion prove an application defect?** It requires investigation using logs and screenshots; environment or test errors may explain it.
- **Is this load testing?** No. It measures individual journeys and limited repeated operations against local time budgets.
- **What comes from the reference repository?** Service separation, the registry, suite organization, and Page Object design. Requirements, selectors, and assertions target SauceDemo. See THIRD_PARTY.md.
'''
    (DOCS/'presentation_notes.md').write_text(notes,encoding='utf-8')


if __name__=='__main__':
    DOCS.mkdir(exist_ok=True)
    (DOCS/'architecture.svg').write_text(architecture(),encoding='utf-8')
    report()
    presentation()
    print('English report, diagram, slides, and speaking notes generated.')
