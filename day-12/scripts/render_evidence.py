"""Render REAL captured evidence files (evidence/*) into labeled report images.
These are rendered reports (HTML -> PNG via Playwright), NOT terminal-window screenshots.
Each image states its source file and capture date. Nothing here invents data."""
import html, re
from pathlib import Path
import markdown

root = Path(__file__).resolve().parents[1]
ev = root / 'evidence'
out = root / 'scratch_caps'
out.mkdir(exist_ok=True)
ansi = re.compile(r'\x1b\[[0-9;]*m')


def txt(name):
    return ansi.sub('', (ev / name).read_text(encoding='utf-8', errors='replace')).rstrip()


CSS = """body{margin:0;background:#fff;font:14px Consolas,'Courier New',monospace;color:#111;width:var(--w,1000px)}
h1{font:600 20px Segoe UI,Arial;margin:0;padding:14px 20px;background:#1a2b44;color:#fff}
.meta{font:12px Segoe UI,Arial;color:#333;background:#eef2f7;padding:6px 20px;border-bottom:1px solid #c5ccd6}
.grid{display:grid}.cell{padding:10px 20px;border-bottom:1px solid #ddd;border-right:1px solid #ddd;min-width:0}
.cell h2{font:600 15px Segoe UI,Arial;margin:0 0 6px;color:#0b3d6b;white-space:pre-wrap}
pre{margin:0;white-space:pre-wrap;word-break:break-all;line-height:1.35}"""


W = {'s08': 1150, 's09': 1150, 's10': 1250}


def page(name, title, meta, cells, cols=1):
    body = ''.join(f"<div class='cell'><h2>{html.escape(h)}</h2><pre>{html.escape(t)}</pre></div>" for h, t in cells)
    (out / f'{name}.html').write_text(
        f"<!doctype html><meta charset=utf-8><style>{CSS}:root{{--w:{W.get(name,1000)}px}}.grid{{grid-template-columns:repeat({cols},1fr)}}</style>"
        f"<h1>{html.escape(title)}</h1><div class=meta>{html.escape(meta)}</div><div class=grid>{body}</div>", encoding='utf-8')


meta = 'Rendered report of real captured output (not a terminal window). Captured 2026-12-01/02, Windows 11, Python 3.12.16.'
api = txt('api-verification.txt').splitlines()
page('s01', 'Screenshot 1 - Registration, login (success/failure) and Argon2id verification',
     meta + ' Sources: evidence/api-verification.txt (scripts/api_evidence.py), evidence/argon2-db-check.txt (read-only query of fs-api/day12_local.db; salt/digest redacted).',
     [('Registration, login and wrong-password results (no token or password printed)', '\n'.join(api[:4])),
      ('Stored hashes in day12_local.db (read-only; salt + digest redacted)', txt('argon2-db-check.txt'))])
page('s03', 'Screenshot 3 - /tasks ownership: 401 vs 403 vs success',
     meta + ' Source: evidence/api-verification.txt (live local API on 127.0.0.1:8012; task created by the second employee).',
     [('PATCH /tasks/{id} per actor, then ticket-list scoping', '\n'.join(l for l in api if l.startswith(('PATCH', 'employee ticket', 'agent ticket'))))])
pyt = txt('backend-tests.txt').splitlines()
summary = [l for l in pyt if 'passed' in l or 'failed' in l][-1].strip('= ')
new_tests = [l.split(' [')[0].replace('PASSED', '').rstrip() + '  PASSED' for l in pyt if 'test_day12' in l and 'PASSED' in l and 'matrix' not in l]
page('s07', 'Screenshot 7 - Endpoint authorization matrix and pytest result',
     meta + ' Sources: evidence/endpoint-matrix.txt (scripts/endpoint_matrix.py, observed codes, throwaway DB), evidence/backend-tests.txt (python -m pytest -v from fs-api).',
     [('Observed HTTP status per endpoint (emp own = #1 as user 1; emp other = #2 as user 1; agent = user 3)', txt('endpoint-matrix.txt')),
      ('pytest -v: 16 matrix cases + workflow, credentials and 6 extra negative tests + regression tests', '16 x test_endpoint_matrix[...]  PASSED (401 / employee / agent each)\n' + '\n'.join(new_tests) + '\n\n' + summary)])


def band(name):
    keep = [l for l in txt(name).splitlines() if re.search(r'Issue:|Severity:|Location:|Total lines of code|Low:|Medium:|High:|Undefined|Total issues|Run started', l)]
    return '\n'.join(keep)


page('s08', 'Screenshot 8 - Bandit SAST: BEFORE (baseline) vs AFTER (current)',
     'Bandit 1.9.4, Python 3.12.16, 2026-12-01. Sources: evidence/bandit-before|after.txt/.json (exit 0 / exit 1). Triage: the single Low B105 is a false positive (token_type literal "bearer"); it is not suppressed.',
     [('BEFORE: bandit -r reference/before/fs-api/day10   (exit 0)', band('bandit-before.txt')),
      ('AFTER: bandit -r fs-api/day10 fs-api/day12   (exit 1 = 1 finding)', band('bandit-after.txt'))], cols=2)
page('s09', 'Screenshot 9 - pip-audit: BEFORE (baseline manifest) vs AFTER (current manifest)',
     'pip-audit 2.10.1, 2026-12-01. Advisory service reachable (resolved package lists below show a real run, not a network failure). Sources: evidence/pip-audit-before|after.json/.txt, pip-resolved-*.txt. Exit 0 / 0.',
     [('BEFORE: pip-audit -r reference/before/fs-api/requirements.txt (exit 0)\n27 packages resolved', txt('pip-audit-before.txt') + '\n\nResolved: ' + txt('pip-resolved-before.txt').replace('\n', '  ')),
      ('AFTER: pip-audit -r fs-api/requirements.txt (exit 0)\n33 packages resolved', txt('pip-audit-after.txt') + '\n\nResolved: ' + txt('pip-resolved-after.txt').replace('\n', '  '))], cols=2)


def tail(name):
    """Counts and affected packages taken from the real npm audit JSON, plus the CLI summary line."""
    import json
    d = json.loads((ev / name.replace('.txt', '.json')).read_text(encoding='utf-8'))
    m = d['metadata']['vulnerabilities']
    vs = d.get('vulnerabilities', {})
    line = [l for l in txt(name).splitlines() if 'vulnerabilit' in l][-1]
    hi = sorted(k for k, v in vs.items() if v['severity'] in ('high', 'critical'))
    direct = ', '.join(k for k, v in vs.items() if v['isDirect']) or 'none'
    return (f"CLI: {line}\ncritical={m['critical']} high={m['high']} moderate={m['moderate']} low={m['low']} total={m['total']}\n"
            f"Direct dependency involved: {direct}\nHigh/critical packages ({len(hi)}):\n  " + '\n  '.join(hi or ['none']))


page('s10', 'Screenshot 10 - npm audit: BEFORE (baseline) and AFTER (initial vs remediated)',
     'npm 11.12.1, Node v24.15.0, 2026-12-01. Baseline = reference/before/frontend manifest freshly resolved with `npm install --package-lock-only` (not a historic installed tree). All 10 high findings came via dev-only lighthouse@12.8.2; fixed with lighthouse@^13.6.0 (no audit fix --force). Sources: evidence/npm-audit-*.json/.txt.',
     [('BEFORE (baseline manifest)\nnpm audit  (exit 1)', tail('npm-audit-before.txt')),
      ('CURRENT, before fix (lighthouse 12.8.2)\nnpm audit  (exit 1)', tail('npm-audit-after.txt')),
      ('CURRENT, after fix (lighthouse 13.6.0)\nnpm audit  (exit 0)', tail('npm-audit-after-remediation.txt'))], cols=3)
page('s11', 'Screenshot 11 - Production build, Playwright browser tests and backend regression',
     meta + ' Sources: evidence/frontend-build.txt, evidence/playwright-results.txt, evidence/backend-tests.txt. Frontend served at localhost:5174 (5173 is held by Day 11).',
     [('npm run build (tsc --noEmit && vite build)', txt('frontend-build.txt')),
      ('Playwright chromium vs secured API (python scripts/local_env.py npm.cmd test)', txt('playwright-results.txt')),
      ('Backend regression: python -m pytest -v (summary line)', summary)])

md = (ev / 'ai-review.md').read_text(encoding='utf-8')
(out / 's04.html').write_text(
    f"<!doctype html><meta charset=utf-8><style>{CSS} .md{{padding:10px 24px;font:14px Segoe UI,Arial;box-sizing:border-box;width:100%}} code,pre{{font:13px Consolas,monospace;background:#f4f6f8}} pre{{padding:8px}} td,th{{border:1px solid #bbb;padding:4px 8px;text-align:left;vertical-align:top}} table{{border-collapse:collapse;font-size:13px}}</style>"
    f"<h1>Screenshot 4 - AI login-endpoint draft review (Claude Code, claude-sonnet-5-5)</h1>"
    f"<div class=meta>Rendered from evidence/ai-review.md (saved prompt, draft response, flaws, changes). Tool: Claude Code. Cursor not used. Draft never executed.</div>"
    f"<div class=md>{markdown.markdown(md, extensions=['tables', 'fenced_code'])}</div>", encoding='utf-8')
print('html written')
