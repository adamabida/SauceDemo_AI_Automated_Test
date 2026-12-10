# Ten-minute presentation notes

Open presentation_english.html in a browser. Arrow keys navigate, N shows notes, F toggles fullscreen.

## Slide 1: Intelligent software testing

00:00–00:30 (30 seconds).

Our project automates the workflow from requirements to tests for a Web application. Gemini proposes structured test cases. After review, Selenium executes reusable scripts against SauceDemo.

## Slide 2: SauceDemo: a shopping journey

00:30–01:15 (45 seconds).

SauceDemo gives us a complete journey that is straightforward to explain. We use the standard catalogue and published demo accounts. Registration and bank payment are outside this scope.

## Slide 3: Requirements define the assertions

01:15–02:15 (60 seconds).

A User Story describes a user need. Acceptance criteria tell us how to recognize a correct result. Our tests check concrete messages, pages, and values, rather than merely clicking controls. Each case links to a story and a criterion.

## Slide 4: A modular architecture

02:15–03:30 (75 seconds).

Requirements feed the prompt. Gemini returns JSON cases. Validation checks structure and references. Review compares case meaning with the script contract. SQLite stores cases and decisions. The runner prepares an approved plan, pytest executes Selenium scenarios, and JUnit supplies report results.

## Slide 5: Gemini proposes structured cases

03:30–04:30 (60 seconds).

We build a prompt for one feature at a time. It asks for relevant positive and negative scenarios and black-box techniques. A schema helps structure the response, but the software still validates it. Key, quota, network, or truncated-output errors remain visible and never produce fabricated Gemini cases.

## Slide 6: Review authorizes execution

04:30–05:30 (60 seconds).

Correct JSON is not enough. Review checks data, steps, and expected results against actual assertions. Required contract fields must match exactly. A new scenario without a script remains manual. Source and requirement hashes prevent reuse of outdated approvals.

## Slide 7: Black-box test design techniques

05:30–06:30 (60 seconds).

Equivalence partitions group inputs expected to behave similarly. Boundaries cover empty versus nonempty required inputs and cart cardinality. Three binary field-presence conditions produce eight combinations: seven refusals and one successful continuation. State transitions check changes between application states. We do not invent undocumented maximum lengths.

## Slide 8: Four test suites

06:30–07:30 (60 seconds).

There are 32 distinct functional cases, exceeding the required minimum of 20 independently of browser variants. Responsive sizes are 375 by 812, 768 by 1024, and 1440 by 900 CSS pixels. Performance checks use configurable local budgets at low volume, rather than measuring server load capacity.

## Slide 9: Platform demonstration

07:30–09:00 (90 seconds).

Prepare the demonstration in a normal terminal before the oral. Show an actual Gemini request and the saved provenance. Review a case with a named reviewer. Run a small selection to fit 90 seconds, then show a complete suite report prepared earlier. If the API fails, show its actual error and keep reference cases clearly distinct from Gemini cases.

## Slide 10: Verification status

09:00–10:00 (60 seconds).

Internal checks pass and pytest recognizes all planned scenarios. Live Selenium startup was blocked before browser launch because local sockets are prohibited. Gemini could not connect. After running locally, replace this slide with actual outcomes and explain any issues found. Collection and mocked-response checks are not evidence of successful browser execution or actual Gemini generation.

## Questions to prepare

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
