# Sources and attribution

Architectural reference:
https://github.com/sami02042005/intelligent-software-testing-ai

Initial repository tree inspected on 10 December 2026: `7936bd15dfdef12cbf138fd691de00a7f7b4484d`. Some files changed during inspection, so this identifies the initial tree rather than claiming every inspected file used that exact revision.

Reused design principles: separate generation/review/execution services, an `automation_id` registry, four pytest suites, Page Objects, and reports derived from JUnit. The small BasePage implementation in `sauce_ai/pages.py` adapts the design in `istai/selenium_tests/pages/base_page.py`, Git blob `6902ca55fae3e7b83217209e21fb7b32791df4dc`.

Requirements, cases, selectors, scenarios, interface, storage, and reports were rewritten for SauceDemo. The reference To-Do application and its registration/task scenarios are not included.

The inspected initial tree had no license file. This attribution documents the source without assigning a license on behalf of its author. The project does not claim the reference repository as original team work.

Technical documentation:

- Gemini generateContent: https://ai.google.dev/api/generate-content
- Structured output: https://ai.google.dev/gemini-api/docs/structured-output
- Selenium Manager: https://www.selenium.dev/documentation/selenium_manager/
- Selenium Python: https://www.selenium.dev/selenium/docs/api/py/
- pytest reporting: https://docs.pytest.org/en/stable/how-to/output.html
- SauceDemo: https://www.saucedemo.com/

Assignment source: **Project 26-27.pdf**, Faculty of Sciences of Sfax, Software Testing, 2026–2027, pages 1–2. It requires one Web or mobile target, at least 20 automated cases, four suites, a report, a source ZIP, and a ten-minute presentation.
