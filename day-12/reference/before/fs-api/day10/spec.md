# API contract (before implementation)
All requests and responses are JSON except 204. Error responses use application/problem+json: type, title, status, detail.
- GET /tasks: list; GET /tasks/{id}: read; POST /tasks: create (201); PUT /tasks/{id}: replace; PATCH /tasks/{id}: partial update; DELETE /tasks/{id}: 204.
- Task: id, title (1–120), completed (boolean), due_date (optional ISO date).
- POST /users: create user (201); GET /users: list.
- POST /tickets: title, description, priority (low/medium/high), user_id; returns 201, default open.
- GET /tickets: status/priority filters, offset >=0, limit 1–100, returns items/total/offset/limit. Stable ID order.
- GET /tickets/{id}: retrieve; PATCH /tickets/{id}: update status/priority/title/description; DELETE /tickets/{id}: 204.
- POST /tickets/{id}/comments: user_id, body (201); GET /tickets/{id}/comments: list.
- Missing resources 404; invalid payload/query 422; duplicate user email 409.
- Foreign keys enforce ownership references. ORM parameter binding. SQLite, migrations, isolated integration tests.
