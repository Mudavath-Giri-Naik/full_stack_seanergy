# Day 12 repository rules
- Use only local training accounts and the isolated day12_local.db database. Never touch existing Day 10/11 databases.
- Do not commit credentials, JWTs, databases or .env files; never screenshot secrets.
- Authenticate all protected routes and enforce ownership/roles on the server; role changes must never be accepted from public registration.
- Preserve existing task/ticket API contract where compatible with authorization. Add tests before changing permissions.
- Use Argon2id, environment-managed JWT signing key, explicit token expiry/issuer/audience and strict algorithm verification.
- Review AI code diffs; keep scan logs and record observed failures and fixes. Do not fabricate tool evidence.
