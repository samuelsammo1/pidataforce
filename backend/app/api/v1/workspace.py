"""Authenticated organization, project, dataset and task endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.models.workspace import Dataset, Organization, OrganizationMember, Project, Task
from app.schemas.workspace import (
    DatasetCreate,
    DatasetRead,
    OrganizationCreate,
    OrganizationRead,
    ProjectCreate,
    ProjectRead,
    TaskCreate,
    TaskRead,
)

router = APIRouter(prefix="/workspace", tags=["Workspace"])


def _organization_access(db: Session, organization_id: str, user: User) -> Organization:
    organization = db.get(Organization, organization_id)
    if organization is None:
        raise HTTPException(status_code=404, detail="Organization not found")
    membership = db.query(OrganizationMember).filter_by(
        organization_id=organization_id, user_id=user.id
    ).first()
    if organization.owner_id != user.id and membership is None:
        raise HTTPException(status_code=403, detail="You do not have access to this organization")
    return organization


def _project_access(db: Session, project_id: str, user: User) -> Project:
    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    organization = _organization_access(db, project.organization_id, user)
    return project


def _can_manage_project(db: Session, project: Project, user: User) -> bool:
    organization = db.get(Organization, project.organization_id)
    if organization.owner_id == user.id:
        return True
    membership = db.query(OrganizationMember).filter_by(
        organization_id=organization.id, user_id=user.id
    ).first()
    return membership is not None and membership.role in ("owner", "admin")


@router.get("/organizations", response_model=list[OrganizationRead])
def list_organizations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Organization)
        .outerjoin(OrganizationMember, OrganizationMember.organization_id == Organization.id)
        .filter(
            (Organization.owner_id == current_user.id)
            | (OrganizationMember.user_id == current_user.id)
        )
        .distinct()
        .order_by(Organization.created_at.desc())
        .all()
    )


@router.post("/organizations", response_model=OrganizationRead, status_code=status.HTTP_201_CREATED)
def create_organization(
    payload: OrganizationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    organization = Organization(
        name=payload.name.strip(),
        slug=payload.slug,
        description=payload.description,
        owner_id=current_user.id,
    )
    try:
        db.add(organization)
        db.flush()
        db.add(OrganizationMember(
            organization_id=organization.id,
            user_id=current_user.id,
            role="owner",
        ))
        db.commit()
        db.refresh(organization)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="That organization slug is already in use")
    return organization


@router.get("/organizations/{organization_id}/projects", response_model=list[ProjectRead])
def list_projects(
    organization_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _organization_access(db, organization_id, current_user)
    return db.query(Project).filter_by(organization_id=organization_id).order_by(Project.created_at.desc()).all()


@router.post("/organizations/{organization_id}/projects", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
def create_project(
    organization_id: str,
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    organization = _organization_access(db, organization_id, current_user)
    membership = db.query(OrganizationMember).filter_by(
        organization_id=organization_id, user_id=current_user.id
    ).first()
    if organization.owner_id != current_user.id and (
        membership is None or membership.role not in ("admin", "owner")
    ):
        raise HTTPException(status_code=403, detail="Only organization owners and admins can create projects")
    project = Project(
        organization_id=organization_id,
        name=payload.name.strip(),
        description=payload.description,
        created_by_id=current_user.id,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get("/projects/{project_id}/datasets", response_model=list[DatasetRead])
def list_datasets(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = _project_access(db, project_id, current_user)
    return db.query(Dataset).filter_by(project_id=project.id).order_by(Dataset.created_at.desc()).all()


@router.post("/projects/{project_id}/datasets", response_model=DatasetRead, status_code=status.HTTP_201_CREATED)
def create_dataset(
    project_id: str,
    payload: DatasetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = _project_access(db, project_id, current_user)
    if not _can_manage_project(db, project, current_user):
        raise HTTPException(status_code=403, detail="Only organization owners and admins can add datasets")
    dataset = Dataset(
        project_id=project.id,
        name=payload.name.strip(),
        description=payload.description,
        status="metadata_only",
        created_by_id=current_user.id,
    )
    db.add(dataset)
    db.commit()
    db.refresh(dataset)
    return dataset


@router.get("/projects/{project_id}/tasks", response_model=list[TaskRead])
def list_tasks(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = _project_access(db, project_id, current_user)
    return db.query(Task).filter_by(project_id=project.id).order_by(Task.created_at.desc()).all()


@router.post("/projects/{project_id}/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(
    project_id: str,
    payload: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = _project_access(db, project_id, current_user)
    if not _can_manage_project(db, project, current_user):
        raise HTTPException(status_code=403, detail="Only organization owners and admins can create tasks")
    task = Task(
        project_id=project.id,
        title=payload.title.strip(),
        instructions=payload.instructions.strip(),
        task_type=payload.task_type,
        status="draft",
        reward_amount=str(payload.reward_amount) if payload.reward_amount is not None else None,
        created_by_id=current_user.id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task
