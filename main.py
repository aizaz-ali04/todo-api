from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi import Body

app = FastAPI()

tasks = [
    {"id": 1, "title": "Buy milk", "done": False},
    {"id": 2, "title": "Walk the dog", "done": True},
    {"id": 3, "title": "Learn FastAPI", "done": False},
]

# Endpoint 1: Get all tasks
@app.get("/tasks", summary="Get all tasks")
def get_tasks():
    return tasks

# Endpoint 2: Get a single task by ID
@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task

    return JSONResponse(
        status_code=404,
        content={"message": "Task not found"}
    )



# Endpoint 3: Create a new task
@app.post("/tasks", status_code=201)
def create_task(payload: dict = Body(...)):
    title = payload.get("title")
    if not title or not title.strip():
        return JSONResponse(
            status_code=400,
            content={"error": "Title is required and cannot be empty"}
        )

    new_id = max((task["id"] for task in tasks), default=0) + 1
    new_task = {"id": new_id, "title": title, "done": False}
    tasks.append(new_task)
    return new_task

# Endpoint 4: Update a task
@app.put("/tasks/{task_id}")
def update_task(task_id: int, payload: dict = Body(...)):
    for task in tasks:
        if task["id"] == task_id:
            title = payload.get("title", task["title"])
            done = payload.get("done", task["done"])

            if not title or not str(title).strip():
                return JSONResponse(
                    status_code=400,
                    content={"error": "Title is required and cannot be empty"}
                )

            task["title"] = title
            task["done"] = done
            return task

    return JSONResponse(
        status_code=404,
        content={"error": f"Task {task_id} not found"}
    )

# Endpoint 5: Delete a task
@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            return

    return JSONResponse(
        status_code=404,
        content={"error": f"Task {task_id} not found"}
    )