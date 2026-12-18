"""Organization and contributor marketplace models."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Column, String, DateTime, ForeignKey, Text, UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.db.session import Base


def _uuid():
    return str(uuid.uuid4())


def _now():
    return datetime.now(timezone.utc)


class Organization(Base):
    __tablename__ = "organizations"
    id = Column(String, primary_key=True, default=_uuid)
    name = Column(String(160), nullable=False)
    slug = Column(String(180), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    owner_id = Column(String, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=_now, nullable=False)
    memberships = relationship("OrganizationMember", back_populates="organization", cascade="all, delete-orphan")
    projects = relationship("Project", back_populates="organization", cascade="all, delete-orphan")


class OrganizationMember(Base):
    __tablename__ = "organization_members"
    __table_args__ = (UniqueConstraint("organization_id", "user_id", name="uq_org_member"),)
    id = Column(String, primary_key=True, default=_uuid)
    organization_id = Column(String, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(32), nullable=False, default="member")
    created_at = Column(DateTime(timezone=True), default=_now, nullable=False)
    organization = relationship("Organization", back_populates="memberships")


class Project(Base):
    __tablename__ = "projects"
    id = Column(String, primary_key=True, default=_uuid)
    organization_id = Column(String, ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(180), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(24), nullable=False, default="draft")
    created_by_id = Column(String, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now, nullable=False)
    organization = relationship("Organization", back_populates="projects")
    datasets = relationship("Dataset", back_populates="project", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="project", cascade="all, delete-orphan")


class Dataset(Base):
    __tablename__ = "datasets"
    id = Column(String, primary_key=True, default=_uuid)
    project_id = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(180), nullable=False)
    description = Column(Text, nullable=True)
    storage_key = Column(String(512), nullable=True)
    status = Column(String(24), nullable=False, default="metadata_only")
    created_by_id = Column(String, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now, nullable=False)
    project = relationship("Project", back_populates="datasets")


class Task(Base):
    __tablename__ = "tasks"
    id = Column(String, primary_key=True, default=_uuid)
    project_id = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(180), nullable=False)
    instructions = Column(Text, nullable=False)
    task_type = Column(String(40), nullable=False, default="labeling")
    status = Column(String(24), nullable=False, default="draft", index=True)
    reward_amount = Column(String(40), nullable=True)
    created_by_id = Column(String, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now, nullable=False)
    project = relationship("Project", back_populates="tasks")


class TaskClaim(Base):
    __tablename__ = "task_claims"
    __table_args__ = (UniqueConstraint("task_id", name="uq_task_single_claim"),)
    id = Column(String, primary_key=True, default=_uuid)
    task_id = Column(String, ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, index=True)
    contributor_id = Column(String, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
    status = Column(String(24), nullable=False, default="claimed")
    claimed_at = Column(DateTime(timezone=True), default=_now, nullable=False)


class TaskSubmission(Base):
    __tablename__ = "task_submissions"
    __table_args__ = (UniqueConstraint("claim_id", name="uq_submission_per_claim"),)
    id = Column(String, primary_key=True, default=_uuid)
    claim_id = Column(String, ForeignKey("task_claims.id", ondelete="CASCADE"), nullable=False, index=True)
    contributor_id = Column(String, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
    content = Column(Text, nullable=False)
    status = Column(String(24), nullable=False, default="pending", index=True)
    reviewer_id = Column(String, ForeignKey("users.id", ondelete="RESTRICT"), nullable=True)
    review_note = Column(Text, nullable=True)
    submitted_at = Column(DateTime(timezone=True), default=_now, nullable=False)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)



class TaskClaim(Base):
    __tablename__ = "task_claims"
    __table_args__ = (UniqueConstraint("task_id", name="uq_task_single_claim"),)

    id = Column(String, primary_key=True, default=_uuid)
    task_id = Column(String, ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False, index=True)
    contributor_id = Column(String, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
    status = Column(String(24), nullable=False, default="claimed")
    claimed_at = Column(DateTime(timezone=True), default=_now, nullable=False)


class TaskSubmission(Base):
    __tablename__ = "task_submissions"
    __table_args__ = (UniqueConstraint("claim_id", name="uq_submission_per_claim"),)

    id = Column(String, primary_key=True, default=_uuid)
    claim_id = Column(String, ForeignKey("task_claims.id", ondelete="CASCADE"), nullable=False, index=True)
    contributor_id = Column(String, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True)
    content = Column(Text, nullable=False)
    status = Column(String(24), nullable=False, default="pending", index=True)
    reviewer_id = Column(String, ForeignKey("users.id", ondelete="RESTRICT"), nullable=True)
    review_note = Column(Text, nullable=True)
    submitted_at = Column(DateTime(timezone=True), default=_now, nullable=False)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
