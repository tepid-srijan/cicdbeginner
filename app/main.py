"""A tiny to-do API used to practise CI/CD.

The app itself is deliberately simple: the point of this repo is the
pipeline around it (tests, linting, Docker, automated deploys).
"""

import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# APP_VERSION is injected at build time by the Docker workflow (the git SHA),
# so /health tells you exactly which commit is running.
APP_VERSION = os.getenv("APP_VERSION", "dev")

app = FastAPI(title="CI/CD Starter", version=APP_VERSION)


class TodoIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    done: bool = False


class Todo(TodoIn):
    id: int


# In-memory "database". Fine for learning; it resets on every restart.
_todos: dict[int, Todo] = {}
_next_id = 1


def reset_db() -> None:
    """Clear all data (used by the tests)."""
    global _next_id
    _todos.clear()
    _next_id = 1


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": APP_VERSION}


@app.get("/todos")
def list_todos() -> list[Todo]:
    return list(_todos.values())


@app.post("/todos", status_code=201)
def create_todo(todo: TodoIn) -> Todo:
    global _next_id
    item = Todo(id=_next_id, **todo.model_dump())
    _todos[item.id] = item
    _next_id += 1
    return item


@app.get("/todos/{todo_id}")
def get_todo(todo_id: int) -> Todo:
    if todo_id not in _todos:
        raise HTTPException(status_code=404, detail="Todo not found")
    return _todos[todo_id]


@app.patch("/todos/{todo_id}/done")
def mark_done(todo_id: int) -> Todo:
    item = get_todo(todo_id)
    item.done = True
    return item


@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int) -> None:
    if _todos.pop(todo_id, None) is None:
        raise HTTPException(status_code=404, detail="Todo not found")
