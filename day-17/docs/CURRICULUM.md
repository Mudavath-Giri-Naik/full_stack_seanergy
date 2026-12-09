# Day 17 | 01 FullStack | FS09
Source: original workbook rows 152–157

## Chrome DevTools breakpoint and network issue
Run Vite and the isolated debug backend on port 8017. Open /debug.html, set a source breakpoint in src/debug.tsx on the key calculation, click Calculate SLA, inspect key HIGH vs high, scope, watch and call stack, step through, uncheck isolated defect and confirm 24. Use Network tab on Network request to show 404 /debug/missing and 200 /debug/priority/high after correction. Do not use console.log as the debugging method.
## VS Code conditional breakpoint
Open root .vscode/launch.json, select Day 17 conditional breakpoint. Add a conditional breakpoint in day17/debug_exercise.py at key calculation (broken and priority == "high"). Request /debug/priority/high?broken=true in browser or curl, inspect watch/key/hours and stack, step into the failing 500 path, then request without broken and verify 200. Use real debugger screenshots; toggling the isolated defect demonstrates correction without harming main app.
## Async database and routers
Review fs-api/async_tasks/{tasks,auth,ai,db,main}.py. Start async_tasks.main:app on 8019, register/login and exercise CRUD with bearer token, verify 401/403, /summarize with disabled provider. Compare scripts/benchmark.py http://localhost:8019/benchmark/before and /benchmark/after under identical 60 requests/concurrency 10; report errors, mean and p95. Explain controlled blocking wait versus awaited wait, not a claim that real DB query optimization alone produced the change. If possible additionally profile a real tasks endpoint and document query behavior.
## Spec and plan
Review docs/SPEC.md, refine acceptance criteria, architecture and task mapping; preserve RBAC and privacy. Use local corpus with ten labeled queries, seed resolved tickets, add tests for unauthorized access, resolved-only results, exclusions, missing records, unavailable provider and score ordering.
## Embedding and Chroma retrieval
Install dependencies and execute test_chroma (must not skip). Start main day10.api:app. Use EMBEDDING_MODE=fixture for deterministic smoke testing only. For actual semantic evaluation set EMBEDDING_MODE=openai, LLM_APPROVED=1 and approved OPENAI_API_KEY/EMBEDDING_MODEL. Never transmit real customer records. Check model embedding and Chroma top three results with scores. Verify correct user scope, current ticket excluded, provider failure 503. Current design indexes eligible rows on each request; profile and improve if needed (e.g. cache masked document embeddings by model/content fingerprint, invalidate changed records, scope before ranking).
## React suggestions
Open the ticket detail after creating a new ticket, use Find similar tickets, inspect top three titles and cosine similarity, empty/error states and permissions. Add/execute Playwright test for suggestion panel and authorized ticket flow, build frontend.
## Ten-query relevance evaluation
Run scripts/evaluate.py against API with matching environment; review returned resolved ticket descriptions manually, fill manual_relevant and review_notes in evidence/retrieval.csv. Record actual relevant queries out of ten and expected-title hits separately. Do not equate deterministic lexical rankings with semantic API results or automatically fill human judgments. Verify local p95 under 1500 ms using repeated HTTP requests and error count, recording provider, warm/cold conditions and concurrency. If slow, profile and rerun; no invented p95.
## PR and reviewer evidence
Prepare actual diff, tests, spec and evaluation sheet. Open PR only with permission; include two technical reviewer questions about embedding scope and performance; reviewer feedback is external, not generated.

## Learning references
Debugging JavaScript – Chrome DevTools 101 | https://www.youtube.com/watch?v=H0XScE08hy8
Debug Python Like a Pro in VS Code | https://www.youtube.com/watch?v=06eQ41TuJRs
FastAPI course – async I/O and APIRouter | https://www.youtube.com/watch?v=iukOehU5aF4

Main lab target: manually judged relevance >=7/10; local p95 <1.5 s; spec, plan, PR, evaluation and demo. Reviewer walkthrough and score are separate human activities. No separate knowledge check listed.