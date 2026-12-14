"""
04 - FastAPI + Pydantic + Enum: End-to-End API Example
======================================================
Run self-tests directly:
    uv run python pydantic_enum_guide/04_fastapi_pydantic_enum.py

Or start the interactive API server (Swagger UI at http://127.0.0.1:8000/docs):
    uv run fastapi dev pydantic_enum_guide/04_fastapi_pydantic_enum.py

Topics covered:
1. StrEnum in FastAPI path parameters & query parameters (auto-validated + OpenAPI dropdowns)
2. Discriminated union request body in a POST endpoint
3. Typed response_model with Enum fields
4. Built-in TestClient verification
"""

from enum import StrEnum
from typing import Annotated, Literal
from fastapi import FastAPI, Query
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

app = FastAPI(title="Pydantic + Enum Learning API", version="1.0.0")


class TaskStatus(StrEnum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class TaskPriority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class BugReport(BaseModel):
    kind: Literal["bug"] = "bug"
    title: str = Field(min_length=3)
    severity: TaskPriority = TaskPriority.HIGH


class FeatureRequest(BaseModel):
    kind: Literal["feature"] = "feature"
    title: str = Field(min_length=3)
    requested_by: str


TaskPayload = Annotated[BugReport | FeatureRequest, Field(discriminator="kind")]


class TaskOut(BaseModel):
    id: int
    status: TaskStatus
    payload: TaskPayload


FAKE_DB: list[TaskOut] = [
    TaskOut(id=1, status=TaskStatus.TODO, payload=BugReport(title="Fix login redirect")),
    TaskOut(
        id=2,
        status=TaskStatus.DONE,
        payload=FeatureRequest(title="Dark mode", requested_by="tanish"),
    ),
]


@app.get("/tasks/by-status/{status}", response_model=list[TaskOut])
async def get_tasks_by_status(
    status: TaskStatus,
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
) -> list[TaskOut]:
    return [t for t in FAKE_DB if t.status == status][:limit]


@app.post("/tasks", response_model=TaskOut, status_code=201)
async def create_task(payload: TaskPayload) -> TaskOut:
    new_task = TaskOut(id=len(FAKE_DB) + 1, status=TaskStatus.TODO, payload=payload)
    FAKE_DB.append(new_task)
    return new_task


def run_self_tests() -> None:
    client = TestClient(app)

    print("=== 1. GET /tasks/by-status/todo ===")
    r1 = client.get("/tasks/by-status/todo")
    print(r1.status_code, r1.json())
    assert r1.status_code == 200

    print("\n=== 2. GET /tasks/by-status/invalid (422 from Enum validation) ===")
    r2 = client.get("/tasks/by-status/archived")
    print(r2.status_code, r2.json()["detail"][0]["msg"])
    assert r2.status_code == 422

    print("\n=== 3. POST /tasks with discriminated union (bug) ===")
    r3 = client.post("/tasks", json={"kind": "bug", "title": "Null pointer on save"})
    print(r3.status_code, r3.json())
    assert r3.status_code == 201


if __name__ == "__main__":
    run_self_tests()
