"""Update Day_14_Hands_On.docx in place with the recorded Gemini run (evidence/ files only)."""
import csv, json, copy
from pathlib import Path
from docx import Document
root = Path(__file__).resolve().parents[1]
EV = root / 'evidence'
doc = Document(root / 'Day_14_Hands_On.docx')
P = doc.paragraphs

def set_text(p, text):
    """Replace paragraph text while keeping the first run's formatting."""
    runs = p.runs
    if not runs: p.add_run(text); return
    runs[0].text = text
    for r in runs[1:]: r._element.getparent().remove(r._element)

def find(prefix):
    hits = [p for p in P if p.text.startswith(prefix)]
    assert len(hits) == 1, (prefix, len(hits))
    return hits[0]

def caption(table_index, text):
    cell = doc.tables[table_index].cell(0, 0)
    lines = cell.paragraphs
    # keep [[SCREENSHOT_NN]] marker paragraph, rewrite the description line
    for para in lines:
        if para.text and not para.text.startswith('[[') and not para.text.startswith('Save as'):
            set_text(para, text); return
    raise AssertionError(table_index)

call = json.loads((EV / 'gemini-call.txt').read_text(encoding='utf-8'))
call35 = json.loads((EV / 'gemini-call-3.5-flash.txt').read_text(encoding='utf-8'))
emails = [json.loads(l) for l in (EV / 'gemini-emails.txt').read_text(encoding='utf-8').splitlines() if l.startswith('{')]
live = json.loads((EV / 'live-capture.json').read_text(encoding='utf-8'))
summary = json.loads((EV / 'evaluation-summary.json').read_text(encoding='utf-8'))
rows = list(csv.DictReader((EV / 'evaluation.csv').open(encoding='utf-8')))
def stream_stats(name):
    last = (EV / name).read_text(encoding='utf-8').strip().splitlines()[-1]
    return dict(kv.split('=') for kv in last.split('] ')[1].split())
sync, asyn = stream_stats('gemini-sync.txt'), stream_stats('gemini-async.txt')
correct = sum(r['correct'] == 'True' for r in rows); valid = sum(r['valid'] == 'True' for r in rows)
wrong = [r for r in rows if r['correct'] != 'True']
tri = live['triage']['attempts'][-1]; net = live['reactChat']['network'][0]
sdk = live['chatsdk']['samples']; sdk_stream = [s for s in sdk if s['status'] == 'streaming']

set_text(P[1], 'Execution status: local verification and live exercises complete with Google Gemini as the provider; the 20-case evaluation ran but missed its targets because the free-tier quota ran out (see section 9). '
         'The Anthropic and OpenAI exercises ran against Gemini because I had no approved key for those providers. '
         'Prescribed viewing and the official LMS quiz are still mine to complete.')
set_text(P[2], 'Execution record: backend tests, migration, browser tests, the live Gemini exercises, live streaming chat in both apps, '
         'a live triage suggestion and the 20-case evaluation are recorded below with the actual outputs saved in evidence/.')

set_text(find('I reviewed the six prescribed lesson links'),
         'I reviewed the six prescribed lesson links and used the listed API documentation and the local code for the practical notes below. '
         'Playback and transcripts were unavailable during this run. I still need to complete the prescribed viewing and the official LMS quiz. '
         'I had only a Google Gemini key, so I added a gemini provider to the service and ran every live exercise with the google-genai SDK. '
         'The Anthropic and OpenAI code paths remain in place for an approved key.')

set_text(find('I use a top-level system instruction and a user message in the Messages API'),
         'The Messages API takes a top-level system instruction and a user message in the messages array; my anthropic path still joins the text blocks and reads usage. '
         f'With no Anthropic key I ran the same exercise against Gemini, where the instruction goes in system_instruction and the question in contents. '
         f'{call["model"]} answered the fictional VPN question with a seven-step checklist (internet, credentials and MFA, gateway address, client restart, network restrictions, help desk). '
         f'usage_metadata reported {call["input_tokens"]} input and {call["output_tokens"]} output tokens, and the call took {call["latency_ms"]/1000:.1f} s.')
set_text(find('Command: python scripts/exercises.py anthropic'),
         'Command: python scripts/exercises.py gemini (substitute for python scripts/exercises.py anthropic), GEMINI_MODEL=gemini-3-flash-preview')
set_text(find('Screenshot 1 '), 'Screenshot 1 – Gemini API call (Anthropic substitute)')
set_text(find('I send the same instruction and VPN question as instructions and input'),
         'The Responses API takes instructions and input and returns output_text; my openai path still uses that shape. '
         f'Without an OpenAI key I compared two Gemini models on the identical prompt instead. {call35["model"]} returned a similar checklist with '
         f'{call35["input_tokens"]} input and {call35["output_tokens"]} output tokens in {call35["latency_ms"]/1000:.1f} s, against '
         f'{call["output_tokens"]} output tokens in {call["latency_ms"]/1000:.1f} s for {call["model"]}. Input counts matched because the prompt was identical. '
         f'After that call {call35["model"]} began returning 429 quota and 503 demand errors, so I used {call["model"]} for the remaining runs.')
set_text(find('Command: python scripts/exercises.py openai'),
         'Command: python scripts/exercises.py gemini with GEMINI_MODEL=gemini-3.5-flash (substitute for python scripts/exercises.py openai)')
set_text(find('Screenshot 2 '), 'Screenshot 2 – Second Gemini model on the same prompt (OpenAI substitute)')

set_text(find('I define name, company and intent in a Pydantic model'),
         'I define name, company and intent in a Pydantic model, pass its JSON schema to Gemini as response_json_schema and validate the reply before printing it. '
         f'All five fictional emails returned valid objects with the stated name, company and intent, using {sum(e["input_tokens"] for e in emails)} input and '
         f'{sum(e["output_tokens"] for e in emails)} output tokens in total. Triage uses the same pattern with fixed category and priority values. '
         'The controlled retry test recovered from an invalid category on its second attempt.')
set_text(find('I use a normal iterator for the synchronous stream'),
         'I use generate_content_stream for the synchronous stream and await client.aio.models.generate_content_stream with async for for the asynchronous stream, '
         'flushing each chunk as it arrives. I measured first-chunk and total time in the script: '
         f'sync {sync["chunks"]} chunks, first chunk {int(sync["first_chunk_ms"])/1000:.1f} s, total {int(sync["total_ms"])/1000:.1f} s; '
         f'async {asyn["chunks"]} chunks, first chunk {int(asyn["first_chunk_ms"])/1000:.1f} s, total {int(asyn["total_ms"])/1000:.1f} s. '
         'Most of the wait was before the first chunk; the text then arrived within about a second. '
         'The Gemini service was unstable during the run (503, 504 and dropped connections), so the script retries a failed stream up to three times and prints each failed attempt, which is visible in the capture.')

set_text(find('I use useChat to manage client messages and status'),
         'I use useChat to manage client messages and status. The Next.js route converts UI messages and uses streamText to return a UI message stream. '
         'I added @ai-sdk/google so the route uses Gemini when LLM_PROVIDER=gemini and OpenAI otherwise; the key is read on the server only.')
set_text(find('I upgraded the separate app to Next.js 16.5.0'),
         'I upgraded the separate app to Next.js 16.5.0 and scoped an Undici override to the AI SDK dependency that pulled in the vulnerable package. '
         'After adding @ai-sdk/google the production build passed and npm audit still reported zero vulnerabilities. '
         f'In Chromium, useChat moved from submitted to streaming after {sdk_stream[0]["ms"]/1000:.1f} s, the assistant text grew in {len(sdk_stream)} steps from '
         f'{sdk_stream[0]["chars"]} to {sdk_stream[-1]["chars"]} characters, and the status returned to ready at {sdk[-1]["ms"]/1000:.1f} s.')
set_text(find('I used a fresh Chromium session to sign in as the agent'),
         'I used a fresh Chromium session to sign in as the agent and submit the fictional VPN question. '
         f'The authenticated POST /chat returned {net["status"]} with {net["contentType"]} and Cache-Control {net["cacheControl"]}. '
         f'The first byte arrived after {net["timing"]["responseStart"]/1000:.2f} s and the response ended at {net["timing"]["responseEnd"]/1000:.1f} s; '
         'React appended the reply in several steps through a stream reader and TextDecoder. With the provider disabled, the same endpoint returns the manual-support message (covered by Playwright).')

set_text(find('I verified the agent-only workflow with two controlled suggestions'),
         f'With Gemini enabled, the fictional "Training VPN outage" ticket received a live suggestion of {tri["suggestion"]["category"]}/{tri["suggestion"]["priority"]} '
         f'and an editable draft reply in {tri["metrics"]["latency_ms"]/1000:.1f} s using {tri["metrics"]["input_tokens"]} input and {tri["metrics"]["output_tokens"]} output tokens. '
         'I verified the review workflow with two controlled suggestions: I accepted network/high unchanged and edited network/high to network/medium on a second ticket. '
         'In both cases the form showed the reviewed values and the ticket API returned those values after creation. The review endpoint wrote decision metadata and the reply stayed a draft.')

set_text(find('I kept the fixed labels for all 20 fictional tickets'),
         f'I kept the fixed labels for all 20 fictional tickets and ran python scripts/evaluate.py once with {call["model"]}. '
         'The table lists every case from evidence/evaluation.csv.')
# Rebuild the 20-row table with the actual results.
t = doc.tables[13]
cols = ['ID', 'Ticket', 'Expected', 'Predicted', 'Valid', 'Correct', 'Tokens in/out', 'Latency (ms)', 'Mode']
titles = {r.cells[0].text: r.cells[1].text for r in t.rows[1:]}
tbl = t._tbl
grid = tbl.tblGrid
for tr in t.rows:
    while len(tr.cells) < len(cols):
        tc = copy.deepcopy(tr.cells[-1]._tc); tr._tr.append(tc)
for _ in range(len(cols) - len(grid.findall('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}gridCol'))):
    grid.append(copy.deepcopy(grid[-1]))
def put(cell, text):
    set_text(cell.paragraphs[0], str(text))
for j, c in enumerate(cols): put(t.rows[0].cells[j], c)
by_id = {r['id']: r for r in rows}
for tr in t.rows[1:]:
    r = by_id[tr.cells[0].text]
    vals = [r['id'], titles[r['id']], r['expected_category'], r['predicted_category'] or '—', r['valid'], r['correct'],
            f"{r['input_tokens']}/{r['output_tokens']}", f"{float(r['latency_ms']):.0f}", r['mode']]
    for j, v in enumerate(vals): put(tr.cells[j], v)
from docx.shared import Inches, Pt
widths = [0.35, 1.35, 0.8, 0.8, 0.5, 0.6, 0.85, 0.75, 0.8]
for tr in t.rows:
    for j, w in enumerate(widths):
        tr.cells[j].width = Inches(w)
        for para in tr.cells[j].paragraphs:
            for run in para.runs: run.font.size = Pt(8.5)

set_text(find('My targets are 16 correct categories'),
         f'My targets were 16 correct categories out of 20 (80%) and 19 valid responses out of 20 (95%), with manual fallbacks counted in both denominators. '
         f'The run produced {correct} correct and {valid} valid out of 20; {"both targets were met" if correct >= 16 and valid >= 19 else "both targets were missed" if correct < 16 and valid < 19 else ("the accuracy target was met and the validity target was missed" if correct >= 16 else "the validity target was met and the accuracy target was missed")}. '
         + (f'{summary["manual_fallbacks"]} cases fell back to manual triage after both attempts failed with provider errors, and they count as invalid and incorrect. ' if summary['manual_fallbacks'] else '')
         + (lambda failed, miss: (f'Every one of the {20 - len(failed)} answered cases was categorised correctly. ' if not miss else
             'Misclassified: ' + ', '.join(f"#{r['id']} expected {r['expected_category']} got {r['predicted_category']}" for r in miss) + '. ')
            + (f"The failed cases were #{', #'.join(r['id'] for r in failed)}. " if failed else ''))(
             [r for r in wrong if r['mode'] == 'manual'], [r for r in wrong if r['mode'] != 'manual'])
         + 'Command: python scripts/evaluate.py (EVAL_PAUSE_S=5 spaces the calls for free-tier limits; the pause is outside measured latency).')

res = {'Category accuracy': f"{summary['category_accuracy_pct']:.0f}% ({correct}/20)",
       'Schema validity': f"{summary['valid_pct']:.0f}% ({valid}/20)",
       'Mean response latency': f"{summary['mean_latency_ms']/1000:.1f} s",
       'Known input/output tokens': f"{summary['known_input_tokens']} / {summary['known_output_tokens']}",
       'Manual fallbacks': str(summary['manual_fallbacks'])}
for tr in doc.tables[14].rows:
    k = tr.cells[0].text
    if k in res: put(tr.cells[1], res[k])
set_text(find('I limited this run to local verification'),
         f'I ran the evaluation with {call["model"]} as the live provider. Accuracy was {summary["category_accuracy_pct"]:.0f}% and schema validity {summary["valid_pct"]:.0f}%, '
         f'with {summary["manual_fallbacks"]} manual fallbacks. Mean latency was {summary["mean_latency_ms"]/1000:.1f} s per case, mostly time to first token on the preview model. '
         'Token totals are those reported by usage_metadata; a failed call reports no usage, so its cost is unknown. '
         + ('The prompt and expected labels were not changed, and because both targets were met I did not rerun.' if summary['meets_accuracy_and_validity_targets']
            else 'The shortfall comes from provider availability rather than classification: case 8 failed after a long server timeout, and cases 14, 15 and 17-20 '
                 'failed within about two seconds. A probe straight after the run returned HTTP 429 (free-tier quota exceeded) on both working keys. '
                 'I did not change the prompt or the expected labels. This run is kept as recorded; a rerun on a key with available quota is needed to measure the targets fairly, and I will keep both runs.'))

set_text(find('I have local code, migration and test evidence'),
         'I have local code, migration and test evidence, the controlled triage and fallback results, and live Gemini evidence for every exercise and the 20-case evaluation. '
         'The provider comparison is between two Gemini models rather than Anthropic and OpenAI, because those keys were not available. '
         'I still need to complete the prescribed viewing and the official assessment. The rubric target is an average of 3.5 out of 5 with each criterion at least 3. The quiz target is 80%.')
refs = find('OpenAI structured outputs:')
refs.add_run('\nGemini structured output: https://ai.google.dev/gemini-api/docs/structured-output'
             '\nGemini streaming (google-genai): https://ai.google.dev/gemini-api/docs/text-generation'
             '\nAI SDK Google provider: https://ai-sdk.dev/providers/ai-sdk-providers/google-generative-ai')

doc.save(root / 'Day_14_Hands_On.docx')
print('report updated:', correct, 'correct,', valid, 'valid')
