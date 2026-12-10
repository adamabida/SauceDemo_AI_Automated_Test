# Assignment compliance

| PDF requirement | Implementation | Verification status |
|---|---|---|
| One Web or mobile application | SauceDemo Web, standard catalogue | Checkout journey inspected in a browser |
| Application features | Login, catalogue, sorting, cart, customer information, confirmation | Described in report and stories |
| User Stories and acceptance criteria | Six stories and explicit criterion IDs in `catalog.py` | Structure and references checked |
| Constraints and business rules | Rules stored with each story | No undocumented length or postal-format limits |
| Architecture and responsibilities | Diagram, report, README module table | Compared with source code |
| LLM generation module | `gemini.py`, requested Gemini model, `.env` key | Response handling tested with mocks; live network access blocked |
| Prompt engineering | English per-story prompt and response schema | Preview and stored prompt supported |
| Positive and negative scenarios | 32 distinct functional cases | Collected; browser execution not verified here |
| Equivalence partitioning | Valid, unknown, locked accounts; correct/incorrect passwords | Contract mappings checked |
| Boundary values | Empty/nonempty fields; cart counts 0/1/2 | No invented maximum length |
| Business-condition combinations | Eight first-name/last-name/postal-code combinations | Completeness checked internally |
| State transitions | Logout, cart refresh, cancellation, confirmation | Assertions implemented |
| Ten minimum case fields | ID, story, objective, preconditions, data, steps, expected result, type, technique, criterion | Strict validation and rejection tests |
| Structured JSON or CSV | Case exports and per-run exports | 40 English references exported in both formats |
| Review before automation | Draft/approved/rejected, named reviewer, audit, hashes | Unapproved and changed cases blocked |
| Python and Selenium | Page Objects and scenario dispatcher | Imports and collection verified; sockets block live startup |
| At least 20 automated cases | 32 distinct functional scenarios | 32 functional executions collected |
| Functional suite | `tests/functional` | 32 executions collected |
| Cross-browser suite | Chrome and Firefox | 6 executions collected |
| Responsive suite | 375×812, 768×1024, 1440×900 CSS pixels | 3 executions collected |
| Performance/robustness suite | Two timing checks and two repeated-operation scenarios | 4 executions collected |
| Result analysis and anomalies | JUnit, screenshots, missing-result errors, HTML/JSON reports | Failure/error/skip/missing handling tested |
| Report | `report_english.html` | Includes actual verification status |
| Source ZIP | Complete English project | Archive integrity checked |
| Ten-minute presentation | Ten slides and speaking notes | Timing totals 600 seconds |

## Remaining live validation

1. Generate actual Gemini output in a normal terminal.
2. Review and approve it against script contracts.
3. Run all four browser suites and investigate failures.
4. Update the report and final slide with actual results before submission.

Mocked HTTP responses test the platform; they do not count as actual Gemini generation. Reference cases retain origin `reference`, distinct from origin `gemini`.
