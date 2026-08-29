# Todo API

A CRUD API for managing a to-do list, built with **FastAPI** (Python) as part of the FlyRank AI Internship — Backend Track.

- **Week 2, Assignment A1**: built the API with tasks stored **in-memory** (data reset on every restart).
- **Week 3, Assignment A2 (this version)**: swapped the storage layer to a real **SQLite** database (`tasks.db`). The endpoints, request/response shapes, and status codes are unchanged — only *where the data lives* changed.

## Why SQLite

- **Single file, zero setup.** No server to install or run — `tasks.db` is just a file created automatically the first time the app starts.
- **Survives restarts.** Data now persists across server restarts and machine reboots, which is the entire point of this assignment (an in-memory list can't do that).
- **Right-sized for this project.** A small task API with one writer doesn't need a client-server database like Postgres. SQLite is the standard choice for local apps, prototypes, and anything that doesn't need concurrent writers across a network — if this app ever needed multiple servers writing at once, that's the point I'd reach for Postgres instead.

## Features

- Full CRUD (Create, Read, Update, Delete) on a list of tasks, backed by SQLite
- All queries use **parameterized placeholders** (`?`) — no user input is ever glued into a SQL string
- Table is created automatically if missing; three example tasks are seeded automatically, but only on the first run (an empty-table check stops them from multiplying on every restart)
- Input validation with proper HTTP status codes, carried over unchanged from A1
- Interactive API documentation via Swagger UI
- Bonus extras: `?search=`, `?done=`, and a `/stats` endpoint computed in SQL (see [Extras](#extras-implemented))

## Requirements

- Python 3.10+
- FastAPI
- Uvicorn
- `sqlite3` — built into Python, nothing extra to install

## Installation & Running

Clone the repo and install dependencies:

```bash
git clone https://github.com/aizaz-ali04/todo-api.git
cd todo-api
pip install -r requirements.txt
```

Run the server:

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`.

**The database is created automatically.** The first time you run the app, it creates `tasks.db` in the project folder, creates the `tasks` table, and seeds three example tasks. `tasks.db` is git-ignored, so every fresh clone starts from a clean, freshly-seeded database — this is intentional (see `.gitignore`).

## Endpoints

| Method | Path                | Description                          | Success Code | Error Codes     |
|--------|---------------------|---------------------------------------|--------------|------------------|
| GET    | `/tasks`            | Get all tasks (supports `?search=` and `?done=`) | 200 | —          |
| GET    | `/tasks/{task_id}`  | Get a single task by ID              | 200          | 404 Not Found    |
| POST   | `/tasks`            | Create a new task                    | 201          | 400 Bad Request  |
| PUT    | `/tasks/{task_id}`  | Update a task's title and/or status  | 200          | 400, 404         |
| DELETE | `/tasks/{task_id}`  | Delete a task                        | 204          | 404 Not Found    |
| GET    | `/stats`            | Task counts (extra)                  | 200          | —                |

### Example task object

```json
{
  "id": 1,
  "title": "Learn FastAPI",
  "done": false
}
```

## Example usage (curl)

**Create a task:**
```bash
curl -i -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d '{"title":"Buy milk"}'
```
```
HTTP/1.1 201 Created
content-type: application/json

{"id":4,"title":"Buy milk","done":false}
```

**Get a task that doesn't exist:**
```bash
curl -i http://localhost:8000/tasks/99
```
```
HTTP/1.1 404 Not Found
content-type: application/json

{"message":"Task not found"}
```

**Prove persistence:** create a task, stop the server (Ctrl+C), start it again, then `GET /tasks` — the task is still there. That's new as of A2; in A1 it would have vanished.

## Automated test

`test_api.sh` runs the same checks (as curl commands) that were used to test the A1 in-memory version, against this SQLite version:

```bash
uvicorn main:app --reload &
./test_api.sh
```

All 8 checks pass unchanged from A1 (`200`/`201`/`204`/`400`/`404` in the right places). **That's the actual proof this assignment asks for: identical tests passing against different storage means the storage really is just an implementation detail — nothing that depends on the API (a client, a test suite, another service) had to change at all.**

## Stage 4 — exploring the database by hand

Opened `tasks.db` directly (via Python's `sqlite3` module, standing in for DB Browser for SQLite — screenshot below is from the actual Swagger docs; see note under Screenshots) and ran the required queries:

```sql
SELECT * FROM tasks;
-- (1, 'Buy milk', 0), (2, 'Walk the dog', 1), (3, 'Learn FastAPI', 0)

SELECT * FROM tasks WHERE done = 1;
-- (2, 'Walk the dog', 1)

SELECT COUNT(*) FROM tasks;
-- 3
```

Then, with the server still running (no restart), I ran `UPDATE tasks SET done = 1;` directly against the file. The very next `GET /tasks` call — through the running API, not restarted — immediately showed all three tasks as `done: true`. There's no syncing step because the API and any database tool are reading the exact same file; whichever one writes last, the other sees it on its next query.

> **Note on the screenshot:** the `![DB Browser screenshot](db-browser-screenshot.png)` in this repo is from A1's Swagger UI (`/docs`), showing the five CRUD routes. Before submitting, open `tasks.db` in the actual [DB Browser for SQLite](https://sqlitebrowser.org/) app, browse to the `tasks` table, and replace this with a real screenshot of the rows — the assignment specifically asks for a DB Browser screenshot, and I don't have a GUI available in this environment to produce one.

## Extras implemented

- **Search**: `GET /tasks?search=milk` → `WHERE title LIKE ?`
- **Filter by status**: `GET /tasks?done=true` → `WHERE done = ?`
- **Real statistics**: `GET /stats` → counts computed with `SELECT COUNT(*)` in SQL, not in Python
- **Index**: added `CREATE INDEX IF NOT EXISTS idx_tasks_title ON tasks(title)` on the column the search extra filters on. An index lets SQLite look up matching rows directly (closer to a lookup table) instead of scanning every row in the table — it matters once `tasks` has thousands of rows instead of three.
- **Transaction**: the Stage 0 seed (inserting all three example tasks) is wrapped in an explicit `BEGIN` / `commit()` / `rollback()` so it's all-or-nothing — if the second or third insert somehow failed, the first wouldn't get committed either. Without that, a crash mid-seed could leave the table with one or two tasks permanently, and the "only seed when count == 0" check would never fire again to fix it.

Not implemented: `created_at`/`updated_at` timestamps (see the AI's version below for what that would have looked like, and why I didn't add it).

## AI vs me (Stage 6 — the AI rematch)

### My prompt

> Rewrite this FastAPI in-memory task API to use SQLite instead of a Python list, in the same file structure. Requirements:
> - Use Python's built-in `sqlite3` module, not an ORM.
> - Store tasks in a database file called `tasks.db`, created automatically if it doesn't exist.
> - Create a `tasks` table if it doesn't exist, with columns: `id` (integer, primary key, auto-increment), `title` (text), `done` (boolean).
> - Seed three example tasks (`"Buy milk"`, `"Walk the dog"` done, `"Learn FastAPI"`), but only if the table is currently empty — don't duplicate them on every restart.
> - Keep these five endpoints with identical behavior to the version I'm giving you: `GET /tasks`, `GET /tasks/{task_id}`, `POST /tasks`, `PUT /tasks/{task_id}`, `DELETE /tasks/{task_id}`.
> - Keep the same status codes: 200/201/204 on success, 400 for a missing/empty title, 404 for an unknown id.
> - Use parameterized queries (`?` placeholders) everywhere — never format user input directly into a SQL string.
>
> Here's the current in-memory version: [pasted `main.py` from A1]

The AI's output is in `ai-version/main.py`, generated from that prompt and left untouched. My real submission is `main.py` in the repo root.

### What it did better

- It used `with get_db() as conn:` context managers around every query instead of manually calling `conn.close()` on every code path. That's a real advantage — my version has several `conn.close()` calls scattered through early-return branches, and it's easy to forget one. The context manager guarantees the connection closes (and the transaction commits) even if an exception happens partway through, which is a pattern I understood but didn't bother applying consistently.

### What it got wrong or quietly ignored

- **It changed the response shape.** My A1 code returns `{"message": "Task not found"}` for a missing `GET`, but `{"error": "..."}` for the 400/404s on the other endpoints — an inconsistency I actually inherited from my own A1 code. The AI "fixed" this by routing every error through FastAPI's `HTTPException`, which always returns `{"detail": "..."}`. That's arguably *better* API design, but it's not what I asked for ("identical behavior") and it would silently break any client or test written against the A1 shapes. This is exactly the kind of change the assignment warns about — the AI decided my endpoints should behave differently and didn't flag it.
- **String-glued risk avoided, but at the cost of double-checking.** It did use parameterized queries correctly everywhere I checked — no injection risk. But I only know that because I read the whole file line by line; nothing in its output called out that it had done this correctly, so a less careful review could easily have missed a single unparameterized query if one had slipped in.

### What my prompt forgot to specify — and what the AI silently decided

- I never said anything about a `created_at` column, but the AI added one anyway (`created_at TEXT DEFAULT CURRENT_TIMESTAMP`) and didn't mention it wasn't part of my spec. It's a reasonable default for "a database version of this app," but it's a schema decision I didn't ask for and would have missed if I hadn't diffed the files.
- I didn't specify whether `done` should be validated/coerced when a `PUT` sends something other than a real boolean. The AI's version does `int(done)`, which happily turns any truthy value into `1` without complaint; mine does `bool(done)` in the same spot, which is slightly different behavior for edge cases like `done: "false"` (a non-empty string, which Python treats as truthy). Neither of us actually specified — or tested — what should happen there, which is a gap in both versions, not just the AI's.

### One-sentence rematch note

Re-running with a tighter prompt — "match these exact response bodies: `{"message": "Task not found"}` for GET 404, `{"error": "..."}` everywhere else, and don't add any columns beyond `id`, `title`, `done`" — is the fix; I didn't need to actually regenerate to know that specifying the response shape and schema explicitly, instead of trusting "identical behavior" to cover it, is what closes both gaps found above.

## Swagger UI

Interactive API docs are available at `http://localhost:8000/docs` once the server is running. Every endpoint can be tested directly from the browser using the "Try it out" button.

![Swagger UI screenshot](swagger-screenshot.png)

## Notes

- Data is stored in `tasks.db` using SQLite — it survives restarts, unlike the A1 in-memory version.
- `tasks.db` is git-ignored on purpose so a fresh clone always starts from a clean, auto-seeded database.

## Author

Aizaz Ali — FlyRank AI Internship, Backend Track
