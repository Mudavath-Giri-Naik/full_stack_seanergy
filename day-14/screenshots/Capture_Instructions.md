# Day 14 evidence capture

Remaining captures are 01 through 07 and 11. Local captures 08, 09, 10 and 12 already exist. Capture 08 documents controlled suggestions reviewed through the browser and persisted by the local API. The steps below can refresh any existing capture.

From PowerShell, switch to the Day 14 directory and activate its local environment.

```powershell
Set-Location E:\full_stack_seanergy\day-14
. .\.venv\Scripts\Activate.ps1
```

Set only the approved provider variables in a private shell before the live steps. Confirm the exact model IDs and spend limit first. Use fictional inputs throughout. The setup below prompts for secrets without displaying them. Run only the lines for approved providers.

```powershell
$env:OPENAI_MODEL = Read-Host 'Approved OpenAI model ID'
$env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'OpenAI key' -AsSecureString)).Password
$env:ANTHROPIC_MODEL = Read-Host 'Approved Anthropic model ID'
$env:ANTHROPIC_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'Anthropic key' -AsSecureString)).Password
$env:LLM_APPROVED = '1'
$env:LLM_PROVIDER = Read-Host 'Approved default provider for email, triage, and evaluation (openai or anthropic)'
```

Use Windows Snipping Tool (Win+Shift+S) and save PNGs in `E:\full_stack_seanergy\day-14\screenshots`. Capture only the specified output. Keep credentials, authorization headers, and real personal data outside the crop. For the provider examples, retain evidence text after reviewing it for sensitive content.

| PNG | Command or URL | What to capture |
| --- | --- | --- |
| `01.png` | `python scripts/exercises.py anthropic` | Claude response to the fictional VPN question and reported input/output token counts. |
| `02.png` | `python scripts/exercises.py openai` | OpenAI response to the same question and reported input/output token counts. |
| `03.png` | `python scripts/exercises.py emails` | All five successful Pydantic-validated name/company/intent objects. |
| `04.png` | `python scripts/exercises.py sync` then `python scripts/exercises.py async` | Both live runs with output appearing during the stream. Two real captures can be combined. |
| `05.png` | `http://127.0.0.1:3000` | Submit "What should I check when a VPN fails?" Show incrementally growing assistant text and the useChat status. |
| `06.png` | `http://127.0.0.1:5174` | As the agent, open AI chat, open DevTools Network, filter to chat, and submit the fictional VPN question. Show the reply and POST /chat row. Keep request headers closed. |
| `07.png` | `http://127.0.0.1:5174` | New ticket, enter "Training VPN outage" and "A fictional employee cannot connect to VPN", then click Suggest category & priority. Show category, priority, draft reply and reported metrics. |
| `08.png` | Same UI, then `Get-Content .\fs-api\triage-events.jsonl -Tail 4` from the root | Accept one suggestion unchanged. On another ticket edit priority, apply, select a fictional requester and save. Show the saved ticket category and priority plus metadata-only audit records. |
| `09.png` | Restart FastAPI with `LLM_APPROVED=0` and `LLM_PROVIDER=disabled`. Use the same New ticket flow. In fs-api run `python -m pytest tests/test_day14.py -k 'retry or timeout or schema or rate_limit' -v`. | Manual-triage message and enabled manual fields with passing controlled retry checks. |
| `10.png` | In fs-api run `python -m pytest tests/test_day14.py -k 'mask or routes' -v` and `Get-Content .\triage-events.jsonl -Tail 4`. | Passing masking and metadata checks and only the safe audit fields. |
| `11.png` | `python scripts/evaluate.py`, then `Get-Content evidence/evaluation-summary.json` and `Import-Csv evidence/evaluation.csv \| Format-Table id,expected_category,predicted_category,valid,correct,input_tokens,output_tokens,latency_ms,mode`. | The 20 actual rows and summary. Preserve both evidence files before an approved rerun. |
| `12.png` | `Get-Content evidence/backend-tests.txt,evidence/migration.txt,evidence/frontend-build.txt,evidence/playwright.txt` | Successful fresh backend tests, migration head, production build and browser test totals. |

Run each app in its own PowerShell. Use the approved environment for live runs. Stop the Day 14 disabled-provider process with Ctrl+C in its own terminal before reusing its port.

```powershell
# FastAPI from day-14, after activating the venv
Set-Location fs-api
$env:DAY14_FRONTEND_ORIGIN = 'http://127.0.0.1:5174'
python ../scripts/local_env.py python -m uvicorn day10.api:app --host 127.0.0.1 --port 8000 --no-access-log
```

```powershell
# React from day-14
Set-Location frontend
$env:VITE_API_BASE_URL = 'http://127.0.0.1:8000'
$env:DAY14_FRONTEND_ORIGIN = 'http://127.0.0.1:5174'
npm run dev -- --host 127.0.0.1 --port 5174
```

```powershell
# Vercel exercise from day-14 with approved OpenAI settings
Set-Location chat-sdk
npm run dev
```

Sign in to React as the seeded support agent. Retrieve the generated password in your private editor and close it before capturing. After reviewing the report and updating it with the approved live results, run `python scripts/insert_screenshots.py` from the root. Complete the prescribed viewing and official LMS quiz separately.
