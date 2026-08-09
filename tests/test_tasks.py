import pytest
from django.urls import reverse
from tasks.models import Task
from users.models import User


@pytest.mark.django_db
class TestTaskCreation:
    def test_create_task_as_project_member(self, authenticated_client, project):
        url = reverse('task-list')
        data = {
            'title': 'New Task',
            'project': project.id,
            'priority': 'high'
        }
        response = authenticated_client.post(url, data)
        assert response.status_code == 201
        assert Task.objects.filter(title='New Task').exists()

    def test_create_task_as_non_member(self, api_client, project):
        outsider = User.objects.create_user(
            username='outsider',
            password='testpass123'
        )
        api_client.force_authenticate(user=outsider)
        url = reverse('task-list')
        data = {
            'title': 'Unauthorized Task',
            'project': project.id,
            'priority': 'high'
        }
        response = api_client.post(url, data)
        assert response.status_code in [400, 403]

    def test_change_status_invalid_transition(self, authenticated_client, project):
        task = Task.objects.create(
            title='Test Task',
            project=project,
            status='done'
        )
        url = reverse('task-change-status', args=[task.id])
        response = authenticated_client.post(url, {'status': 'in_progress'})
        assert response.status_code == 400

    def test_assign_task_to_non_member(self, authenticated_client, project):
        task = Task.objects.create(
            title='Test Task',
            project=project
        )
        outsider = User.objects.create_user(
            username='outsider2',
            password='testpass123'
        )
        url = reverse('task-assign', args=[task.id])
        response = authenticated_client.post(url, {'user_id': outsider.id})
        assert response.status_code == 400