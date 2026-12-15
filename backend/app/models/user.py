"""User model."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, DateTime

from app.db.session import Base


class User(Base):
    """Model for PiDataForce users."""

    __tablename__ = "users"

    id = Column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    pi_uid = Column(
        String(128),
        unique=True,
        nullable=False,
        index=True
    )

    username = Column(String(128), nullable=True)

    email = Column(String, unique=True, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )