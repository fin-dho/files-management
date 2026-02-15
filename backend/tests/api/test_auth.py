import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
class TestAuthentication:
    """Test authentication endpoints (login/logout)."""
    
    def test_login_success(self, api_client, user_with_all_perms):
        url = reverse('login')
        data = {'username': 'testuser', 'password': 'testpass123'}
        response = api_client.post(url, data)
        assert response.status_code == 200
        assert 'detail' in response.data

    def test_login_invalid_credentials(self, api_client):
        url = reverse('login')
        data = {'username': 'testuser', 'password': 'wrongpassword'}
        response = api_client.post(url, data)
        assert response.status_code == 401

    def test_logout(self, api_client, user_with_all_perms):
        api_client.force_authenticate(user=user_with_all_perms)
        url = reverse('logout')
        response = api_client.post(url)
        assert response.status_code == 200
