"""Reward model for marketplace."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text, Numeric
from sqlalchemy.orm import relationship

from app.db.session import Base


class Reward(Base):
    """Model for marketplace rewards."""

    __tablename__ = "rewards"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    amount = Column(Numeric(20, 8), nullable=False)
    status = Column(String, nullable=False, default="pending")
    pi_txn_id = Column(String, nullable=True)
    created_by_id = Column(String, ForeignKey("users.id"), nullable=False)
    created_at = Column(
    DateTime(timezone=True),
    default=lambda: datetime.now(timezone.utc),
    nullable=False
)

    # Status values: pending, processing, approved, paid, cancelled, expired