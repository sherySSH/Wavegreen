"""Record who logged time, the day it was worked, and a note.

Revision ID: d3e7a1f5c902
Revises: c84f4ad19e32
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "d3e7a1f5c902"
down_revision: Union[str, None] = "c84f4ad19e32"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("time_logs", sa.Column("user_id", sa.UUID(), nullable=True))
    op.add_column("time_logs", sa.Column("work_date", sa.Date(), nullable=True))
    op.add_column("time_logs", sa.Column("note", sa.String(length=500), nullable=True))

    # Existing entries were logged by the task owner on the day they were recorded.
    op.execute(
        """
        UPDATE time_logs
        SET user_id = tasks.user_id,
            work_date = time_logs.logged_at::date
        FROM tasks
        WHERE tasks.id = time_logs.task_id
        """
    )

    op.alter_column("time_logs", "user_id", nullable=False)
    op.alter_column("time_logs", "work_date", nullable=False)
    op.create_foreign_key(
        "time_logs_user_id_fkey",
        "time_logs",
        "users",
        ["user_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_check_constraint("ck_time_logs_hours_nonzero", "time_logs", "hours <> 0")
    op.create_index(
        "ix_time_logs_task_work_date", "time_logs", ["task_id", "work_date"]
    )


def downgrade() -> None:
    op.drop_index("ix_time_logs_task_work_date", table_name="time_logs")
    op.drop_constraint("ck_time_logs_hours_nonzero", "time_logs", type_="check")
    op.drop_constraint("time_logs_user_id_fkey", "time_logs", type_="foreignkey")
    op.drop_column("time_logs", "note")
    op.drop_column("time_logs", "work_date")
    op.drop_column("time_logs", "user_id")
