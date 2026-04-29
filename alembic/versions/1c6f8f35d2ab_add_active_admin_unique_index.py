"""Add unique index for active admins per department

Revision ID: 1c6f8f35d2ab
Revises: 9db327753a46
Create Date: 2026-04-29 11:55:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "1c6f8f35d2ab"
down_revision: Union[str, None] = "9db327753a46"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "uq_active_admin_per_department",
        "users",
        ["department_ward_id"],
        unique=True,
        postgresql_where=sa.text("role = 'admin' AND is_active = true"),
    )


def downgrade() -> None:
    op.drop_index("uq_active_admin_per_department", table_name="users")
