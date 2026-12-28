"""Authenticated organization, project, dataset and task endpoints."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import and_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.models.payout import TaskPayout
from app.models.workspace import Dataset, Organization, OrganizationMember, Project, Task, TaskClaim, TaskSubmission
from app.schemas.workspace import (
    DatasetCreate,
    DatasetRead,
    OrganizationCreate,
    OrganizationRead,
    ProjectCreate,
    ProjectRead,
    TaskCreate,
    TaskRead,
    TaskPublish,
    TaskClaimRead,
    SubmissionCreate,
    SubmissionReview,
    SubmissionRead,
    OrganizationMemberUpsert,
    OrganizationMemberRead,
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


@router.get("/organizations/{organization_id}/members", response_model=list[OrganizationMemberRead])
def list_organization_members(
    organization_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _organization_access(db, organization_id, current_user)
    rows = (
        db.query(OrganizationMember, User)
        .join(User, User.id == OrganizationMember.user_id)
        .filter(OrganizationMember.organization_id == organization_id)
        .order_by(OrganizationMember.created_at.asc())
        .all()
    )
    return [
        {"user_id": member.user_id, "username": user.username, "role": member.role, "created_at": member.created_at}
        for member, user in rows
    ]


@router.post("/organizations/{organization_id}/members", response_model=OrganizationMemberRead, status_code=status.HTTP_201_CREATED)
def add_organization_member(
    organization_id: str,
    payload: OrganizationMemberUpsert,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    organization = _organization_access(db, organization_id, current_user)
    if not _can_manage_organization(db, organization_id, current_user):
        raise HTTPException(status_code=403, detail="Only organization owners and admins can manage members")
    target = db.query(User).filter(User.username == payload.username).first()
    if target is None:
        raise HTTPException(status_code=404, detail="No PiDataForce user found with that username")
    if target.id == organization.owner_id:
        raise HTTPException(status_code=409, detail="The organization owner role cannot be changed")
    member = db.query(OrganizationMember).filter_by(
        organization_id=organization_id, user_id=target.id
    ).first()
    if member is None:
        member = OrganizationMember(
            organization_id=organization_id,
            user_id=target.id,
            role=payload.role,
        )
        db.add(member)
    else:
        member.role = payload.role
    db.commit()
    db.refresh(member)
    return {"user_id": target.id, "username": target.username, "role": member.role, "created_at": member.created_at}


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



def _task_organization(db: Session, task: Task) -> Organization:
    project = db.get(Project, task.project_id)
    return db.get(Organization, project.organization_id)


def _can_manage_organization(db: Session, organization_id: str, user: User) -> bool:
    organization = db.get(Organization, organization_id)
    if organization is None:
        return False
    if organization.owner_id == user.id:
        return True
    membership = db.query(OrganizationMember).filter_by(
        organization_id=organization_id, user_id=user.id
    ).first()
    return membership is not None and membership.role in ("owner", "admin")


def _can_review_organization(db: Session, organization_id: str, user: User) -> bool:
    """Review permission is separate from organization management permission."""
    organization = db.get(Organization, organization_id)
    if organization is None:
        return False
    if organization.owner_id == user.id:
        return True
    membership = db.query(OrganizationMember).filter_by(
        organization_id=organization_id, user_id=user.id
    ).first()
    return membership is not None and membership.role in ("owner", "admin", "reviewer")


@router.post("/tasks/{task_id}/publish", response_model=TaskRead)
def publish_task(
    task_id: str,
    payload: TaskPublish,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if not _can_manage_project(db, _project_access(db, task.project_id, current_user), current_user):
        raise HTTPException(status_code=403, detail="Only organization owners and admins can publish tasks")
    if task.status != "draft":
        raise HTTPException(status_code=409, detail="Only draft tasks can be published")
    task.status = payload.status
    db.commit()
    db.refresh(task)
    return task


@router.get("/marketplace/tasks", response_model=list[TaskRead])
def list_marketplace_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Show published tasks not owned by the current user."""
    return (
        db.query(Task)
        .join(Project, Project.id == Task.project_id)
        .join(Organization, Organization.id == Project.organization_id)
        .outerjoin(
            OrganizationMember,
            and_(
                OrganizationMember.organization_id == Organization.id,
                OrganizationMember.user_id == current_user.id,
            ),
        )
        .filter(
            Task.status == "published",
            Organization.owner_id != current_user.id,
            OrganizationMember.id.is_(None),
        )
        .order_by(Task.created_at.desc())
        .all()
    )


@router.post("/tasks/{task_id}/claim", response_model=TaskClaimRead, status_code=status.HTTP_201_CREATED)
def claim_task(
    task_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Lock the task row so concurrent claims serialize on databases that support
    # SELECT ... FOR UPDATE. The partial unique index is the final concurrency guard.
    task = db.query(Task).filter(Task.id == task_id).with_for_update().first()
    if task is None or task.status != "published":
        raise HTTPException(status_code=404, detail="Published task not found")
    organization = _task_organization(db, task)
    membership = db.query(OrganizationMember).filter_by(
        organization_id=organization.id, user_id=current_user.id
    ).first()
    if organization.owner_id == current_user.id or membership is not None:
        raise HTTPException(status_code=403, detail="Organization members cannot claim their own tasks")
    claim = TaskClaim(task_id=task.id, contributor_id=current_user.id, status="claimed")
    task.status = "claimed"
    try:
        db.add(claim)
        db.commit()
        db.refresh(claim)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="This task has already been claimed")
    return claim


@router.post("/claims/{claim_id}/submissions", response_model=SubmissionRead, status_code=status.HTTP_201_CREATED)
def submit_claim_work(
    claim_id: str,
    payload: SubmissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    claim = db.get(TaskClaim, claim_id)
    if claim is None:
        raise HTTPException(status_code=404, detail="Task claim not found")
    if claim.contributor_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only submit work for your own claim")
    if claim.status != "claimed":
        raise HTTPException(status_code=409, detail="This claim is not accepting submissions")
    submission = TaskSubmission(
        claim_id=claim.id,
        contributor_id=current_user.id,
        content=payload.content.strip(),
        status="pending",
    )
    claim.status = "submitted"
    db.add(submission)
    try:
        db.commit()
        db.refresh(submission)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="A submission already exists for this claim")
    return submission


@router.get("/organizations/{organization_id}/submissions", response_model=list[SubmissionRead])
def list_organization_submissions(
    organization_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _organization_access(db, organization_id, current_user)
    if not _can_review_organization(db, organization_id, current_user):
        raise HTTPException(status_code=403, detail="Only organization owners, admins, and reviewers can review submissions")
    return (
        db.query(TaskSubmission)
        .join(TaskClaim, TaskClaim.id == TaskSubmission.claim_id)
        .join(Task, Task.id == TaskClaim.task_id)
        .join(Project, Project.id == Task.project_id)
        .filter(Project.organization_id == organization_id)
        .order_by(TaskSubmission.submitted_at.desc())
        .all()
    )


@router.post("/submissions/{submission_id}/review", response_model=SubmissionRead)
def review_submission(
    submission_id: str,
    payload: SubmissionReview,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    submission = db.get(TaskSubmission, submission_id)
    if submission is None:
        raise HTTPException(status_code=404, detail="Submission not found")
    claim = db.get(TaskClaim, submission.claim_id)
    task = db.get(Task, claim.task_id)
    organization = _task_organization(db, task)
    if not _can_review_organization(db, organization.id, current_user):
        raise HTTPException(status_code=403, detail="Only organization owners, admins, and reviewers can review submissions")
    if submission.status != "pending":
        raise HTTPException(status_code=409, detail="This submission has already been reviewed")
    submission.status = payload.decision
    submission.reviewer_id = current_user.id
    submission.review_note = payload.review_note
    submission.reviewed_at = datetime.now(timezone.utc)
    # Rejected claims become historical records; a new active claim may then
    # be created without deleting the previous contributor's submission.
    claim.status = payload.decision
    task.status = "completed" if payload.decision == "approved" else "published"
    if payload.decision == "approved" and task.reward_amount is not None:
        from decimal import Decimal, InvalidOperation

        try:
            reward = Decimal(task.reward_amount)
        except InvalidOperation:
            db.rollback()
            raise HTTPException(status_code=409, detail="Task reward amount is invalid; payout was not staged")
        if reward > 0:
            contributor = db.get(User, submission.contributor_id)
            if contributor is None or not contributor.pi_uid:
                db.rollback()
                raise HTTPException(status_code=409, detail="Contributor Pi identity is unavailable; payout was not staged")
            existing_payout = db.query(TaskPayout).filter_by(submission_id=submission.id).first()
            if existing_payout is None:
                db.add(TaskPayout(submission_id=submission.id, contributor_id=submission.contributor_id, amount=reward, status="pending"))
    db.commit()
    db.refresh(submission)
    return submission


@router.post("/payouts/{payout_id}/send")
async def send_task_payout(
    payout_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Send one approved Testnet payout; ambiguous failures require manual reconciliation."""
    payout = db.query(TaskPayout).filter(TaskPayout.id == payout_id).with_for_update().first()
    if payout is None:
        raise HTTPException(status_code=404, detail="Payout not found")
    submission = db.get(TaskSubmission, payout.submission_id)
    claim = db.get(TaskClaim, submission.claim_id)
    task = db.get(Task, claim.task_id)
    organization = _task_organization(db, task)
    if not _can_manage_organization(db, organization.id, current_user):
        raise HTTPException(status_code=403, detail="Only organization owners and admins can send payouts")
    if payout.status != "pending":
        raise HTTPException(status_code=409, detail="Payout is not pending; inspect its ledger status before taking action")
    contributor = db.get(User, payout.contributor_id)
    if contributor is None or not contributor.pi_uid:
        raise HTTPException(status_code=409, detail="Contributor Pi identity is unavailable")
    payout.status = "processing"
    payout.error = None
    db.commit()
    try:
        from app.services.pi_a2u import submit_a2u
        payment_id, txid = await submit_a2u(
            recipient_uid=contributor.pi_uid,
            amount=payout.amount,
            memo=f"PiDataForce task {submission.id}",
            metadata={"submission_id": submission.id, "payout_id": payout.id},
        )
    except Exception as exc:
        payout = db.query(TaskPayout).filter(TaskPayout.id == payout_id).with_for_update().first()
        payout.status = "reconciliation_required"
        payout.error = str(exc)[:1000]
        db.commit()
        raise HTTPException(status_code=502, detail="Payout could not be confirmed. It is locked for reconciliation; do not retry or send manually.") from None
    payout = db.query(TaskPayout).filter(TaskPayout.id == payout_id).with_for_update().first()
    payout.pi_payment_id = payment_id
    payout.txid = txid
    payout.status = "paid"
    payout.paid_at = datetime.now(timezone.utc)
    payout.error = None
    db.commit()
    return {"id": payout.id, "status": payout.status, "amount": str(payout.amount), "pi_payment_id": payment_id, "txid": txid}


@router.get("/me/payouts")
def list_my_payouts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List the authenticated contributor payout ledger without exposing wallet secrets."""
    return (
        db.query(TaskPayout)
        .filter(TaskPayout.contributor_id == current_user.id)
        .order_by(TaskPayout.created_at.desc())
        .all()
    )


@router.get("/me/context")
def get_workspace_context(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return the authenticated user's Pioneer identity and organization roles."""
    memberships = (
        db.query(OrganizationMember, Organization)
        .join(Organization, Organization.id == OrganizationMember.organization_id)
        .filter(OrganizationMember.user_id == current_user.id)
        .all()
    )
    owned = (
        db.query(Organization)
        .filter(Organization.owner_id == current_user.id)
        .all()
    )
    organizations = []
    seen = set()
    for org in owned:
        organizations.append({"id": org.id, "name": org.name, "slug": org.slug, "role": "owner"})
        seen.add(org.id)
    for member, org in memberships:
        if org.id not in seen:
            organizations.append({"id": org.id, "name": org.name, "slug": org.slug, "role": member.role})
            seen.add(org.id)
    return {
        "user_id": current_user.id,
        "username": current_user.username,
        "is_pioneer": True,
        "organizations": organizations,
    }


@router.get("/me/submissions", response_model=list[SubmissionRead])
def list_my_submissions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return only submissions created by the authenticated Pioneer."""
    return (
        db.query(TaskSubmission)
        .filter(TaskSubmission.contributor_id == current_user.id)
        .order_by(TaskSubmission.submitted_at.desc())
        .all()
    )
