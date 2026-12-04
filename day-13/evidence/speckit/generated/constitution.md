<!--
Sync Impact Report
- Version change: unversioned draft (5-item list) → 1.0.0 (first ratified version)
- Modified principles (reformatted into Spec Kit structure; meaning unchanged):
  - 1. "Specification and acceptance criteria precede feature changes"
    → I. Specification First
  - 2. "Preserve FastAPI, React, SQLite migrations and Day 12 authorization"
    → II. Preserve the Established Stack and Authorization
  - 3. "UTC timestamps; deterministic clock inputs in tests; server owns SLA calculation"
    → III. UTC Time, Deterministic Clocks, Server-Owned SLA
  - 4. "No secrets in Git or evidence. Validate input; maintain role isolation."
    → IV. No Secrets, Validated Input, Role Isolation
  - 5. "Unit, API and browser tests must pass before review; keep diffs focused."
    → V. Tests Pass Before Review, Focused Diffs
- Added sections: Technology & Security Constraints, Development Workflow & Quality Gates,
  Governance (these gather the five principles' existing rules; they add no new principles)
- Removed sections: none
- Deferred TODOs: none
-->

# Employee Support App Constitution

## Core Principles

### I. Specification First

- Every feature change MUST start from a written specification with testable acceptance
  criteria before any implementation begins.
- Implementation work MUST trace back to an approved spec. Unspecified behavior MUST NOT be added.

**Rationale**: Acceptance criteria written in advance define "done" and stop scope from drifting.

### II. Preserve the Established Stack and Authorization

- The FastAPI backend, React frontend and SQLite database MUST be kept. Features MUST NOT swap
  out or bypass them.
- Schema changes MUST be delivered as migrations. Existing migrations MUST NOT be edited or
  bypassed.
- The Day 12 authentication and authorization model MUST be preserved. New endpoints and UI MUST
  enforce it, and changes MUST NOT weaken it.

**Rationale**: The Day 12 baseline is a working, security-reviewed system. New work builds on it
and does not reopen it.

### III. UTC Time, Deterministic Clocks, Server-Owned SLA

- Timestamps MUST be stored and exchanged in UTC.
- Tests involving time MUST use deterministic clock inputs (injected or fixed clocks) and MUST
  NOT depend on the real wall clock.
- SLA calculations (deadlines, breach status) MUST be computed on the server. The client MUST
  only display server-provided SLA values and MUST NOT be the source of truth for them.

**Rationale**: Mixed time zones and wall-clock tests make results flaky. If clients compute SLA
values, those values can be tampered with or drift between clients.

### IV. No Secrets, Validated Input, Role Isolation

- Secrets (passwords, tokens, keys, private local config) MUST NOT be committed to Git or shown in
  evidence (screenshots, logs, reports).
- All external input MUST be validated on the server.
- Role isolation MUST be maintained: each role MUST see and act on only the data and operations
  it is authorized for. Cross-role access MUST be rejected by the server.

**Rationale**: Leaked secrets and broken role boundaries are the highest-impact failures in an
employee-support system.

### V. Tests Pass Before Review, Focused Diffs

- Unit, API and browser tests MUST all pass before a change is submitted for review.
- Diffs MUST stay focused on the feature or fix being delivered. Unrelated changes MUST be split
  out.

**Rationale**: A green suite across all three layers is the minimum proof that a change works.
Focused diffs keep reviews accurate.

## Technology & Security Constraints

- Stack: FastAPI (backend), React (frontend), SQLite with migrations (persistence), as required by
  Principle II.
- Time: UTC everywhere, and SLA logic only on the server, as required by Principle III.
- Security: Day 12 authorization, server-side input validation, role isolation, and no secrets in
  Git or evidence, as required by Principles II and IV.

## Development Workflow & Quality Gates

1. **Specify**: Write the spec and acceptance criteria (Principle I).
2. **Implement**: Work within the preserved stack and authorization model (Principle II), using
   UTC and deterministic clocks (Principle III), with no secrets and with role checks enforced
   (Principle IV).
3. **Verify**: Run the unit, API and browser tests. All MUST pass (Principle V).
4. **Review**: Submit a focused diff. Reviewers MUST check compliance with all five principles.

## Governance

- This constitution overrides conflicting practices, plans and templates. Spec, plan and task
  artifacts MUST pass a constitution check against these principles.
- **Amendments**: Proposed changes MUST be documented with their rationale and recorded with a
  Sync Impact Report, and the version MUST be updated before they take effect.
- **Versioning**: Semantic versioning applies. MAJOR for removing or redefining a principle in a
  backward-incompatible way. MINOR for adding a principle or section, or materially expanding
  guidance. PATCH for clarifications and wording fixes.
- **Compliance**: Every review MUST verify compliance with all five principles. Any deviation
  MUST be justified in writing in the feature's plan.

**Version**: 1.0.0 | **Ratified**: 2026-12-03 | **Last Amended**: 2026-12-03
