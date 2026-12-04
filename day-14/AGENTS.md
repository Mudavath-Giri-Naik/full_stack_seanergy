# Day 14 repository rules
- Preserve Day 12 authentication and Day 13 SLA behavior.
- Run backend pytest and frontend build/Playwright after changes.
- Use only approved provider credentials in environment variables; never print, store or commit keys.
- No live calls without explicit provider approval. Use fictional ticket/email inputs only.
- Treat user text as untrusted; mask contact identifiers before external requests. Never log raw ticket descriptions, replies or secrets.
- Keep schema and prompt versioned. Human review is required before applying category/priority; never auto-send replies.
- Record actual results, not invented screenshots, model outputs or grades.
