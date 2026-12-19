import os

from app.db import models
from app.db.session import SessionLocal
from app.services.auth import get_password_hash


DEMO_USERNAME = os.getenv("DEMO_USERNAME", "testuser")
DEMO_PASSWORD = os.getenv("DEMO_PASSWORD", "Testuser123!")


def seed_demo() -> None:
    with SessionLocal() as db:
        user = (
            db.query(models.User)
            .filter(models.User.username == DEMO_USERNAME)
            .first()
        )
        if user is None:
            user = models.User(
                username=DEMO_USERNAME,
                hashed_password=get_password_hash(DEMO_PASSWORD),
            )
            db.add(user)
            db.flush()
        else:
            user.hashed_password = get_password_hash(DEMO_PASSWORD)

        if not user.tasks:
            buckets = {
                bucket.name: bucket
                for bucket in db.query(models.Bucket)
                .order_by(models.Bucket.display_order)
                .all()
            }
            examples = [
                (
                    "Product Support",
                    "Trace intermittent checkout timeouts",
                    "Compare gateway traces with database connection-pool saturation.",
                    models.TaskStatus.IN_PROGRESS,
                    3,
                ),
                (
                    "Product Support",
                    "Document retry storm findings",
                    "Turn the incident timeline into concrete prevention actions.",
                    models.TaskStatus.BACKLOG,
                    0,
                ),
                (
                    "Design & Analysis",
                    "Validate memory regression in worker service",
                    "Reproduce against the last two release tags and capture heap profiles.",
                    models.TaskStatus.BLOCKED,
                    2,
                ),
                (
                    "Feature Development",
                    "Add bulk assignment to the admin console",
                    "Implement the API contract and the selection-state interaction.",
                    models.TaskStatus.IN_PROGRESS,
                    5,
                ),
                (
                    "Feature Development",
                    "Release configurable retention policies",
                    "Deployment and release notes are complete.",
                    models.TaskStatus.DONE,
                    8,
                ),
                (
                    "Customer Ops",
                    "Review Acme export discrepancy",
                    "Confirm timezone handling before responding to the customer.",
                    models.TaskStatus.BACKLOG,
                    1,
                ),
                (
                    "Customer Ops",
                    "Resolve duplicate webhook delivery ticket",
                    "Shared the deduplication guidance and verified the customer integration.",
                    models.TaskStatus.DONE,
                    2,
                ),
            ]
            for bucket_name, title, description, status, hours in examples:
                task = models.Task(
                    bucket=buckets[bucket_name],
                    owner=user,
                    title=title,
                    description=description,
                    status=status,
                    hours_spent=hours,
                )
                if hours:
                    task.time_logs.append(models.TimeLog(hours=hours, user=user))
                db.add(task)

        db.commit()


if __name__ == "__main__":
    seed_demo()
    print(f"Demo account ready: {DEMO_USERNAME}")
