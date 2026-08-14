"""Seed work buckets and add task constraints.

Revision ID: b2193ab0e91f
Revises: 6a58af7e5b65
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "b2193ab0e91f"
down_revision: Union[str, None] = "6a58af7e5b65"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_tasks_hours_spent_nonnegative", "tasks", "hours_spent >= 0"
    )
    op.create_index(
        "ix_tasks_user_bucket_status",
        "tasks",
        ["user_id", "bucket_id", "status"],
    )
    buckets = sa.table(
        "buckets",
        sa.column("id", sa.UUID()),
        sa.column("name", sa.String()),
        sa.column("display_order", sa.Integer()),
    )
    op.bulk_insert(
        buckets,
        [
            {
                "id": "10000000-0000-0000-0000-000000000001",
                "name": "Product Support",
                "display_order": 0,
            },
            {
                "id": "10000000-0000-0000-0000-000000000002",
                "name": "Design & Analysis",
                "display_order": 1,
            },
            {
                "id": "10000000-0000-0000-0000-000000000003",
                "name": "Feature Development",
                "display_order": 2,
            },
            {
                "id": "10000000-0000-0000-0000-000000000004",
                "name": "Customer Ops",
                "display_order": 3,
            },
        ],
    )


def downgrade() -> None:
    op.execute(
        "DELETE FROM buckets WHERE id::text LIKE '10000000-0000-0000-0000-00000000000%'"
    )
    op.drop_index("ix_tasks_user_bucket_status", table_name="tasks")
    op.drop_constraint(
        "ck_tasks_hours_spent_nonnegative", "tasks", type_="check"
    )
