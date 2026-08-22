# Todo API

A small CRUD API for managing a to-do list, built with **FastAPI** (Python) as part of the FlyRank AI Internship — Backend Track, Week 2, Assignment A1.

Tasks are stored **in-memory** (no database yet) — data resets every time the server restarts. This is intentional for this stage of the assignment.

## Features

- Full CRUD (Create, Read, Update, Delete) on a list of tasks
- Input validation with proper HTTP status codes
- Interactive API documentation via Swagger UI

## Requirements

- Python 3.10+
- FastAPI
- Uvicorn

## Installation & Running

Clone the repo and install dependencies:

```bash
git clone https://github.com/aizaz-ali04/todo-api.git
cd todo-api
pip install fastapi uvicorn
```

Run the server:

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`.

## Endpoints

| Method | Path              | Description                          | Success Code | Error Codes         |
|--------|-------------------|---------------------------------------|--------------|----------------------|
| GET    | `/tasks`          | Get all tasks                        | 200          | —                    |
| GET    | `/tasks/{task_id}`| Get a single task by ID              | 200          | 404 Not Found        |
| POST   | `/tasks`          | Create a new task                    | 201          | 400 Bad Request      |
| PUT    | `/tasks/{task_id}`| Update a task's title and/or status  | 200          | 400, 404             |
| DELETE | `/tasks/{task_id}`| Delete a task                        | 204          | 404 Not Found        |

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

**Response:**
```
HTTP/1.1 201 Created
content-type: application/json

{"id":4,"title":"Buy milk","done":false}
```

**Get a task that doesn't exist:**
```bash
curl -i http://localhost:8000/tasks/99
```

**Response:**
```
HTTP/1.1 404 Not Found
content-type: application/json

{"error":"Task 99 not found"}
```

## Swagger UI

Interactive API docs are available at `http://localhost:8000/docs` once the server is running. Every endpoint can be tested directly from the browser using the "Try it out" button.

![Swagger UI screenshot](swagger-screenshot.png)

## Notes

- Data is stored in memory only — restarting the server resets the task list back to the default seed tasks.
- No database is used at this stage (planned for a future assignment).

## Author

Aizaz Ali — FlyRank AI Internship, Backend Track