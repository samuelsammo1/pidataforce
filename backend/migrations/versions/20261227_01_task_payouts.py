"""Create idempotent task payout ledger."""
from alembic import op
import sqlalchemy as sa
revision = "20261227_01"
down_revision = "20261218_01"
branch_labels = None
depends_on = None
def upgrade():
    op.create_table("task_payouts",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("submission_id", sa.String(), sa.ForeignKey("task_submissions.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("contributor_id", sa.String(), sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("amount", sa.Numeric(18, 7), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="pending"),
        sa.Column("pi_payment_id", sa.String(128), nullable=True),
        sa.Column("txid", sa.String(128), nullable=True),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("submission_id", name="uq_task_payout_submission"),
        sa.UniqueConstraint("pi_payment_id", name="uq_task_payout_pi_payment"),
        sa.UniqueConstraint("txid", name="uq_task_payout_txid"))
    op.create_index("ix_task_payouts_submission_id", "task_payouts", ["submission_id"])
    op.create_index("ix_task_payouts_contributor_id", "task_payouts", ["contributor_id"])
    op.create_index("ix_task_payouts_status", "task_payouts", ["status"])
def downgrade():
    op.drop_index("ix_task_payouts_status", table_name="task_payouts")
    op.drop_index("ix_task_payouts_contributor_id", table_name="task_payouts")
    op.drop_index("ix_task_payouts_submission_id", table_name="task_payouts")
    op.drop_table("task_payouts")