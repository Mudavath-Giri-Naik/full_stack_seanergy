# Day 16 – complete the implementation and final report
Read AGENTS.md, README.md, Day_16_Hands_On.docx, docs/QA_PAIRING.md and docs/PR.md first. Work inside day-16 only. Employee Girinayak Mude, S1884, Full Stack, FS08. Intended repository https://github.com/Mudavath-Giri-Naik/full_stack_seanergy/tree/main/day-16 (confirm actual branch/path). The package extends Day 14 because Day 16 requires ticket triage. Do not replace it with Parley. Never use real provider calls or production records; do not push or open PR without authorization. Redact credentials from screenshots. Do not fabricate tests, collaboration, tool usage or viewing.

## Exact curriculum checklist (01 FullStack, rows 145–151)
1. pytest: in-memory SQLite fixture, /tasks CRUD through TestClient, 401/403, parameterization, mocked LLM in /summarize, coverage. Demonstrate deterministic execution. Review tests/test_day16.py and run it.
2. Playwright: install Chromium, headless login/main flow, create → update → close ticket; prove stability across three runs. Run the three supplied flows in frontend/tests/day16.spec.ts three times using README. Run inherited tests too on a fresh disposable seeded database (SLA test changes state). Save HTML report, actual results and any fixes. Avoid false greens; validate actual persisted status.
3. Copilot code review: ask GitHub Copilot to review day14/service.py baseline (reference/triage_before.py). Obtain actual review output and accept two safe refactors, ideally validation extraction and retry classification if suggested. If different recommendations, assess and implement two small behavior-preserving changes as appropriate; record accepted/rejected reasons and function complexity/length before/after. Keep tests unchanged and passing. If Copilot unavailable, give precise manual steps to run it, and distinguish any Claude review. Main lab also asks Cursor/OpenCode; use one actually available, capture prompt/diff or provide manual steps. Do not claim either tool was used if not.
4. Cross-functional pairing: coordinate with a real QA-track learner. Have them author five exploratory charters and three Playwright tests or documented revisions to starter tests. Agree defect format in docs/QA_PAIRING.md; record partner contribution in shared artifact/commits. Reproduce and fix actual defects, rerun and record retest. Complete five-line learning note including a concrete handoff improvement. If partner absent, provide the exact tasks for user/partner, keep pending and do not invent names, defects, signoff or contributions.
5. Main lab: >=80% backend coverage, three Playwright E2E flows, deterministic mocked LLM, triage refactor preserving public behavior. Reproduce pre/post test run with same suite and scope using README. Current package evidence: 55 passed before and after; 92.93% after across six application modules. Report module scope and uncovered provider branches; don't imply full repo or live API coverage. Save coverage HTML/XML, E2E report and PR description/diff. Prepare refactor PR and open only with approval. Verify exact API schema, masking, retry, fallback, authorization and token metrics. Run migration on fresh local DB.
6. Knowledge check: why mock LLM (determinism/speed/cost, test own code); high coverage but bugs (weak assertions/scenario gaps); safe refactor (small steps, unchanged behavior, green before/after); E2E pyramid (top, fewer slower broad tests).

## Learning notes
Use the curriculum references: Corey Schafer testing chapter https://www.youtube.com/watch?v=iukOehU5aF4 ; Playwright getting started https://www.youtube.com/watch?v=4-LwodVujTg ; Copilot review https://www.youtube.com/watch?v=LsQGilvXAfE . Learn fixtures, parameterization, mocks, TestClient, Playwright locators/assertions/reports, small safe refactors. Use accessible transcript or official docs; don't invent playback. Report practical learning in first person without video durations, schedule, dates, grading criteria or demo script. Keep actual technical thresholds where relevant (coverage and repeat runs).

## Screenshot mapping
Save PNG images in screenshots/01.png through 12.png. Capture real terminal/browser/tool output, not recreated screenshots. Keep yellow borders in Word. If direct capture impossible, tell me exact working directory, command, URL, action, expected visible output, filename and screenshot number. Continue other tasks.
1. In-memory fixture and CRUD pytest results
2. Authentication 401/403 and invalid input tests
3. Mocked /summarize and triage retry/fallback tests
4. Pre-refactor tests and coverage
5. Copilot review and two accepted changes (actual session)
6. Cursor/OpenCode refactor review and code diff (actual session)
7. Ticket lifecycle browser flow (create, update, close)
8. Employee isolation and triage fallback browser flows
9. Three consecutive headless runs and Playwright HTML report
10. Final pytest coverage and production build
11. Actual QA partner charters, test contributions and defect/retest record
12. Refactor PR or local diff and review evidence
For composite screenshots use readable crops; retain original outputs. Do not insert a placeholder as if evidence. Use scripts/insert_screenshots.py to insert files into marker cells; missing images remain marked. Update report content based on actual results before finalizing. Never remove a material verification limitation or invent a passing result.

## Final document
Rewrite Day_16_Hands_On.docx in natural first person, black headings, no date, timelines, grading rubric or generic completion checklist. Employee details and repo link at top. Keep paths/commands in monospace and URLs clickable, separate from prose. Explain concrete work, errors and fixes, QA handoff, actual metrics and learning. Retain the screenshots and evidence distinctions. Generate Day_16_Final_Submission.docx only when all required evidence has been collected, otherwise Day_16_Incomplete.docx and consolidated manual steps. Check Word opens and screenshot readability. Do not stop after planning: install, run, fix, collect evidence and update report. No fabricated results.
