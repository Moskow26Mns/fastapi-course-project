from fastapi import FastAPI, HTTPException, status
from app.schemas import Task, TaskCreate, TaskUpdate

app = FastAPI(title="Task Manager API", version="0.1.0")

tasks: dict[int, Task] = {}
next_id = 1


@app.get("/api/v1/health")
def health_check():
    return {"status": "ok"}


@app.get("/api/v1/tasks", response_model=list[Task])
def get_tasks():
    return list(tasks.values())


@app.get("/api/v1/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    task = tasks.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.post("/api/v1/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(data: TaskCreate):
    global next_id
    task = Task(id=next_id, **data.model_dump())
    tasks[next_id] = task
    next_id += 1
    return task


@app.patch("/api/v1/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, data: TaskUpdate):
    task = tasks.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    updates = data.model_dump(exclude_unset=True)
    updated = task.model_copy(update=updates)
    tasks[task_id] = updated
    return updated


@app.delete("/api/v1/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    del tasks[task_id]
