"""Fill the Day 12 report with observed results -> Day_12_Updated_Text.docx (markers/tables untouched)."""
from pathlib import Path
from docx import Document

root = Path(__file__).resolve().parents[1]
d = Document(root / 'Day_12_Hands_On.docx')


def setp(p, text):
    for r in p.runs[1:]:
        r._element.getparent().remove(r._element)
    if p.runs:
        p.runs[0].text = text
    else:
        p.add_run(text)


def rep(prefix, text, n=1):
    hits = [p for p in d.paragraphs if p.text.startswith(prefix)]
    assert len(hits) >= 1, prefix
    for p in hits[:n]:
        setp(p, text)
    return hits[0]


def after(p, text):
    from copy import deepcopy
    new = deepcopy(p._element)
    p._element.addnext(new)
    from docx.text.paragraph import Paragraph
    q = Paragraph(new, p._parent)
    setp(q, text)
    return q


# Video notes (honest)
p = rep('My understanding is that authentication establishes',
        'My understanding is that authentication establishes who the user is; authorization determines what that user can do. I use a form-encoded /token endpoint, hash passwords using Argon2id, issue a signed JWT and load the current user through a dependency. I check ownership on the server even when a button is hidden in the UI. The same approach protects both the task exercise and the ticket lab. Status of this video: I have not yet confirmed that I watched the 04:56:21-06:30:32 segment, so these notes come from the practical work and the instructor whiteboard topics, not from playback claims.')
rep('I relate the risks to the ticket application',
    'I relate the risks to the ticket application: object-level access checks, safe database queries, secure configuration and dependency monitoring are part of my implementation and review, not just frontend features. I have not yet confirmed the first 11 minutes with the instructor, so the table below is based on the official OWASP 2025 category list and my own review of this code base.')
rep('My approach is to ask for a small endpoint',
    'My approach is to ask for a small endpoint, inspect the proposed code and verify the security properties with tests before integrating it. I check password handling, token validation, role assignment and object ownership. I do not accept an AI suggestion solely because it compiles. I have not yet confirmed the first 10 minutes of this video; the practical review is in section 6.')

# OWASP cases with real locations
rep('Broken access control:',
    'Broken access control: the archived Day 11 API (reference/before/fs-api/day10/api.py) has no authentication at all, so any caller can read or change any ticket or task by ID. In the current code, owned_task and owned_ticket in fs-api/day10/api.py call owner() from fs-api/day12/security.py, and list queries add a where clause on the owner before pagination. Confirmed by tests: another employee gets 403, no token gets 401, and the endpoint matrix in section 8 shows no unprotected object route.')
rep('Injection:',
    'Injection: the archived and current code use SQLAlchemy expressions, so I did not find an SQL injection in either. The unsafe pattern is an isolated review example, not code from the app: db.execute(text(f"SELECT * FROM users WHERE email=\'{email}\'")) from the AI draft in evidence/ai-review.md, never run. My login uses select(User).where(User.email == form.username.lower()) (fs-api/day10/api.py), which binds the value. The probe username " \' OR 1=1 -- " returns 401 in tests/test_day12.py and in my endpoint matrix run.')
rep('Misconfiguration:',
    'Misconfiguration: this is a review finding, not a scanner finding. A wildcard CORS origin or a hardcoded signing key (flaw 1 in the AI draft) would be the risky pattern. The current CORS allowlist in fs-api/day10/api.py contains only http://localhost:5174 and http://127.0.0.1:5174 (I changed it from 5173 because the Day 11 dev server holds that port), and JWT_SECRET is read from the environment with a 32-character minimum (fs-api/day12/security.py). Bandit reported no misconfiguration issue. Production TLS and a secret store are still not in place.')

rep('My local registration and login result:',
    'My local registration and login result (scripts/api_evidence.py, saved in evidence/api-verification.txt): POST /register returned 201 and the role was employee even though I sent role=agent; the response had no password fields. The database held an Argon2id hash for that user (read-only check of day12_local.db: every stored hash starts $argon2id$v=19$m=65536,t=3,p=4$, 97 characters; salt and digest redacted in the screenshot). A correct login returned 200 and /me returned 200; a wrong password returned 401. The pytest suite also shows a SQL-injection-style login returns 401.')
rep('My token decoding result:',
    'My token decoding result: I generated a separate demonstration token with PyJWT and a throwaway key that is not the project secret (claims: sub=demo-user-42, iss=employee-support, aud=ticket-api, 30-minute lifetime, already expired). I pasted only that token into https://jwt.io, which decoded header alg=HS256, typ=JWT and the five claims; the signature showed as invalid because I did not enter any key. No real login token or secret was used. The verified claims of a real local token (printed by api_evidence.py without the token itself) were sub, iat, exp 30 minutes after iat, iss=employee-support and aud=ticket-api.')
after([p for p in d.paragraphs if p.text.startswith('My token decoding result:')][0],
      'In short: sub is the user ID, iat the issue time, exp the expiry that the server rejects after it passes, iss and aud bind the token to this issuer and API, alg tells the verifier which signature algorithm was used (the server accepts only HS256 and ignores what the token claims), and typ=JWT is the media-type hint. Decoding is not verification: jwt.io showed claims even though the signature check failed.')
rep('My API verification:',
    'My API verification (live local API on port 8012): PATCH on a task owned by the second employee returned 401 with no token, 403 for the other employee, 200 for the owner and 200 for the agent. The employee ticket list had total=1 and the agent list total=2. The same patterns for every endpoint are in section 8.')
rep('My actual AI tool, response findings and changes:',
    'My actual AI tool, response findings and changes: the tool was Claude Code (claude-sonnet-5-5), the same session that ran this lab; I did not use Cursor. The saved prompt, the draft response and the review are in evidence/ai-review.md. Because this session was asked for an insecure draft, Claude Code deliberately wrote a tutorial-style endpoint, and I did not run or commit it. I found ten flaws: a hardcoded key, credentials in the query string, MD5, SQL built with an f-string, a 404 that reveals whether an account exists, a role in the token with no exp/iss/aud, the whole user row (including the hash) returned, signature verification disabled, no ownership checks and no rate limiting. The repository already fixed nine of these; rate limiting is not implemented and stays an open production control. After the review I rejected the draft entirely, changed no login code, and added six backend tests (tests/test_day12_extra.py) covering alg=none, wrong-secret, wrong-audience, wrong-issuer, missing-exp and HS512 tokens, escalation attempts, list scoping, legacy rows and password fields in JSON.')
rep('My employee browser result:',
    'My employee browser result: signed in as the seeded employee (Anita Rao | employee) in Chromium at localhost:5174, the ticket list showed only her own ticket (#1). Ravi Kumar\'s ticket never appears, and the Change status control is absent. A Playwright test also calls the API directly with her token: GET and PATCH on the other employee\'s ticket return 403, a status change on her own ticket returns 403 and a list without a token returns 401. One limitation I observed: on her ticket the comments written by the agent show as "User 3" because /users returns only the employee herself; this is a display issue that follows from limiting the user list, not an access problem.')
rep('My agent browser result:',
    'My agent browser result: signed in as the seeded agent (Support Agent | agent) the list showed 2 tickets (Anita Rao #1 and Ravi Kumar #2). I opened #2, changed the status and saved; the UI showed "Status updated." and the new status. The comment form shows "Comment author: Support Agent", and the Playwright test that posts a comment shows the agent as the author. The API refuses a comment whose user_id differs from the signed-in user (403 in every matrix row).')
rep('My test execution:',
    'My test execution: python -m pytest -v from fs-api ran 35 tests and all passed (29 starter tests plus the 6 tests I added in tests/test_day12_extra.py); 16 of them are the endpoint matrix cases with no token, employee and agent. I found no defect in the starter authorization code, so I changed no expected status and no permission code. The table below is the intended policy; the observed status codes I recorded with scripts/endpoint_matrix.py (evidence/endpoint-matrix.txt) matched it for every row, including 403 on another user\'s resources and on a spoofed comment author. One behaviour I noticed: an employee asking for a ticket ID that does not exist gets 404 while another employee\'s ticket gives 403, so IDs can be enumerated; I recorded this as a residual risk rather than changing the contract. Public POST /register and POST /token are tested separately; they are not expected to require an existing token.')
rep('My SAST results:',
    'My SAST results: Bandit 1.9.4 (Python 3.12.16, 2026-12-01). Baseline reference/before/fs-api/day10 (229 lines): 0 issues, exit code 0. Current fs-api/day10 and fs-api/day12 (330 lines): 1 issue, Low severity / Medium confidence, B105 "possible hardcoded password: \'bearer\'" at fs-api/day10/api.py:107, exit code 1. I triaged it as a false positive, because it is the OAuth token_type value returned to the client and not a credential. I left it unsuppressed in the raw report (no nosec). Zero high and zero medium findings remain. The baseline has no findings because it has no authentication code to flag, so the counts do not show that it was more secure; the manual tests do that.')
rep('My Python audit results:',
    'My Python audit results: pip-audit 2.10.1, 2026-12-01, with the advisory service reachable. Baseline requirements (27 resolved packages) and current requirements (33 resolved packages, adding PyJWT 2.15.1, argon2-cffi 25.1.0 and python-multipart 0.0.34) both reported "No known vulnerabilities found", exit code 0. No Python upgrades were required. The resolved versions are saved in evidence/pip-resolved-before.txt and pip-resolved-after.txt.')
rep('My npm audit results:',
    'My npm audit results: npm 11.12.1 on Node v24.15.0. There was no historic lockfile, so the baseline is the original reference/before/frontend manifest freshly resolved with npm install --package-lock-only, not a historic install. The baseline and my first current audit both reported 30 vulnerabilities (10 high, 20 moderate, 0 critical). All came through one direct dev dependency, lighthouse 12.8.2 (puppeteer-core, proxy-agent, basic-ftp, zod and related packages); it is not imported by the app, build or tests. I upgraded it to lighthouse ^13.6.0 (outside the affected range, a major version bump, without npm audit fix --force). The re-audit found 0 vulnerabilities, and the production build, Playwright tests and backend tests were rerun and passed. Zero critical or high findings are open.')
rep('My final results:',
    'My final results: npm run build (tsc --noEmit and vite build) succeeded with 36 modules transformed. Playwright with Chromium ran 4 tests and all passed (2 starter tests, 2 added: comment author and direct API denial). The backend ran 35 tests and all passed. Scans: Bandit has 1 Low false positive and no medium/high, pip-audit has 0, and npm audit has 0 after remediation. Test data note: the browser run used the local seeded database, and it contains my extra practice user, task and comments.')
rep('Additional production hardening:',
    'Implemented controls above are verified for this local training app only. I am not claiming production readiness. Still missing: HTTPS/TLS, login throttling or lockout (flaw 10 in my AI review), account recovery, token revocation or session policy, secret-store management and security monitoring/alerting.')

# threat table
t = d.tables[-1] if len(d.tables[-1].rows) == 6 else [x for x in d.tables if len(x.rows) == 6][0]
texts = [
    'Implemented: owned_task/owned_ticket checks and lists scoped before pagination; verified by 35 backend tests (403 for other users) and a browser/API test. Open: IDs are enumerable (404 vs 403).',
    'Implemented: Argon2id (m=65536,t=3,p=4); no password fields in any JSON response (tested). Open: no throttling, no account recovery, no TLS locally.',
    'Implemented: HS256 only, issuer, audience, exp and required claims; key from environment (32+ chars); alg=none, wrong key, wrong aud/iss and expired tokens rejected. Open: no revocation, no key rotation, 30-minute token in browser memory.',
    'Implemented: /register always creates employees, agents come only from the seed script, POST /users needs an agent, comment author must equal the signed-in user (403 tested). Open: no admin audit log.',
    'Implemented: bound SQLAlchemy queries, input limits, Bandit (1 Low false positive), pip-audit (0) and npm audit (30 reduced to 0 via lighthouse 13.6.0). Open: repeat scans in CI and watch advisories.',
]
for i, tx in enumerate(texts, 1):
    cell = t.rows[i].cells[1]
    setp(cell.paragraphs[0], tx)

# deliverables
rep('My deliverables are',
    'My deliverables are the authentication code, authorization test matrix, before/after scan reports and the five-threat list. The lab rubric covers authentication correctness, authorization tests, password and secret handling, scan remediation and threat-list quality. The target is an average of at least 3.5/5, no criterion below 3, no unresolved critical/high findings and a quiz score of at least 80%. Current status: no critical/high finding is open by my scans. I have not received any reviewer score or quiz result; I complete the LMS and reviewer assessment separately. Not yet done: confirming/watching the three videos with the instructor and any notes taken from them; running on Node 22 (Node v24.15.0 was installed) and the tests on a pre-provisioned database in CI.')
d.save(root / 'Day_12_Updated_Text.docx')
print('saved')
