# Sauce AI — Intelligent test automation for SauceDemo

ISTQB software testing project, Faculty of Sciences of Sfax, 2026–2027.
Target: **https://www.saucedemo.com/**, standard catalogue.

This project follows **Project 26-27.pdf**: functional requirements, LLM-generated black-box test cases, review before automation, Python/Selenium, four suites, reporting, source archive, and a ten-minute presentation.

**Verification status:** 15 internal tests pass and pytest collects 45 browser executions. Live Gemini and Selenium execution could not complete in the build environment because network connections and local sockets are prohibited. The browser checkout journey was inspected separately. No successful Selenium results or actual Gemini outputs are fabricated.

## Start on Linux Mint

Run from the extracted project folder, **without sudo**:

```bash
bash start.sh
```

Open **http://127.0.0.1:8765** and keep the terminal open.

The launcher stores the virtual environment under your Linux home cache, so the source folder can stay on the shared drive. This avoids the `.venv/lib64` symlink failure on filesystems that do not support Linux symlinks. You can override the location with `SAUCE_AI_VENV`.

The supplied key is configured in the private `.env` file, which Git ignores. See `.env.example` for configuration settings.

When cloning from GitHub, create your local configuration with `cp .env.example .env` and enter your Gemini API key there, or use the Settings page. The public repository does not contain the private `.env`, runtime database, or virtual environment.

Prerequisites: Python 3.10 or newer with `venv`, Chrome, Firefox, and Internet access. Selenium Manager downloads compatible drivers. Alternatively, configure `CHROMEDRIVER` and `GECKODRIVER` with existing driver paths.

On Windows, run `start.bat`, then open the same address. Browser sessions use temporary profiles, separate from personal browser profiles.

## Workflow

1. **Requirements:** review six User Stories, acceptance criteria, and business rules.
2. **AI generation:** choose a story, preview the English prompt, and call Gemini. Prompts, raw responses, and metadata are saved under `data/generations/`. Failures do not generate substitute cases.
3. **Test case review:** compare each case against its script contract. Edit, approve, or reject it and enter a reviewer name. Gemini cases always start as drafts.
4. **Run test suites:** execute an approved suite or selected reviewed cases. Unapproved, manual, or outdated cases are blocked.
5. **Reports:** inspect real results, logs, available failure screenshots, JSON/CSV exports, and JUnit XML.

This edition includes 40 authored reference cases technically reviewed by the assistant, including 32 distinct functional cases. Their origin is explicitly `reference`. They are not actual Gemini outputs. A clean database can import the reference cases through the Overview page; review them before execution.

An `automation_id` maps a reviewed case to an existing reusable script. The data, story, acceptance criterion, type, and suite must match its contract. Review must also compare the meaning of the steps and expected result. New cases without scripts remain manual until their automation is implemented.

Editing a case removes approval. Changes to requirements, contracts, or automation source files require another review. This applies to translated cases too: their approvals in this edition refer to the English requirements and source files.

## Suites

| Suite | Reference cases | Executions | Scope |
|---|---:|---:|---|
| Functional | 32 | 32 | Login, catalogue, sorting, cart, customer information, checkout |
| Cross-browser | 3 | 6 | Login, cart, checkout on Chrome and Firefox |
| Responsive | 1 | 3 | Journeys at 375×812, 768×1024, and 1440×900 CSS pixels |
| Performance and robustness | 4 | 4 | Two journey timings and two repeated-operation scenarios |
| **Total** | **40** | **45** | Browser/viewport variants do not inflate the 32-case functional minimum |

The default 15 s login and 30 s checkout budgets are local exploratory targets, not Sauce Labs SLAs. These are low-volume browser measurements and consistency checks, not server load tests.

## Command-line use

After `start.sh` installs dependencies, the Linux interpreter is normally:

```bash
~/.cache/sauce-ai/venv/bin/python -m sauce_ai --help
```

Use that interpreter, or activate its environment before the following commands. On Windows use `.venv\Scripts\python.exe`.

```bash
python -m sauce_ai serve
python -m sauce_ai init
python -m sauce_ai generate --story US-01 --count 5
python -m sauce_ai check
python -m sauce_ai run --suite functional
python -m sauce_ai run --suite cross_browser
python -m sauce_ai run --suite responsive
python -m sauce_ai run --suite performance
python -m sauce_ai run --suite all --headed
python -m sauce_ai export --output data/test_cases_validated.json
python -m sauce_ai export --output data/test_cases_validated.csv
```

Approve a case only after reviewing its data, steps, and assertions:

```bash
python -m sauce_ai review --reviewer "Your name" --ids TC-LOGIN_VALID --semantic-confirmed
```

Verify the platform without browsers or API calls:

```bash
python -m unittest discover -s tests/unit -v
```

Collect approved browser tests without executing them:

```bash
python -m pytest --collect-only -q tests/functional tests/cross_browser tests/responsive tests/performance
```

The application runner adds an approved plan, missing-result checks, and HTML/JSON/CSV reports around pytest execution.

## Modules

| File | Responsibility |
|---|---|
| `catalog.py` | Stories, criteria, business rules, and 40 case contracts |
| `gemini.py` | English prompts, actual REST requests, response checks, and provenance |
| `validation.py` | Fields, references, contract consistency, and hashes |
| `storage.py` | SQLite, review statuses, and audit trail |
| `pages.py` | Selenium selectors, interactions, and explicit waits |
| `scenarios.py` | Reusable journeys and business assertions |
| `runner.py` | Plans, pytest process, JUnit parsing, and reports |
| `server.py` and `web/` | Local interface and run history |
| `tests/` | Four Selenium suites and internal verification |

## Deliverables

- `docs/report_english.html`: standalone printable project report.
- `docs/presentation_english.html`: ten slides; arrow keys navigate, N shows notes, F toggles fullscreen.
- `docs/presentation_notes.md`: a 600-second speaking plan and questions to prepare.
- `docs/compliance.md`: requirement-by-requirement mapping to the assignment PDF.
- `docs/architecture.svg`: exact architecture diagram.
- `data/test_cases_validated.json` and `.csv`: 40 reviewed English reference cases.
- `reports/verification/`: actual internal-test and collection logs, with verification limitations.
- `THIRD_PARTY.md`: source attribution and changes from the example repository.

## Before submission

Generate actual cases through Gemini in a normal terminal, review them, run all four suites, investigate failures, and retain the resulting reports. Update the results section and final slide with those actual outcomes. A setup, driver, or network error is not sufficient evidence of a SauceDemo defect.

The English edition uses its own database. Keep your previous project folder if it contains additional generated cases, edits, or execution history; do not overwrite it when extracting this edition.
