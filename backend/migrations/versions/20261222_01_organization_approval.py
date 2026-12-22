"""Add platform approval workflow for organization applications.

Revision ID: 20261222_01
Revises: 20261218_01
"""
from alembic import op
import sqlalchemy as sa

revision = "20261222_01"
down_revision = "20261218_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("organizations", sa.Column("approval_status", sa.String(length=24), nullable=False, server_default="approved"))
    op.add_column("organizations", sa.Column("review_note", sa.Text(), nullable=True))
    op.add_column("organizations", sa.Column("reviewed_by_id", sa.String(), nullable=True))
    op.add_column("organizations", sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True))
    op.alter_column("organizations", "approval_status", server_default="pending")
    op.create_index("ix_organizations_approval_status", "organizations", ["approval_status"])
    op.create_foreign_key("fk_organizations_reviewed_by_id_users", "organizations", "users", ["reviewed_by_id"], ["id"], ondelete="RESTRICT")
    # Existing organizations retain access; only new applications require review.


def downgrade() -> None:
    op.drop_constraint("fk_organizations_reviewed_by_id_users", "organizations", type_="foreignkey")
    op.drop_index("ix_organizations_approval_status", table_name="organizations")
    op.drop_column("organizations", "reviewed_at")
    op.drop_column("organizations", "reviewed_by_id")
    op.drop_column("organizations", "review_note")
    op.drop_column("organizations", "approval_status")
