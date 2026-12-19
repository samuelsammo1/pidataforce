"""Tests for authenticated workspace, dataset and task endpoints."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.deps import get_current_user
from app.db.session import Base, get_db
from app.main import app
from app.models.user import User

engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)
    db = TestingSession()
    user = User(id="test-user-1", pi_uid="pi-test-uid", username="testcontributor")
    db.add(user)
    db.commit()

    def override_get_db():
        yield db

    active_user = [user]

    def override_current_user():
        return active_user[0]

    def switch_test_user(new_user):
        db.add(new_user)
        db.commit()
        active_user[0] = new_user

    app.state.switch_test_user = switch_test_user
    app.state.owner_test_user = user
    app.state.testing_db = db

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_current_user
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    if hasattr(app.state, "switch_test_user"):
        del app.state.switch_test_user
    if hasattr(app.state, "owner_test_user"):
        del app.state.owner_test_user
    if hasattr(app.state, "testing_db"):
        del app.state.testing_db
    db.close()
    Base.metadata.drop_all(bind=engine)


def create_project(client):
    organization = client.post(
        "/v1/workspace/organizations",
        json={"name": "Acme AI", "slug": "acme-ai"},
    )
    assert organization.status_code == 201
    project = client.post(
        f"/v1/workspace/organizations/{organization.json()['id']}/projects",
        json={"name": "Image QA", "description": "Image quality project"},
    )
    assert project.status_code == 201
    return project.json()


def test_create_and_list_organization(client):
    response = client.post(
        "/v1/workspace/organizations",
        json={"name": "Acme AI", "slug": "acme-ai", "description": "AI data operations"},
    )
    assert response.status_code == 201
    organization = response.json()
    assert organization["owner_id"] == "test-user-1"
    listed = client.get("/v1/workspace/organizations")
    assert listed.status_code == 200
    assert [item["id"] for item in listed.json()] == [organization["id"]]


def test_duplicate_organization_slug_returns_conflict(client):
    payload = {"name": "First Team", "slug": "same-slug"}
    assert client.post("/v1/workspace/organizations", json=payload).status_code == 201
    duplicate = client.post(
        "/v1/workspace/organizations",
        json={"name": "Second Team", "slug": "same-slug"},
    )
    assert duplicate.status_code == 409


def test_create_and_list_project(client):
    project = create_project(client)
    listed = client.get(f"/v1/workspace/organizations/{project['organization_id']}/projects")
    assert listed.status_code == 200
    assert [item["id"] for item in listed.json()] == [project["id"]]


def test_create_and_list_dataset_metadata(client):
    project = create_project(client)
    created = client.post(
        f"/v1/workspace/projects/{project['id']}/datasets",
        json={"name": "Training images", "description": "Initial image batch"},
    )
    assert created.status_code == 201
    dataset = created.json()
    assert dataset["project_id"] == project["id"]
    assert dataset["status"] == "metadata_only"
    listed = client.get(f"/v1/workspace/projects/{project['id']}/datasets")
    assert listed.status_code == 200
    assert [item["id"] for item in listed.json()] == [dataset["id"]]


def test_create_and_list_draft_task(client):
    project = create_project(client)
    created = client.post(
        f"/v1/workspace/projects/{project['id']}/tasks",
        json={
            "title": "Label image objects",
            "instructions": "Draw a bounding box around each visible vehicle.",
            "task_type": "labeling",
            "reward_amount": "0.250000",
        },
    )
    assert created.status_code == 201
    task = created.json()
    assert task["project_id"] == project["id"]
    assert task["status"] == "draft"
    assert task["reward_amount"] == "0.250000"
    listed = client.get(f"/v1/workspace/projects/{project['id']}/tasks")
    assert listed.status_code == 200
    assert [item["id"] for item in listed.json()] == [task["id"]]


def test_invalid_task_type_is_rejected(client):
    project = create_project(client)
    response = client.post(
        f"/v1/workspace/projects/{project['id']}/tasks",
        json={
            "title": "Invalid task",
            "instructions": "This task has an invalid type.",
            "task_type": "unknown",
        },
    )
    assert response.status_code == 422


def test_unknown_project_returns_404(client):
    response = client.get("/v1/workspace/projects/missing/datasets")
    assert response.status_code == 404


def test_publish_claim_submit_and_review_flow(client):
    project = create_project(client)
    task_response = client.post(
        f"/v1/workspace/projects/{project['id']}/tasks",
        json={
            "title": "Classify images",
            "instructions": "Classify each image as indoor or outdoor.",
            "task_type": "classification",
            "reward_amount": "0.500000",
        },
    )
    assert task_response.status_code == 201
    task = task_response.json()

    published = client.post(f"/v1/workspace/tasks/{task['id']}/publish", json={})
    assert published.status_code == 200
    assert published.json()["status"] == "published"

    # Organization owners should not see their own tasks in the contributor marketplace.
    owner_marketplace = client.get("/v1/workspace/marketplace/tasks")
    assert owner_marketplace.status_code == 200
    assert all(item["id"] != task["id"] for item in owner_marketplace.json())

    contributor = User(id="test-contributor-2", pi_uid="pi-contributor-2", username="contributor2")
    app.state.switch_test_user(contributor)

    marketplace = client.get("/v1/workspace/marketplace/tasks")
    assert marketplace.status_code == 200
    assert any(item["id"] == task["id"] for item in marketplace.json())

    claimed = client.post(f"/v1/workspace/tasks/{task['id']}/claim")
    assert claimed.status_code == 201
    claim_id = claimed.json()["id"]

    duplicate_claim = client.post(f"/v1/workspace/tasks/{task['id']}/claim")
    assert duplicate_claim.status_code == 404 or duplicate_claim.status_code == 409

    submitted = client.post(
        f"/v1/workspace/claims/{claim_id}/submissions",
        json={"content": "Indoor"},
    )
    assert submitted.status_code == 201
    submission_id = submitted.json()["id"]

    app.state.switch_test_user(app.state.owner_test_user)
    review_queue = client.get(
        f"/v1/workspace/organizations/{project['organization_id']}/submissions"
    )
    assert review_queue.status_code == 200
    assert any(item["id"] == submission_id for item in review_queue.json())

    reviewed = client.post(
        f"/v1/workspace/submissions/{submission_id}/review",
        json={"decision": "approved", "review_note": "Looks correct"},
    )
    assert reviewed.status_code == 200
    assert reviewed.json()["status"] == "approved"


def test_organization_member_cannot_claim_or_view_own_org_tasks(client):
    from app.models.workspace import OrganizationMember

    project = create_project(client)
    organization_id = project["organization_id"]
    task_response = client.post(
        f"/v1/workspace/projects/{project['id']}/tasks",
        json={
            "title": "Internal labeling",
            "instructions": "Label the sample.",
            "task_type": "labeling",
        },
    )
    task = task_response.json()
    assert client.post(f"/v1/workspace/tasks/{task['id']}/publish", json={}).status_code == 200

    member = User(id="test-member-3", pi_uid="pi-member-3", username="orgmember")
    app.state.switch_test_user(member)
    db = app.state.testing_db
    db.add(OrganizationMember(organization_id=organization_id, user_id=member.id, role="member"))
    db.commit()

    marketplace = client.get("/v1/workspace/marketplace/tasks")
    assert marketplace.status_code == 200
    assert all(item["id"] != task["id"] for item in marketplace.json())
    claim = client.post(f"/v1/workspace/tasks/{task['id']}/claim")
    assert claim.status_code == 403


def test_rejected_claim_allows_a_new_contributor_to_claim(client):
    project = create_project(client)
    task_response = client.post(
        f"/v1/workspace/projects/{project['id']}/tasks",
        json={
            "title": "Reviewable task",
            "instructions": "Classify the item.",
            "task_type": "classification",
        },
    )
    task = task_response.json()
    assert client.post(f"/v1/workspace/tasks/{task['id']}/publish", json={}).status_code == 200

    contributor_one = User(id="test-contributor-4", pi_uid="pi-contributor-4", username="contributor4")
    app.state.switch_test_user(contributor_one)
    first_claim = client.post(f"/v1/workspace/tasks/{task['id']}/claim")
    assert first_claim.status_code == 201
    submission = client.post(
        f"/v1/workspace/claims/{first_claim.json()['id']}/submissions",
        json={"content": "First attempt"},
    )
    assert submission.status_code == 201

    app.state.switch_test_user(app.state.owner_test_user)
    rejected = client.post(
        f"/v1/workspace/submissions/{submission.json()['id']}/review",
        json={"decision": "rejected", "review_note": "Please correct the labels"},
    )
    assert rejected.status_code == 200

    contributor_two = User(id="test-contributor-5", pi_uid="pi-contributor-5", username="contributor5")
    app.state.switch_test_user(contributor_two)
    second_claim = client.post(f"/v1/workspace/tasks/{task['id']}/claim")
    assert second_claim.status_code == 201
    assert second_claim.json()["id"] != first_claim.json()["id"]


def test_reviewer_role_can_view_and_review_submissions_but_not_manage_projects(client):
    from app.models.workspace import OrganizationMember

    project = create_project(client)
    organization_id = project["organization_id"]
    task_response = client.post(
        f"/v1/workspace/projects/{project['id']}/tasks",
        json={
            "title": "Reviewer permission task",
            "instructions": "Classify the submitted sample accurately.",
            "task_type": "classification",
        },
    )
    task = task_response.json()
    assert client.post(f"/v1/workspace/tasks/{task['id']}/publish", json={}).status_code == 200

    contributor = User(id="review-test-contributor", pi_uid="pi-review-contributor", username="pioneer")
    app.state.switch_test_user(contributor)
    claim = client.post(f"/v1/workspace/tasks/{task['id']}/claim")
    assert claim.status_code == 201
    submitted = client.post(
        f"/v1/workspace/claims/{claim.json()['id']}/submissions",
        json={"content": "Correct classification"},
    )
    assert submitted.status_code == 201

    reviewer = User(id="review-test-user", pi_uid="pi-review-user", username="reviewer")
    app.state.switch_test_user(reviewer)
    db = app.state.testing_db
    db.add(OrganizationMember(organization_id=organization_id, user_id=reviewer.id, role="reviewer"))
    db.commit()

    queue = client.get(f"/v1/workspace/organizations/{organization_id}/submissions")
    assert queue.status_code == 200
    assert any(item["id"] == submitted.json()["id"] for item in queue.json())

    denied_project_create = client.post(
        f"/v1/workspace/organizations/{organization_id}/projects",
        json={"name": "Should be denied"},
    )
    assert denied_project_create.status_code == 403

    reviewed = client.post(
        f"/v1/workspace/submissions/{submitted.json()['id']}/review",
        json={"decision": "approved", "review_note": "Reviewed"},
    )
    assert reviewed.status_code == 200
    assert reviewed.json()["status"] == "approved"


def test_pioneer_can_view_only_own_submissions(client):
    project = create_project(client)
    task_response = client.post(
        f"/v1/workspace/projects/{project['id']}/tasks",
        json={
            "title": "Pioneer history task",
            "instructions": "Provide a short classification result.",
            "task_type": "classification",
        },
    )
    task = task_response.json()
    assert client.post(f"/v1/workspace/tasks/{task['id']}/publish", json={}).status_code == 200

    contributor = User(id="history-contributor", pi_uid="pi-history-contributor", username="historypioneer")
    app.state.switch_test_user(contributor)
    claim = client.post(f"/v1/workspace/tasks/{task['id']}/claim")
    assert claim.status_code == 201
    submitted = client.post(
        f"/v1/workspace/claims/{claim.json()['id']}/submissions",
        json={"content": "My own work"},
    )
    assert submitted.status_code == 201

    mine = client.get("/v1/workspace/me/submissions")
    assert mine.status_code == 200
    assert [item["id"] for item in mine.json()] == [submitted.json()["id"]]
