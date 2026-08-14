"""Cascade time-log deletion with tasks.

Revision ID: c84f4ad19e32
Revises: b2193ab0e91f
"""

from typing import Sequence, Union

from alembic import op

revision: str = "c84f4ad19e32"
down_revision: Union[str, None] = "b2193ab0e91f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint("time_logs_task_id_fkey", "time_logs", type_="foreignkey")
    op.create_foreign_key(
        "time_logs_task_id_fkey",
        "time_logs",
        "tasks",
        ["task_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    op.drop_constraint("time_logs_task_id_fkey", "time_logs", type_="foreignkey")
    op.create_foreign_key(
        "time_logs_task_id_fkey",
        "time_logs",
        "tasks",
        ["task_id"],
        ["id"],
    )
