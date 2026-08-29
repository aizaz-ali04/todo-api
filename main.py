import sqlite3
from pathlib import Path

from fastapi import FastAPI, Body
from fastapi.responses import JSONResponse

app = FastAPI()

DB_PATH = Path(__file__).parent / "tasks.db"


# ---------------------------------------------------------------------------
# Stage 0: create the database, the table, and seed it (only once)
# ---------------------------------------------------------------------------
def get_connection():
    """One connection per call, row access by column name."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Create the table if it doesn't already exist.
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done  BOOLEAN NOT NULL DEFAULT 0
        )
        """
    )

    # Seed three example tasks, but only if the table is currently empty.
    # Wrapped in a transaction so the seed is all-or-nothing: if the insert
    # of task 2 or 3 ever failed partway through, we don't want a half-seeded
    # table sitting there permanently (SQLite auto-commits per statement by
    # default, so an explicit BEGIN/COMMIT is what makes this one atomic unit).
    cur.execute("SELECT COUNT(*) FROM tasks")
    count = cur.fetchone()[0]
    if count == 0:
        conn.execute("BEGIN")
        try:
            cur.executemany(
                "INSERT INTO tasks (title, done) VALUES (?, ?)",
                [
                    ("Buy milk", False),
                    ("Walk the dog", True),
                    ("Learn FastAPI", False),
                ],
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise

    conn.close()


# Stretch: index the column the search extra filters on.
# An index lets SQLite look title values up directly instead of scanning
# every row, which matters once the table has thousands of tasks.
def create_indexes():
    conn = get_connection()
    conn.execute("CREATE INDEX IF NOT EXISTS idx_tasks_title ON tasks(title)")
    conn.commit()
    conn.close()


init_db()
create_indexes()


def row_to_task(row: sqlite3.Row) -> dict:
    return {"id": row["id"], "title": row["title"], "done": bool(row["done"])}


# ---------------------------------------------------------------------------
# Stage 1: read endpoints
# ---------------------------------------------------------------------------
@app.get("/tasks", summary="Get all tasks")
def get_tasks(search: str | None = None, done: bool | None = None):
    conn = get_connection()
    cur = conn.cursor()

    # Bonus extras: ?search= uses LIKE, ?done= filters by status.
    # Both still use parameterized placeholders.
    query = "SELECT * FROM tasks WHERE 1=1"
    params: list = []
    if search is not None:
        query += " AND title LIKE ?"
        params.append(f"%{search}%")
    if done is not None:
        query += " AND done = ?"
        params.append(1 if done else 0)
    query += " ORDER BY id"

    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return [row_to_task(r) for r in rows]


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    row = cur.fetchone()
    conn.close()

    if row is None:
        return JSONResponse(status_code=404, content={"message": "Task not found"})
    return row_to_task(row)


# ---------------------------------------------------------------------------
# Stage 2: create
# ---------------------------------------------------------------------------
@app.post("/tasks", status_code=201)
def create_task(payload: dict = Body(...)):
    title = payload.get("title")
    if not title or not str(title).strip():
        return JSONResponse(
            status_code=400,
            content={"error": "Title is required and cannot be empty"},
        )

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO tasks (title, done) VALUES (?, ?)",
        (title, False),
    )
    conn.commit()
    new_id = cur.lastrowid

    cur.execute("SELECT * FROM tasks WHERE id = ?", (new_id,))
    row = cur.fetchone()
    conn.close()
    return row_to_task(row)


# ---------------------------------------------------------------------------
# Stage 3: update and delete
# ---------------------------------------------------------------------------
@app.put("/tasks/{task_id}")
def update_task(task_id: int, payload: dict = Body(...)):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    existing = cur.fetchone()

    if existing is None:
        conn.close()
        return JSONResponse(
            status_code=404, content={"error": f"Task {task_id} not found"}
        )

    title = payload.get("title", existing["title"])
    done = payload.get("done", bool(existing["done"]))

    if not title or not str(title).strip():
        conn.close()
        return JSONResponse(
            status_code=400,
            content={"error": "Title is required and cannot be empty"},
        )

    cur.execute(
        "UPDATE tasks SET title = ?, done = ? WHERE id = ?",
        (title, bool(done), task_id),
    )
    conn.commit()

    cur.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
    row = cur.fetchone()
    conn.close()
    return row_to_task(row)


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM tasks WHERE id = ?", (task_id,))
    existing = cur.fetchone()

    if existing is None:
        conn.close()
        return JSONResponse(
            status_code=404, content={"error": f"Task {task_id} not found"}
        )

    cur.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    return


# ---------------------------------------------------------------------------
# Stretch extra: /stats computed with SQL instead of counting in Python
# ---------------------------------------------------------------------------
@app.get("/stats")
def get_stats():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM tasks")
    total = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM tasks WHERE done = 1")
    done_count = cur.fetchone()[0]
    conn.close()
    return {"total": total, "done": done_count, "remaining": total - done_count}
