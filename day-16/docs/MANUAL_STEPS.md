# Remaining manual steps (Day 16)
Everything else is done and verified locally. These items need a person, an account or approval, so they are still pending. When all three screenshots exist, run step 5 to produce Day_16_Final_Submission.docx.

## 1. Screenshot 05 – GitHub Copilot review
- Working directory: `E:\full_stack_seanergy\day-16`
- Tool: VS Code with GitHub Copilot Chat signed in (or `npm install -g @github/copilot`, then `copilot` and `/login`).
- Open `reference/triage_before.py` and send the prompt in `docs/AI_REVIEW.md`.
- Expected: Copilot lists refactor suggestions for `suggest()`. Note which match `validate_suggestion` / `should_retry`.
- Capture: chat with prompt and answer → `screenshots/raw/05a.png`; diff of the two accepted changes (`fs-api/day14/service.py`) → `screenshots/raw/05b.png`. Stack them into `screenshots/05.png`.
- Record the accepted/rejected suggestions under "Recorded tool output" in `docs/AI_REVIEW.md`. If you implement anything new, rerun `scripts/run_prerefactor.ps1` and the README after-run. Tests must stay unchanged.

## 2. Screenshot 06 – Cursor review
- Open `E:\full_stack_seanergy\day-16` in Cursor, press Ctrl+L and send the Cursor prompt from `docs/AI_REVIEW.md`.
- Expected: Cursor says whether the refactor preserves the return shape, metrics, masking, retry and fallback.
- Capture: prompt, answer and diff view → `screenshots/06.png`. Paste the answer into `docs/AI_REVIEW.md`.

## 3. Screenshot 11 – QA partner pairing
- Follow "Exact tasks for the partner session" in `docs/QA_PAIRING.md` with a real QA-track learner.
- The partner commits their three Playwright tests/revisions under their own name, or you commit with a `Co-authored-by:` line naming them.
- Fill in the partner charters, the partner defect rows, retest results and the five-line learning note.
- Capture: QA_PAIRING.md with charters + defect/retest table and the partner's test file or commit → `screenshots/11.png`.

## 4. Report text
Update sections 5 and 8 of `scripts/build_report.py` with the actual Copilot/Cursor decisions and the partner work, and remove the matching items from "Open items".

## 5. Regenerate the report
```powershell
cd E:\full_stack_seanergy\day-16
.\.venv\Scripts\python.exe scripts\build_report.py
.\.venv\Scripts\python.exe scripts\insert_screenshots.py   # prints Day_16_Final_Submission.docx when nothing is missing
```

## 6. PR (only with the repository owner's approval)
`day-16` is not on any remote branch yet, so the repository link in the report starts working only after it is pushed. To publish it: commit `day-16`, push a branch and open a PR using `docs/PR.md` as the description, then record the human reviewer's approval.
