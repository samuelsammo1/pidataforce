"""Auditable Pi Testnet contributor payouts."""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey, Numeric, Text, UniqueConstraint
from app.db.session import Base
class TaskPayout(Base):
    __tablename__ = "task_payouts"
    __table_args__ = (UniqueConstraint("submission_id", name="uq_task_payout_submission"), UniqueConstraint("pi_payment_id", name="uq_task_payout_pi_payment"), UniqueConstraint("txid", name="uq_task_payout_txid")) ,
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    submission_id = Column(String, ForeignKey("task_submissions.id", ondelete="RESTRICT"), nullable=False, index=True)
    contributor_id = Column(String, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
    amount = Column(Numeric(18, 7), nullable=False)
    status = Column(String(24), nullable=False, default="pending", index=True)
    pi_payment_id = Column(String(128), nullable=True, unique=True)
    txid = Column(String(128), nullable=True, unique=True)
    error = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    paid_at = Column(DateTime(timezone=True), nullable=True)