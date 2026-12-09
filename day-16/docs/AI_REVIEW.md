# AI-assisted review of the triage service

Baseline: `reference/triage_before.py`. Refactored: `fs-api/day14/service.py`. Diff: `evidence/refactor.diff`.

## Status of the tool sessions
| Tool | Status | Evidence |
|---|---|---|
| GitHub Copilot code review | **Pending – not run.** The `copilot` command on this machine is only the VS Code shim; it reports "GitHub Copilot CLI was not found". The review must be run by the account owner (needs GitHub sign-in). | screenshot 05 pending |
| Cursor (IDE 3.30.14 installed) | **Pending – not run.** Cursor is installed but has no `cursor-agent` CLI; its review chat is GUI-only and was not used in this session. OpenCode is not installed. | screenshot 06 pending |
| Claude Code (the assistant that ran the tests) | Done. Its observations are listed separately below and are **not** a Copilot or Cursor review. | this file |

The two refactors present in the package (validation extraction and retry classification) were already in the starter package. They were not produced by Copilot or Cursor in this session.

## Measured effect of the refactor (radon, `evidence/complexity.txt`)
| Function | Before | After |
|---|---|---|
| `suggest` cyclomatic complexity | C (11) | B (8) |
| `suggest` length (lines) | 15 | 15 |
| `validate_suggestion` | – | A (3), 6 lines |
| `should_retry` | – | A (2), 2 lines |

Same suite before and after: 55 passed both times; scoped coverage 92.79% before, 92.93% after (`evidence/local-before-refactor.txt`, `evidence/local-after-refactor.txt`).

## Claude Code observations (not Copilot/Cursor)
Accepted (already in the refactor, behaviour preserved, tests unchanged):
1. Extract reply validation (`Triage.model_validate`, mask, empty/1000-char check) into `validate_suggestion()`.
2. Extract retry classification into `should_retry()` so the "retry once, never on RuntimeError/KeyError/ImportError" rule is testable and named.

Rejected for this PR (would change public behaviour or are out of scope):
- Narrowing the broad `except Exception` – would change which provider errors fall back to manual mode.
- Moving the 0.15 s back-off and 1000-char limit to settings – harmless but not needed for the Day 16 goal; keep the diff small.
- Touching `call()` provider branches – network code that the tests intentionally do not execute (service.py lines 27-41 remain uncovered).

## Manual steps for the real Copilot review (screenshot 05)
1. In VS Code with the GitHub Copilot Chat extension signed in, open `E:\full_stack_seanergy\day-16\reference\triage_before.py`.
2. Open Copilot Chat and send: `Review suggest() in this file for readability and safe refactors. Keep the return shape, retry policy (one retry, never on RuntimeError/KeyError/ImportError), masking and manual fallback unchanged. List concrete refactor suggestions.`
   (Alternatively install the CLI: `npm install -g @github/copilot`, run `copilot`, `/login`, then the same prompt with `@reference/triage_before.py`.)
3. Screenshot the chat showing the prompt and the suggestions. Save as `screenshots/raw/05a.png`.
4. Open `fs-api/day14/service.py` beside it (or the Source Control diff) and screenshot the two accepted changes. Save as `screenshots/raw/05b.png`.
5. Record below which suggestions were accepted/rejected and why. If Copilot suggests something different from the two existing extractions, only implement it if it is behaviour-preserving, then rerun `scripts/run_prerefactor.ps1` and the after-run from README.

## Manual steps for the Cursor review (screenshot 06)
1. Open `E:\full_stack_seanergy\day-16` in Cursor, open `fs-api/day14/service.py`, press Ctrl+L.
2. Send: `Compare @reference/triage_before.py with @fs-api/day14/service.py. Does the refactor preserve the return shape, attempts/token metrics, masking, retry and manual fallback? Point out any behaviour change.`
3. Screenshot the prompt, the answer and the diff view. Save as `screenshots/raw/06.png`.

## Recorded tool output
Copilot: _pending – paste the actual suggestions and decisions here._
Cursor: _pending – paste the actual answer here._
