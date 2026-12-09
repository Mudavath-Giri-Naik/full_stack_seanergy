# Similar resolved tickets

As an employee, I can retrieve up to three similar resolved tickets that I own. As a support agent, I can retrieve resolved tickets across the support workspace. Suggestions are read-only and display cosine similarity, not confidence. Open tickets and the current ticket are excluded; unavailable provider returns a recoverable error. Inputs are masked before embedding. A training corpus is capped at 500 authorized rows; index rebuilt per query for correctness, not scale. Target local p95 <1500 ms; measure honestly with the selected provider. Review ten queries manually and record relevance.

## Acceptance criteria (each maps to a test in `fs-api/tests/test_day17.py` or `frontend/tests/day17.spec.ts`)
| # | Criterion | Verified by |
|---|-----------|-------------|
| AC1 | No bearer token → `401`; the endpoint never returns data to anonymous callers. | `test_search_endpoint` |
| AC2 | An employee only ever sees resolved tickets they own; an agent sees resolved tickets of all requesters. Scope is applied in SQL **before** ranking and embedding. | `test_scope_resolved_only`, `test_agent_sees_all_resolved_employee_sees_own_and_missing_record_404` |
| AC3 | Only `status == resolved` rows are candidates; open/closed/in-progress tickets never appear. | same tests as AC2 |
| AC4 | `exclude_ticket_id` removes the current ticket; an id the caller does not own → `403`; an unknown id → `404`. | `test_search_endpoint`, `test_agent_sees_all_…_404` |
| AC5 | Blank or whitespace query → `422`; query length ≤ 2000. | `test_agent_sees_all_…_404` |
| AC6 | At most three items, ordered by descending cosine similarity, each score within [-1, 1] and rounded to 4 decimals. | `test_scores_sorted_descending_and_top_three`, `test_chroma` |
| AC7 | Provider disabled, unapproved or failing → `503` with a recoverable message (`continue manually`); no stack trace or provider detail is returned. | `test_provider_disabled_raises_and_endpoint_503`, `test_search_endpoint` |
| AC8 | Text is masked before leaving the process (`day14.service.mask`); only `EMBEDDING_MODE=openai` **and** `LLM_APPROVED=1` can call a remote provider. `fixture` mode is deterministic lexical hashing for tests, never presented as semantic. | `Embeddings.__call__`, `test_fixture_vectors` |
| AC9 | Document embeddings are reused when the masked text, model and mode are unchanged and recomputed when content changes. | `test_embedding_cache_only_embeds_new_documents` |
| AC10 | UI shows top three titles with `Cosine similarity: x.xxx`, an empty state (`No resolved tickets found.`) and a recoverable error state; the button is re-enabled after an error. | `frontend/tests/day17.spec.ts` |
| AC11 | Ten labelled queries (`docs/evaluation_queries.json`) are evaluated through the real HTTP API; the human reviewer fills `manual_relevant`. Target ≥ 7/10 manually relevant; expected-title hits are reported separately. | `scripts/evaluate.py`, `evidence/retrieval.csv` |
| AC12 | Local p95 < 1500 ms over repeated HTTP requests, with provider, warm/cold state, concurrency and error count recorded. | `scripts/benchmark.py`, `evidence/p95_similar_fixture.txt` |

## Architecture
```
React TicketDetail ──► SimilarTickets ──POST /knowledge/similar {query, exclude_ticket_id}──► day17.routes
   day17.routes: authenticate (Current) → ownership check of exclude id → day17.search.search()
   search(): SQL scope (resolved, owner unless agent, exclude, ≤500) → mask(title+description)
             → DOC_CACHE (mode, model, sha256 of masked text) → Embeddings (fixture | openai, approved only)
             → per-request Chroma EphemeralClient collection (cosine) → top 3 → score = 1 − distance
```
* **RBAC / privacy**: scope before ranking; per-request collection means no cross-user residue; masked text only leaves the process; provider errors collapse to `503`.
* **Performance**: `chromadb` is imported and a throw-away client is created in the API lifespan (`day17.search.warm`) so the first user request is not cold; masked-document embeddings are cached so a request embeds only the query (plus changed/new rows). The cache is a bounded in-process dict – not shared across workers and cleared at 2000 entries.
* **Known limits**: index rebuilt per request (training scale, ≤500 rows); cache is per process; fixture mode ranks by word overlap, so only an `openai` run can say anything about semantic quality.

## Plan and task mapping
| Step | Work | Output / test |
|------|------|---------------|
| 1 | Seed corpus (`scripts/seed_knowledge.py`) and define criteria | ten resolved tickets, AC1–AC12 |
| 2 | Scoped retrieval, Chroma ranking, endpoint (`day17/search.py`, `routes.py`) | AC1–AC8 |
| 3 | Embedding cache + startup warm-up after profiling (`scripts/profile_search.py`) | AC9, AC12 |
| 4 | UI (`SimilarTickets.tsx`) and Playwright | AC10 |
| 5 | Evaluate ten queries, benchmark, record results (`evidence/`) | AC11, AC12 |
| 6 | PR text with reviewer questions (`docs/PR.md`) – opened only with authorization | reviewer feedback is external |
