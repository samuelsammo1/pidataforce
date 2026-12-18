"""Tests for organization and project workspace endpoints."""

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
        try:
            yield db
        finally:
            pass

    def override_current_user():
        return user

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_current_user

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    db.close()
    Base.metadata.drop_all(bind=engine)


def test_create_and_list_organization(client):
    response = client.post(
        "/v1/workspace/organizations",
        json={
            "name": "Acme AI",
            "slug": "acme-ai",
            "description": "AI data operations",
        },
    )
    assert response.status_code == 201
    organization = response.json()
    assert organization["name"] == "Acme AI"
    assert organization["slug"] == "acme-ai"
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
    organization_response = client.post(
        "/v1/workspace/organizations",
        json={"name": "Acme AI", "slug": "acme-ai"},
    )
    organization_id = organization_response.json()["id"]

    created = client.post(
        f"/v1/workspace/organizations/{organization_id}/projects",
        json={"name": "Image Quality", "description": "Label image quality"},
    )
    assert created.status_code == 201
    project = created.json()
    assert project["organization_id"] == organization_id
    assert project["status"] == "draft"

    listed = client.get(f"/v1/workspace/organizations/{organization_id}/projects")
    assert listed.status_code == 200
    assert [item["id"] for item in listed.json()] == [project["id"]]


def test_non_member_cannot_access_organization_projects(client):
    response = client.get("/v1/workspace/organizations/not-a-real-org/projects")
    assert response.status_code == 404


def test_invalid_organization_slug_is_rejected(client):
    response = client.post(
        "/v1/workspace/organizations",
        json={"name": "Bad Slug", "slug": "Not Allowed"},
    )
    assert response.status_code == 422
