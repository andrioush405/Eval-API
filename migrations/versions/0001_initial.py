"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-06-17

"""
from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "evaluations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("prompt", sa.Text(), nullable=False),
        sa.Column("model_a", sa.String(length=120), nullable=False),
        sa.Column("response_a", sa.Text(), nullable=False),
        sa.Column("model_b", sa.String(length=120), nullable=False),
        sa.Column("response_b", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        "ratings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("evaluation_id", sa.Integer(), nullable=False),
        sa.Column(
            "verdict",
            sa.Enum("a", "b", "tie", "both_weak", name="verdict", native_enum=False, length=16),
            nullable=False,
        ),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["evaluation_id"], ["evaluations.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_ratings_evaluation_id", "ratings", ["evaluation_id"])


def downgrade() -> None:
    op.drop_index("ix_ratings_evaluation_id", table_name="ratings")
    op.drop_table("ratings")
    op.drop_table("evaluations")
