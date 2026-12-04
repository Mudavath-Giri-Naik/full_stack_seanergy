"""Fill the Day 11 report text with actual, verified results.

Reads Day_11_Hands_On.docx (never modified) and writes Day_11_Report_Text.docx.
Every [[SCREENSHOT_XX]] marker, the 10 numbered captions, heading styles and the
introductory sample note are kept. Run scripts/insert_screenshots.py afterwards.
"""
import copy
import sys
from pathlib import Path
from docx import Document

root = Path(__file__).resolve().parents[1]
doc = Document(root / 'Day_11_Hands_On.docx')


def find(start):
    hits = [p for p in doc.paragraphs if p.text.startswith(start)]
    if len(hits) != 1:
        sys.exit(f'Expected exactly one paragraph starting {start!r}, got {len(hits)}')
    return hits[0]


def set_text(p, text):
    runs = p.runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def insert_after(p, text):
    new = copy.deepcopy(find('My focus for Day 11')._p)  # plain Normal paragraph
    p._p.addnext(new)
    from docx.text.paragraph import Paragraph
    np_ = Paragraph(new, p._parent)
    set_text(np_, text)
    return np_


# --- 2. Video notes: do not claim viewing -----------------------------------
status = 'The notes below summarise the prescribed topic for this segment.'
for start in ('React 19 Crash Course', 'Python FastAPI Tutorial', 'Cursor 2.0 Full-Stack'):
    insert_after(find(start), status)

# --- 3. React practice -------------------------------------------------------
p = find('I created a React 19')
set_text(p, p.text.replace('I created a React 19 + Vite + TypeScript project.',
                           'I worked in the bundled React 19 + Vite + TypeScript project supplied with the lab.'))
insert_after(find('My counter uses setCount'),
             'Screenshot 1 shows the counter incremented to 3 and two tasks added through the form; each Add task click '
             'sent POST /tasks and the response was 201 (evidence/request-log-app-states.txt). The practice database was a fresh '
             'SQLite file created for this run (fs-api/day11_screens.db); my Day 10 project and database were not touched.')

# --- 4. API integration ------------------------------------------------------
p = find('I use the Day 10 persistent FastAPI')
insert_after(p,
             'Setup actually used: the backend ran in a Python 3.12.16 virtual environment (the editable install failed on package '
             'discovery, so I installed the dependencies from pyproject.toml directly), after python -m alembic upgrade head and '
             'python -m day10.seed (2 users, 4 tickets); pytest -q gave 30 passed. Ports 8000 and 8001 were already used by my '
             'existing Day 10 servers, which I left running, so the practice API ran on http://localhost:8010 and .env.local sets '
             'VITE_API_BASE_URL=http://localhost:8010. GET /tasks, /users and /tickets returned 200, and an OPTIONS preflight with '
             'Origin http://localhost:5173 returned 200 with access-control-allow-origin: http://localhost:5173 '
             '(evidence/api-verification.txt).')
insert_after(find('Setup actually used'),
             'Screenshot 2 is a real Chrome DevTools Network capture (two captures of the same window combined: the request list '
             'and the Headers pane of the POST). It shows two requests of type preflight with status 200, GET requests with 200 and '
             'POST /tasks with 201 Created. The first row marked (canceled) is the aborted first request: React StrictMode runs effects '
             'twice in development and useResource aborts the first with its AbortController. A full HAR of the app-state run is in '
             'evidence/network-app-states.har.')

# --- 5. States ---------------------------------------------------------------
insert_after(find('My verification steps are to slow'),
             'How each state was produced: loading - a Playwright route delayed GET /tickets by 6 seconds; empty - a Playwright route '
             'fulfilled GET /tickets with {items: [], total: 0}; error - I stopped my practice API process and loaded the app, which '
             'showed "Failed to fetch" with Retry; I then restarted the API and pressed Retry, and the list loaded ("8 matching tickets", '
             'evidence/04-recovered-after-retry.png). Screenshot 3 places the two real captures one above the other.')

# --- 6. AI-assisted TaskCard and filter bar ---------------------------------
set_text(find('My agent prompt:'),
         'The prompt I used (in Claude Code, not in Cursor agent mode): Generate a responsive TaskCard and status filter bar for the '
         'existing React practice screen. Preserve the API contract, use semantic HTML, explicit labels, stable keys and '
         'keyboard-accessible controls. Keep components small and reuse the existing API hook. Compare two layouts and explain '
         'the trade-offs before editing.')
set_text(find('My review includes checking'),
         'I did this review with Claude Code rather than Cursor, and checked the result in a real browser at 360 px. I compared two layouts by rendering both: A, a compact horizontal '
         'row that keeps each card on one line and truncates the title with an ellipsis, and B, a wrapping layout. A hides the end '
         'of long titles ("Draft the quarterly onb..."), so I chose B, which keeps every title readable.')
set_text(find('1. Associate each filter'),
         '1. Component splitting: I extracted TaskFilterBar (a labelled group with the Task status select and a live "Showing X of Y '
         'tasks" status), StatusPill and TicketCard out of TaskPractice and TicketList, so those screens no longer carry long inline JSX.\n'
         '2. Duplicated code and non-colour cues: the task card and the ticket row each built the same pill markup; both now use '
         'StatusPill, and a completed task also shows a check mark so its state is not conveyed by colour alone.\n'
         '3. Responsive layout: TaskCard now wraps (flex-wrap, flex-basis 8rem, min-width 0, overflow-wrap) instead of squeezing the pill '
         'beside a long title. At 360 px the long title and its pill were cramped before and are readable after; there is no horizontal '
         'overflow at 320 px on any of the three views.\n'
         '4. Re-renders, measured: TaskCard was already wrapped in memo. With a temporary render counter (reverted) in the development build '
         '(StrictMode doubles render calls, 4 cards), 10 keystrokes in the Task title box and 2 counter clicks caused 0 TaskCard renders '
         'with memo, and 80 and 16 renders with memo removed. I kept memo. I took this measurement on the original TaskCard before the '
         'refactor and did not repeat the count afterwards; I did not use the React DevTools Profiler.')
set_text(find('My local review record:'),
         'My local review record: before/after captures at 360 px are in evidence/before-after/ (Screenshot 5 places the real before and '
         'after captures side by side; it is not a Cursor Select Element capture). The layout issue I fixed was the cramped title and pill '
         'in the card and a bare, count-less filter. Build and tests passed after the change (4 of 4). The diff is in '
         'evidence/git-diff-frontend-src.patch.')

# --- 7/8. Ticket screens -----------------------------------------------------
insert_after(find('My ticket list uses GET /tickets'),
             'For Screenshot 6 I selected Status = Open and Priority = High; the request GET /tickets?offset=0&limit=5&status=open&priority=high '
             'returned 200 and the list showed 2 matching tickets.')
insert_after(find('My form collects title'),
             'Screenshot 7 shows the validation message after I submitted the empty form; no POST /tickets was sent at that point. I then '
             'submitted a valid ticket: POST /tickets returned 201 and the app opened ticket #5 (evidence/07-valid-submission-result.png and '
             'evidence/request-log-app-states.txt).')
insert_after(find('I load ticket details and comments'),
             'For Screenshot 8 I opened ticket #5, saved status Resolved (PATCH /tickets/5 returned 200) and added a comment (POST '
             '/tickets/5/comments returned 201); the page shows Resolved and both comments, the earlier one from an earlier run of the same flow '
             '(evidence/request-log-08-detail.txt).')

# --- 9. Accessibility --------------------------------------------------------
set_text(find('Lighthouse accessibility score:'),
         'Lighthouse accessibility score: 100 for the ticket list (Lighthouse 12.8.2 CLI, headless Chrome 158, mobile settings; report '
         'evidence/lighthouse-list-final.report.html). I also audited the React practice view, the create form, the create form with a '
         'validation error and the ticket detail with Lighthouse user-flow snapshots (evidence/lighthouse-flow-final.html): the four snapshots '
         'passed every applicable audit (25/25, 19/19, 23/23 and 20/20). Lighthouse reported no failing audits, so there were no findings to fix '
         'and no fix-and-rerun cycle; I ran the final audits after my last code change. Lighthouse covers only part of accessibility, so I also '
         'checked by hand: the Tab order (skip link, navigation, filters, ticket buttons, pagination) with a 3 px outline on every stop, '
         'no form control without an associated label in the three views, a select changed by keyboard alone, and no horizontal overflow at 320 px '
         '(evidence/manual-checks.txt, evidence/code-checks.txt). The ten "additional items to manually check" in the Lighthouse report remain '
         'my own review. Screenshot 9 is made from screenshots of the real Lighthouse HTML reports opened in Chrome, not of the DevTools Lighthouse panel.')

# --- 10. Build and tests -----------------------------------------------------
set_text(find('Backend regression run:'),
         'Backend regression run on this machine (Python 3.12.16 virtual environment): pytest -q gave 30 passed with 1 deprecation warning. '
         'Frontend: npm run build (tsc --noEmit and vite build) succeeded and npm test (Playwright 1.65.1, Chromium, live practice API) gave '
         '4 passed in 5.0 s; the run before my changes also gave 4 of 4. Screenshot 10 is a real terminal window capture of npm run build and npm test.')

# --- 11. Quiz ----------------------------------------------------------------
h11 = [p for p in doc.paragraphs if p.text.startswith('11. Knowledge check')][0]
insert_after(h11, 'The answers below are my study answers. They are not official LMS quiz grades.')

# --- 12. Final review --------------------------------------------------------
set_text(find('My final review:'),
         'My final review: the local lab work and evidence are complete. Repository: https://github.com/Mudavath-Giri-Naik/full_stack_seanergy '
         '(day-11 folder). The lab rubric, the LMS quiz and the LMS submission are reviewed and completed separately; no reviewer grade exists yet. '
         'The sample-submission note at the top stays until I have reviewed and confirmed this report.')

link = insert_after(find('Sample submission for reference'), 'Repository: https://github.com/Mudavath-Giri-Naik/full_stack_seanergy (day-11 folder)')
out = root / 'Day_11_Report_Text.docx'
doc.save(out)
print('Wrote', out)
