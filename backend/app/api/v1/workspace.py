"""Authenticated organization and project workspace endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.models.workspace import Organization, OrganizationMember, Project
from app.schemas.workspace import (
    OrganizationCreate,
    OrganizationRead,
    ProjectCreate,
    ProjectRead,
)

router = APIRouter(prefix="/workspace", tags=["Workspace"])


def _organization_access(db: Session, organization_id: str, user: User) -> Organization:
    organization = db.get(Organization, organization_id)
    if organization is None:
        raise HTTPException(status_code=404, detail="Organization not found")

    membership = (
        db.query(OrganizationMember)
        .filter_by(organization_id=organization_id, user_id=user.id)
        .first()
    )
    if organization.owner_id != user.id and membership is None:
        raise HTTPException(status_code=403, detail="You do not have access to this organization")
    return organization


@router.get("/organizations", response_model=list[OrganizationRead])
def list_organizations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List organizations owned by or shared with the signed-in user."""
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


@router.post(
    "/organizations",
    response_model=OrganizationRead,
    status_code=status.HTTP_201_CREATED,
)
def create_organization(
    payload: OrganizationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create an organization and assign its creator the owner role."""
    organization = Organization(
        name=payload.name.strip(),
        slug=payload.slug,
        description=payload.description,
        owner_id=current_user.id,
    )
    try:
        db.add(organization)
        db.flush()
        db.add(
            OrganizationMember(
                organization_id=organization.id,
                user_id=current_user.id,
                role="owner",
            )
        )
        db.commit()
        db.refresh(organization)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="That organization slug is already in use")
    return organization


@router.get(
    "/organizations/{organization_id}/projects",
    response_model=list[ProjectRead],
)
def list_projects(
    organization_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _organization_access(db, organization_id, current_user)
    return (
        db.query(Project)
        .filter(Project.organization_id == organization_id)
        .order_by(Project.created_at.desc())
        .all()
    )


@router.post(
    "/organizations/{organization_id}/projects",
    response_model=ProjectRead,
    status_code=status.HTTP_201_CREATED,
)
def create_project(
    organization_id: str,
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    organization = _organization_access(db, organization_id, current_user)
    membership = (
        db.query(OrganizationMember)
        .filter_by(organization_id=organization_id, user_id=current_user.id)
        .first()
    )
    if organization.owner_id != current_user.id and (
        membership is None or membership.role not in ("admin", "owner")
    ):
        raise HTTPException(
            status_code=403,
            detail="Only organization owners and admins can create projects",
        )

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
