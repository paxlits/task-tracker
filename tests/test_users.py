import pytest
from django.urls import reverse
from users.models import User


@pytest.mark.django_db
class TestUserRegistration:
    def test_register_success(self, api_client):
        url = reverse('user-list')
        data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'testpass123',
            'password_confirm': 'testpass123'
        }
        response = api_client.post(url, data)
        assert response.status_code == 201
        assert User.objects.filter(username='newuser').exists()

    def test_register_password_mismatch(self, api_client):
        url = reverse('user-list')
        data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'testpass123',
            'password_confirm': 'wrongpass'
        }
        response = api_client.post(url, data)
        assert response.status_code == 400

    def test_get_profile_unauthorized(self, api_client):
        url = reverse('user-me')
        response = api_client.get(url)
        assert response.status_code == 401

    def test_get_profile_authorized(self, authenticated_client):
        url = reverse('user-me')
        response = authenticated_client.get(url)
        assert response.status_code == 200
        assert response.data['username'] == 'testuser'