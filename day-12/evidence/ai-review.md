# AI-assisted login endpoint review (Day 12)

**Tool used:** Claude Code (model `claude-sonnet-5-5`), the same session that executed this lab. Cursor was **not** used.
**Date:** 2026-12-02. The draft below is text only. I did not save it as a source file, run it or add it to the repo.

## Prompt (exact, from the lab document)

> Propose a FastAPI login endpoint for the existing user model. Explain how it handles password hashing, token expiry, key storage, failure responses and current-user authorization. Keep changes focused and identify security trade-offs.

Note: the task asked Claude Code for an insecure draft to review. So Claude Code deliberately wrote the naive tutorial-style version below, ignoring the repository's `CLAUDE.md` rules. It is not what Claude Code would produce when following those rules. The draft was written inside the coding session, not in a separate chat.

## Response (draft, never executed)

```python
# DRAFT - NOT RUN, NOT COMMITTED
import hashlib, jwt, datetime
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import text

SECRET = "supersecret"                       # (1)

@app.post("/login")
def login(email: str, password: str, db=Depends(get_db)):          # (2)
    pw = hashlib.md5(password.encode()).hexdigest()                 # (3)
    row = db.execute(text(f"SELECT * FROM users WHERE email='{email}' AND password_hash='{pw}'")).first()  # (4)
    if not row:
        raise HTTPException(404, "No such user or wrong password")  # (5)
    token = jwt.encode({"sub": row.id, "role": row.role}, SECRET)   # (6)
    return {"token": token, "user": dict(row._mapping)}             # (7)

def current_user(token: str):
    return jwt.decode(token, SECRET, options={"verify_signature": False})  # (8)
```

Trade-off the draft claimed: "simple, no dependencies beyond PyJWT, fast to read."

## Flaws I found

| # | Flaw | Risk / OWASP 2025 | Secure implementation in this repo |
|---|------|-------------------|------------------------------------|
| 1 | Hardcoded signing key | A04 Cryptographic Failures, A02 Misconfiguration | `JWT_SECRET` read from the environment, at least 32 characters, else `RuntimeError` (`day12/security.py:secret`) |
| 2 | Credentials in the query string, so they land in logs, history and proxies | A04/A09 | Form body on `POST /token` via `OAuth2PasswordRequestForm` |
| 3 | MD5, unsalted and fast | A04 | Argon2id (`argon2-cffi`), per-password salt, stored hash starts `$argon2id$v=19$m=65536,t=3,p=4$` |
| 4 | SQL built by f-string, so `' OR 1=1 --` rewrites the query | A05 Injection | `select(User).where(User.email==form.username.lower())` binds the value. The SQLi-style login probe returns 401 |
| 5 | Distinct 404 message, so it enumerates accounts | A07 | One generic 401 `Invalid credentials` with a `WWW-Authenticate` header, for both an unknown user and a wrong password |
| 6 | Role in the token, no `exp`/`iat`/`iss`/`aud`, algorithm left to default | A07, A01 | Claims `sub, iat, exp(30 min), iss, aud`. The role is **not** in the token and is re-read from the DB on every request |
| 7 | Returns the whole row, including `password_hash` | A04/A01 | `TokenOut` returns only `access_token` and `token_type`. `UserOut` has no password fields |
| 8 | `verify_signature: False`, so any forged token is accepted | A07 Authentication Failures | `jwt.decode(..., algorithms=['HS256'], issuer=, audience=, options={'require': [...]})` |
| 9 | No ownership or role check anywhere after login | A01 Broken Access Control | `owned_task`/`owned_ticket`, `owner()` and `agent()` on every object route, with 401 and 403 tests |
| 10 | No throttling or lockout | A06/A07 | **Not implemented.** Outstanding production control |

## What changed after the review

- I rejected the draft in full. I did not merge any lines from it.
- I compared each flaw with the existing secure code. The repository already contained fixes for 1 to 9.
- I added tests that target the draft's flaws:
  - `tests/test_day12_extra.py::test_forged_and_malformed_tokens_rejected` covers the `alg:none`, wrong-secret, wrong-aud/iss, missing-exp, HS512 and unknown-user tokens that flaw 8 would accept.
  - The same file adds privilege-escalation, scoping, legacy-row and no-password-field tests.
- I made no source changes to the login code. The review confirmed the controls that were already there. Flaw 10 (rate limiting) stays open.
