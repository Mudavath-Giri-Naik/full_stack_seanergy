# Day 17 knowledge search

**Status: draft text only. No PR has been opened and nothing has been pushed.**

## Changes
- `fs-api/day17/search.py`: masked-document embedding cache (key: mode, model, sha256 of masked text) so a request embeds only the query plus new/changed rows; `warm()` helper; one shared in-memory Chroma client per process (creating a client cost ~20 ms of ~48 ms per rank) while every request still uses its own uniquely named, deleted-after collection.
- `fs-api/day10/api.py`: lifespan hook that calls `warm()` when `EMBEDDING_MODE` is `fixture` or `openai`, removing the cold first request (~3.6 s from the lazy `chromadb` import in the profiled run).
- `fs-api/tests/test_day17.py`: new tests for cache reuse/invalidation, score ordering/top three, disabled/unapproved provider, agent vs employee scope, resolved-only, missing record `404`, blank query `422`.
- `frontend/tests/day17.spec.ts`: employee flow, empty state, recoverable error state (mocked API responses for the last two).
- `docs/SPEC.md`: numbered acceptance criteria, architecture, task mapping.
- `scripts/`: `async_walkthrough.py`, `profile_search.py`, `capture_terminal.ps1`, `shots/*.ps1`, `frontend/capture_browser.mjs`; `scripts/benchmark.py` gained optional `BENCH_N` / `BENCH_CONCURRENCY` env vars (defaults unchanged: 60 / 10).

## Test results
See `evidence/pytest_final.txt`, `evidence/playwright_day17.txt`, `evidence/frontend_build.txt`.

## Evaluation
`evidence/retrieval.csv` – ten queries through the HTTP API with `EMBEDDING_MODE=fixture` (lexical, not semantic). `manual_relevant` / `review_notes` are for the human reviewer. A semantic (`openai`) run has **not** been performed (no approved key available).

## Known limits
Index rebuilt per request; cache is per process; fixture mode is not a semantic result; p95 measured only for the fixture provider on a local machine.

## Questions for reviewers
1. **Embedding scope:** The cache key uses masked text, mode and model, and scoping happens in SQL before ranking. Is that sufficient to guarantee one employee's ticket text can never be embedded, cached or ranked for another employee, or should the cache be partitioned by user/role as well?
2. **Performance:** For the OpenAI path each request still sends the query (and any uncached rows) over the network with a 10 s timeout and no retries. Would you keep a per-request Chroma collection at ~500 rows, or move to a persistent per-scope index with explicit invalidation when a ticket is edited or resolved?

## Reviewer feedback
_None yet — reviewer feedback is external and is not generated here._
