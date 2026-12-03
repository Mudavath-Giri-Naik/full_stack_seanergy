# Cursor project rules review (Day 13)

I did this exercise with Claude Code only. The Cursor IDE is installed, but the Cursor agent CLI is not, and I did not
run a Cursor chat session. So this file records the rule review and the exact prompts to use in Cursor. It contains
no Cursor responses.

## Rules in this repository
| File | Type | Trigger | Content summary |
|---|---|---|---|
| `.cursor/rules/project.mdc` | **Always** | `alwaysApply: true` | Read AGENTS.md and specs/001-sla first; keep secrets out of evidence/Git; trace changes to FRs and test them. |
| `.cursor/rules/backend.mdc` | **Auto Attached** | `globs: "fs-api/**/*.py,backend/**/*.py"` | Typed response models, `Current` dependency, owner checks, bound SQLAlchemy expressions, UTC SLA functions; test authz and migrations. |
| `.cursor/rules/frontend.mdc` | **Auto Attached** | `globs: "frontend/**/*.tsx"` | Typed props, shared API client and hooks; labels, focus, text SLA states; never compute deadlines in the browser. |
| `frontend/.cursor/rules/components.mdc` | Always (nested) | `alwaysApply: true`, applies inside `frontend/` | Component, hook and lib layout; accessibility; base URL from `VITE_API_BASE_URL`. |

The backend glob covers the real backend directory, `fs-api/`, and also keeps the `backend/**/*.py` glob that the
exercise asks for. `backend/` doesn't exist in this repo, so that part of the glob currently matches nothing.

## The four rule types
- **Always** (`alwaysApply: true`): added to every agent request in the project.
- **Auto Attached** (`globs` set, `alwaysApply: false`): added when a file matching the glob is in context. For example,
  opening `fs-api/day13/sla.py` attaches backend.mdc, and opening `frontend/src/components/Sla.tsx` attaches frontend.mdc.
- **Agent Requested** (`description` set, no `globs`, `alwaysApply: false`): the agent sees only the description and
  decides whether to load the rule. Use it for guidance that is only sometimes relevant, such as "Alembic migration
  conventions".
- **Manual** (no `globs`, no `alwaysApply`; description optional): used only when someone mentions it explicitly in
  chat with `@rule-name`. Use it for rarely needed playbooks, such as "release checklist".

## Exact manual Cursor prompts (still to be run in Cursor; not done)
1. Open `fs-api/day13/sla.py` in Cursor, start a new Agent chat (Ctrl+L) with the file attached, and ask:
   `Inspect this Python file for SLA correctness. Before answering, list every project rule (.cursor/rules) you applied to this request, with its file name and why it was attached (Always, Auto Attached, Agent Requested or Manual).`
2. Start a new chat, attach `frontend/src/components/Sla.tsx`, and ask the same question, replacing "Python" with "TSX".
3. Expected: project.mdc (Always) both times; backend.mdc only for the .py file; frontend.mdc plus the nested
   components.mdc only for the .tsx file. Screenshot the chat answers and the rule list under Settings → Rules.
