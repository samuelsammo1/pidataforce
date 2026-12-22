"""Pydantic schemas for organization, project, dataset and task APIs."""

from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class OrganizationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    slug: str = Field(min_length=2, max_length=180, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    description: str | None = Field(default=None, max_length=4000)


class OrganizationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    slug: str
    description: str | None
    approval_status: str
    review_note: str | None
    reviewed_at: datetime | None
    owner_id: str
    created_at: datetime


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    description: str | None = Field(default=None, max_length=4000)


class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    organization_id: str
    name: str
    description: str | None
    status: str
    created_by_id: str
    created_at: datetime


class DatasetCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    description: str | None = Field(default=None, max_length=4000)


class DatasetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    project_id: str
    name: str
    description: str | None
    status: str
    created_by_id: str
    created_at: datetime


class TaskCreate(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    instructions: str = Field(min_length=10, max_length=12000)
    task_type: str = Field(default="labeling", pattern=r"^(labeling|classification|validation|transcription)$")
    reward_amount: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=6)


class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    project_id: str
    title: str
    instructions: str
    task_type: str
    status: str
    reward_amount: str | None
    created_by_id: str
    created_at: datetime


class TaskPublish(BaseModel):
    status: str = Field(default="published", pattern=r"^published$")


class TaskClaimRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    task_id: str
    status: str
    claimed_at: datetime


class SubmissionCreate(BaseModel):
    content: str = Field(min_length=1, max_length=20000)


class SubmissionReview(BaseModel):
    decision: str = Field(pattern=r"^(approved|rejected)$")
    review_note: str | None = Field(default=None, max_length=4000)


class SubmissionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    claim_id: str
    contributor_id: str
    content: str
    status: str
    reviewer_id: str | None
    review_note: str | None
    submitted_at: datetime
    reviewed_at: datetime | None


class OrganizationContextRead(BaseModel):
    id: str
    name: str
    slug: str
    role: str
    approval_status: str
    review_note: str | None = None


class WorkspaceContextRead(BaseModel):
    user_id: str
    username: str | None
    is_pioneer: bool = True
    organizations: list[OrganizationContextRead]
    is_platform_admin: bool = False
    organization_applications: list[OrganizationContextRead] = []


class OrganizationMemberUpsert(BaseModel):
    username: str = Field(min_length=1, max_length=128)
    role: str = Field(pattern=r"^(admin|reviewer|member)$")


class OrganizationMemberRead(BaseModel):
    user_id: str
    username: str | None
    role: str
    created_at: datetime
