import pytest
from rest_framework.test import APIClient
from users.models import User
from projects.models import Project, ProjectMember


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user():
    return User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='testpass123'
    )


@pytest.fixture
def admin():
    return User.objects.create_user(
        username='admin',
        email='admin@example.com',
        password='adminpass123',
        role='admin'
    )


@pytest.fixture
def authenticated_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def admin_client(api_client, admin):
    api_client.force_authenticate(user=admin)
    return api_client


@pytest.fixture
def project(user):
    project = Project.objects.create(
        name='Test Project',
        description='Test Description',
        owner=user
    )
    ProjectMember.objects.create(
        project=project,
        user=user,
        role='admin'
    )
    return project