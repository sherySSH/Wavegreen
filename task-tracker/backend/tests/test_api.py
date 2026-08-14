import uuid

from fastapi.testclient import TestClient

from app.db import models
from app.db.session import SessionLocal
from app.main import app


client = TestClient(app)


def test_complete_task_workflow():
    username = f"engineer-{uuid.uuid4().hex[:10]}"
    password = "test-password"

    try:
        assert client.get("/api/v1/health").json() == {"status": "ok"}

        register = client.post(
            "/api/v1/auth/register",
            json={"username": username, "password": password},
        )
        assert register.status_code == 200
        token = register.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        login = client.post(
            "/api/v1/auth/login",
            json={"username": username, "password": password},
        )
        assert login.status_code == 200
        assert client.get("/api/v1/auth/me", headers=headers).json()["username"] == username

        buckets = client.get("/api/v1/buckets", headers=headers)
        assert buckets.status_code == 200
        assert [bucket["name"] for bucket in buckets.json()] == [
            "Root Cause Analysis",
            "Investigations",
            "Feature Development",
            "Customer Ops",
        ]

        create = client.post(
            "/api/v1/tasks",
            headers=headers,
            json={
                "bucket_id": buckets.json()[0]["id"],
                "title": "Investigate elevated API latency",
                "description": "Review traces and database query timings.",
                "status": "backlog",
                "hours_spent": 1,
            },
        )
        assert create.status_code == 201
        task = create.json()
        assert task["hours_spent"] == 1

        update = client.patch(
            f"/api/v1/tasks/{task['id']}",
            headers=headers,
            json={
                "status": "in_progress",
                "bucket_id": buckets.json()[1]["id"],
            },
        )
        assert update.status_code == 200
        assert update.json()["status"] == "in_progress"

        add_time = client.post(
            f"/api/v1/tasks/{task['id']}/time-logs",
            headers=headers,
            json={"hours": 2},
        )
        assert add_time.status_code == 200
        assert add_time.json()["hours_spent"] == 3

        subtract_time = client.post(
            f"/api/v1/tasks/{task['id']}/time-logs",
            headers=headers,
            json={"hours": -1},
        )
        assert subtract_time.status_code == 200
        assert subtract_time.json()["hours_spent"] == 2

        invalid_time = client.post(
            f"/api/v1/tasks/{task['id']}/time-logs",
            headers=headers,
            json={"hours": -3},
        )
        assert invalid_time.status_code == 400

        logs = client.get(
            f"/api/v1/tasks/{task['id']}/time-logs", headers=headers
        )
        assert logs.status_code == 200
        assert sorted(log["hours"] for log in logs.json()) == [-1, 1, 2]

        task_list = client.get("/api/v1/tasks", headers=headers)
        assert task_list.status_code == 200
        assert [item["id"] for item in task_list.json()] == [task["id"]]

        assert (
            client.delete(f"/api/v1/tasks/{task['id']}", headers=headers).status_code
            == 204
        )
    finally:
        with SessionLocal() as db:
            user = db.query(models.User).filter(models.User.username == username).first()
            if user is not None:
                db.delete(user)
                db.commit()
