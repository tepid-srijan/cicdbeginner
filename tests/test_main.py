import pytest
from fastapi.testclient import TestClient

from app.main import app, reset_db

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_db():
    reset_db()
    yield


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_create_and_list():
    r = client.post("/todos", json={"title": "Learn GitHub Actions"})
    assert r.status_code == 201
    assert r.json() == {"id": 1, "title": "Learn GitHub Actions", "done": False}

    r = client.get("/todos")
    assert len(r.json()) == 1


def test_get_missing_returns_404():
    assert client.get("/todos/999").status_code == 404


def test_mark_done():
    client.post("/todos", json={"title": "Write a Dockerfile"})
    r = client.patch("/todos/1/done")
    assert r.json()["done"] is True


def test_delete():
    client.post("/todos", json={"title": "Temp"})
    assert client.delete("/todos/1").status_code == 204
    assert client.delete("/todos/1").status_code == 404


def test_empty_title_rejected():
    assert client.post("/todos", json={"title": ""}).status_code == 422
