"""Rewrites Day_16_Hands_On.docx from actual local results, reusing the template's styles (black headings, yellow screenshot cells)."""
from pathlib import Path
import copy
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.opc.constants import RELATIONSHIP_TYPE as RT

root=Path(__file__).resolve().parents[1]
doc=Document(root/'Day_16_Hands_On.docx')
body=doc.element.body
for el in list(body):
    if el.tag!=qn('w:sectPr'): body.remove(el)
for s in ['Title','Heading 1','Heading 2']: doc.styles[s].font.color.rgb=RGBColor(0,0,0)

def para(text,style=None):
    return doc.add_paragraph(text,style=style)
def h1(t): doc.add_heading(t,level=1)
def h2(t): doc.add_heading(t,level=2)
def mono(*lines):
    p=doc.add_paragraph()
    for i,l in enumerate(lines):
        r=p.add_run(l); r.font.name='Consolas'; r._element.rPr.rFonts.set(qn('w:hAnsi'),'Consolas'); r.font.size=Pt(9)
        if i<len(lines)-1: r.add_break()
    return p
def link(url,text=None):
    p=doc.add_paragraph(); rid=p.part.relate_to(url,RT.HYPERLINK,is_external=True)
    hl=OxmlElement('w:hyperlink'); hl.set(qn('r:id'),rid)
    r=OxmlElement('w:r'); rp=OxmlElement('w:rPr')
    u=OxmlElement('w:u'); u.set(qn('w:val'),'single'); c=OxmlElement('w:color'); c.set(qn('w:val'),'0563C1')
    rp.append(c); rp.append(u); r.append(rp); t=OxmlElement('w:t'); t.text=text or url; r.append(t); hl.append(r); p._p.append(hl)
def table(rows,header=True):
    t=doc.add_table(rows=len(rows),cols=len(rows[0])); t.style='Table Grid'
    for i,row in enumerate(rows):
        for j,val in enumerate(row):
            c=t.cell(i,j); c.text=''; run=c.paragraphs[0].add_run(val); run.font.size=Pt(10)
            if header and i==0: run.bold=True
    doc.add_paragraph()
def shot(n,title,pending=None):
    h2(f'Screenshot {n} – {title}')
    t=doc.add_table(rows=1,cols=1); c=t.cell(0,0)
    tcPr=c._tc.get_or_add_tcPr(); b=OxmlElement('w:tcBorders')
    for side in ['top','left','bottom','right']:
        e=OxmlElement(f'w:{side}'); e.set(qn('w:val'),'single'); e.set(qn('w:sz'),'18'); e.set(qn('w:color'),'E3B500'); b.append(e)
    tcPr.append(b)
    p=c.paragraphs[0]; p.alignment=1
    p.add_run(f'[[SCREENSHOT_{n:02}]]')
    if pending: p.add_run().add_break(); p.add_run('Not captured yet: '+pending).italic=True
    doc.add_paragraph()

doc.add_heading('Day 16 – Automated Testing & AI-Assisted Refactoring',level=0)
table([['Field','Details'],['Employee name','Girinayak Mude'],['Employee ID','S1884'],['Track','Full Stack'],['Module','FS08'],['Project','Employee Support Ticket Application (extends my Day 14 triage build)']])
para('Repository (day-16 folder; it is visible at this path once the folder is pushed to main):')
link('https://github.com/Mudavath-Giri-Naik/full_stack_seanergy/tree/main/day-16')
para('Submission status: I am submitting this with three items not completed. The GitHub Copilot review (screenshot 5), the Cursor review (screenshot 6) and the QA partner pairing (screenshot 11) have not been done, so there is no evidence for them and the matching sections say so. Every other result in this report comes from my local runs.')

h1('1. What I built on')
para('I kept the secured ticket application and AI triage module from Day 14 as the base, because Day 16 is about testing /tasks and the triage service rather than starting a new product. Everything ran on my Windows machine against localhost, with an isolated SQLite database and generated training accounts. The LLM provider stays disabled in every run (LLM_PROVIDER=disabled, LLM_APPROVED=0), so no request ever left the machine. Passwords and tokens live only in .local-training.json and environment variables, and I scanned all saved evidence to confirm none of them appear in it.')

h1('2. What I learned and applied')
para('I used the three curriculum references as starting points and checked the details against the pytest, FastAPI and Playwright documentation while I worked:')
link('https://www.youtube.com/watch?v=iukOehU5aF4')
link('https://www.youtube.com/watch?v=4-LwodVujTg')
link('https://www.youtube.com/watch?v=LsQGilvXAfE')
para('From the testing material I applied fixtures that build and tear down state for each test, parameterization to run one assertion against several bad inputs, and unittest.mock to replace the provider at the boundary I own. FastAPI’s TestClient together with dependency_overrides lets me drive real routes against an in-memory database. From Playwright I applied role- and label-based locators, web-first assertions that wait automatically, and the HTML reporter. The most useful practical lesson was that a strict locator failing is information, not noise: it showed me an ambiguous assertion and a real accessibility problem. For refactoring I followed the rule of small steps with the same test suite green before and after.')

h1('3. Unit and integration tests')
para('The memory_api fixture creates a SQLite engine on "sqlite://" with StaticPool, so the fixture and TestClient share one in-memory database. It seeds two employees and one agent, issues JWTs with a random per-test secret, overrides get_db and clears the override afterwards. Each test therefore starts from a known state and does not touch any file database.')
mono('fs-api/tests/test_day16.py')
table([['Test','What it asserts'],
 ['test_tasks_crud','Create (201), get, list, PUT replace, PATCH complete, DELETE (204), then 404 and an empty list.'],
 ['test_tasks_auth','No token → 401; a second employee → 403 on read and update; the agent can read; the owner still sees completed=false after the rejected update.'],
 ['test_invalid_task (parameterized)','Blank title and an invalid due date both return 422.'],
 ['test_triage_validation (parameterized)','Blank reply, 1001-character reply and an extra field all end in manual mode after exactly two attempts, with tokens summed across both.'],
 ['test_triage_mask_and_retry','A timeout is retried once; the phone number never reaches the provider and the e-mail in the reply is masked.'],
 ['test_no_retry_on_config_error','A RuntimeError (provider disabled) is not retried.'],
 ['test_summarize_mock / test_triage_api_mock','401 without token, 403 for employees, the mock is never called on rejected requests, input is masked, provider timeout → 503.']])
para('To check that the suite is deterministic, I ran test_day16.py three times in a row: 11 passed each time (about 2.2–2.6 s per run). The logs are in evidence/local-test_day16-run1.txt to run3.txt.')
shot(1,'In-memory fixture and CRUD tests')
shot(2,'Authentication 401/403 and invalid input tests')

h1('4. Mocking the LLM and verifying the contract')
para('The tests replace service.call and routes.call with Mock objects, so they exercise my own code (masking, validation, retry, fallback and metrics) without depending on a model. I also checked the running API directly with a small script that signs in with the training accounts but never prints a token. With the provider disabled, POST /ai/triage returned exactly the keys message, metrics, mode, suggestion and suggestion_id; mode was manual with the message “AI unavailable. Continue with manual triage.”; metrics contained provider, attempts, valid, input_tokens, output_tokens and latency_ms, with one attempt and zero tokens because a configuration error is not retried. Requests without a token got 401 and employees got 403 on both /ai/triage and /summarize.')
mono('scripts/check_api_contract.py','evidence/local-api-contract-check.txt')
shot(3,'Mocked /summarize and triage retry/fallback tests')

h1('5. Baseline and safe refactoring')
para('I ran the same 55-test suite, with the same six-module coverage scope, against the baseline and the refactored triage service. scripts/run_prerefactor.ps1 copies reference/triage_before.py over day14/service.py, runs the suite and restores the refactored file in a finally block, then compares file hashes to prove the restore.')
mono('cd fs-api','..\\scripts\\run_prerefactor.ps1')
table([['Check','Recorded result'],
 ['Before refactor (baseline service)','55 passed; 92.79% (402 statements, 29 missed)'],
 ['After refactor','55 passed; 92.93% (410 statements, 29 missed)'],
 ['suggest() cyclomatic complexity (radon)','C (11) → B (8); length stays 15 lines'],
 ['New helpers','validate_suggestion() A (3), 6 lines; should_retry() A (2), 2 lines']])
table([['Refactor','Why it is safe'],
 ['validate_suggestion(raw)','Moves Pydantic validation, reply masking and the empty/1000-character check out of the loop without changing order or exceptions.'],
 ['should_retry(attempt, exc)','Names the existing rule (retry once, never on RuntimeError, KeyError or ImportError); the `valid` flag is derived from result instead of being tracked separately.']])
para('These two extractions came with the starter package. I have not yet run the GitHub Copilot or Cursor review on this machine: the copilot command here is only the VS Code shim and reports that the Copilot CLI is not installed, and Cursor’s review chat is GUI-only. I wrote my own accept/reject reasoning and the exact steps for both reviews in docs/AI_REVIEW.md. The notes there from Claude Code, the assistant that ran my tests, are labelled as such and are not a Copilot or Cursor review.')
mono('reference/triage_before.py','fs-api/day14/service.py','evidence/refactor.diff','evidence/complexity.txt','docs/AI_REVIEW.md')
shot(4,'Pre-refactor tests and coverage')
shot(5,'Copilot review and two accepted changes','the GitHub Copilot review has not been run yet. Steps are in docs/AI_REVIEW.md.')
shot(6,'Cursor/OpenCode refactor review and code diff','the Cursor review has not been run yet (OpenCode is not installed). Steps are in docs/AI_REVIEW.md.')

h1('6. Browser testing with Playwright')
para('I installed Chromium for Playwright 1.65.2, migrated a fresh day16_local.db to the day14_category head and seeded it, then ran the API and Vite dev server on localhost. The three Day 16 flows are: create a ticket, move it to In progress and then Closed; an employee sees only her own tickets and has no status control, then signs out; and the triage manual fallback when the provider is disabled, with the agent’s edited values applied.')
para('The first real run failed. The lifecycle test failed 3 out of 3 times in each of the three invocations with a strict-mode violation: getByText("In progress") matched both the “Current status” text and the <option> in the status dropdown. Instead of loosening the check, I pointed the assertion at the Current status <strong> element. I also added a check that reads the ticket back through GET /tickets/{id} with a fresh agent token and asserts status "closed" and the same title, so a green result depends on the status saved in the database, not just what the UI shows.')
para('Next I ran the inherited specs (auth, sla, triage) on a fresh seeded database, because the SLA test changes the seed data. triage.spec.ts failed. The AI panel labelled its select “Category”, the same accessible name as the ticket form’s Category field. That is a real accessibility defect in the app, so I renamed the label to “Suggested category” to match “Suggested priority”. I then recreated the database and all seven tests in the four spec files passed in one run.')
mono('cd frontend','python ../scripts/local_env.py npm.cmd run test:day16','evidence/e2e-fixes.diff')
table([['Run','Result'],
 ['Initial Day 16 runs (3 invocations × repeat-each=3)','6 passed, 3 failed each time (lifecycle locator)'],
 ['Inherited specs, fresh DB, before the label fix','3 passed, 1 failed (duplicate “Category” label)'],
 ['All four spec files, fresh DB, after fixes','7 passed'],
 ['Final Day 16 runs (3 consecutive invocations × repeat-each=3)','9/9, 9/9, 9/9 – 27 executions, 0 flaky']])
shot(7,'Ticket lifecycle browser flow (create, update, close)')
shot(8,'Employee isolation and triage fallback browser flows')
shot(9,'Three consecutive headless runs and Playwright HTML report')
para('The browser screenshots come from a capture script (frontend/capture_screens.mjs) that drives the real local app in Chromium. It only takes screenshots after sign-in, so no password field appears in them.')

h1('7. Coverage, migration and build')
mono('python -m pytest -q --cov=day10.api --cov=day10.db --cov=day12.security --cov=day13.sla --cov=day14.service --cov=day14.routes --cov-report=term-missing --cov-report=html:../evidence/coverage-html --cov-report=xml:../evidence/coverage.xml --cov-fail-under=80')
para('The final run gives 55 passed and 92.93% coverage, above the 80% threshold. That number only covers these six application modules. It does not cover the whole repository, migrations or the standalone exercises, and it says nothing about a live provider. The uncovered lines are mainly the real OpenAI and Anthropic branches in service.call() (lines 27–41) and the provider path in routes.py (lines 38–47), which the tests skip on purpose. The few remaining misses are in day10/api.py (98, 103–104), day10/db.py (49) and day12/security.py (17). The Alembic upgrade ran on a fresh SQLite file through all five revisions, and npm run build (tsc + vite) succeeded.')
mono('evidence/coverage-html/index.html','evidence/coverage.xml','evidence/local-migration.txt','evidence/local-build.txt')
shot(10,'Final pytest coverage and production build')

h1('8. Cross-functional QA pairing')
para('This part is still pending. I have not paired with a QA-track learner yet, so this report contains no partner charters, partner tests, partner defects or sign-off. docs/QA_PAIRING.md lists the five charter starting points, the defect format to confirm with the partner (ID, reporter, environment, severity, preconditions, steps, expected, actual, evidence, fix commit, retest result), and the exact tasks for the session: five charters written by the partner, three Playwright tests or revisions committed under the partner’s name, defects reproduced and fixed by me with a retest by the partner, and a jointly completed five-line learning note with one concrete handoff improvement.')
para('The defect log already has the two defects I found myself during the Playwright runs (D16-01 and D16-02), recorded in that format with fix and retest results. They are listed under my name, not the partner’s.')
mono('docs/QA_PAIRING.md')
shot(11,'Actual QA partner charters, test contributions and defect/retest record','no QA partner session has happened yet.')

h1('9. Refactor PR and review')
para('I prepared the PR description locally with the changes, the before/after numbers, the coverage scope and the open review items. I have not pushed anything or opened a PR; that waits for the repository owner’s approval. The screenshot below shows the local diff between the baseline and the refactored service together with the radon complexity comparison. Human review approval is still pending.')
mono('docs/PR.md','evidence/refactor.diff')
shot(12,'Refactor PR or local diff and review evidence')

h1('10. Knowledge check')
h2('Why mock the LLM in unit tests?')
para('Mocking keeps the tests deterministic, fast and free, and lets them check my own code: masking, schema validation, retry, fallback and token metrics. A real model would make results vary between runs and mix the model’s behaviour into my tests.')
h2('Why can high coverage still miss bugs?')
para('Coverage shows which lines ran, not whether they are correct. Today was an example: the lifecycle test passed through the code at 92.93% backend coverage, yet the browser assertion was ambiguous and never checked the saved status. Weak assertions and untested scenarios hide defects that coverage cannot see.')
h2('What is my safe refactoring rule?')
para('Make small, behaviour-preserving steps, keep the public contract the same, and run the same suite with the same scope before and after. Here that was 55/55 both times with the contract checked again on the live API.')
h2('Where do E2E tests sit in the pyramid?')
para('At the top. They cover whole user workflows but run slower and break more easily, so I keep a few broad Playwright flows and put most checks in fast unit and integration tests.')

h1('11. Open items')
para('The following are not done yet and are not claimed in this report:')
for t in ['GitHub Copilot review of reference/triage_before.py (screenshot 5)','Cursor review of the refactor diff (screenshot 6)','QA partner charters, Playwright contributions, partner defects/retests and the five-line learning note (screenshot 11)','Human reviewer approval and an actual PR (only with the repository owner’s approval)']:
    doc.add_paragraph(t,style='List Bullet')
doc.save(root/'Day_16_Hands_On.docx'); print('written')
