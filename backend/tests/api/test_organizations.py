import pytest
from django.urls import reverse
from django.contrib.auth.models import Permission
from core.models import DownloadRecord


@pytest.mark.django_db
class TestOrganizationAPI:
    """Test organization listing and statistics."""
    
    def test_list_organizations(self, api_client, user_with_all_perms, organization):
        view_org_perm = Permission.objects.get(codename='view_organization')
        user_with_all_perms.user_permissions.add(view_org_perm)
        
        api_client.force_authenticate(user=user_with_all_perms)
        url = reverse('organization-list')
        response = api_client.get(url)
        assert response.status_code == 200
        assert len(response.data['results']) >= 1

    def test_organization_download_count(self, api_client, user_with_all_perms, sample_file):
        view_org_perm = Permission.objects.get(codename='view_organization')
        user_with_all_perms.user_permissions.add(view_org_perm)
        
        DownloadRecord.objects.create(user=user_with_all_perms, file=sample_file)
        DownloadRecord.objects.create(user=user_with_all_perms, file=sample_file)
        
        api_client.force_authenticate(user=user_with_all_perms)
        url = reverse('organization-list')
        response = api_client.get(url)
        
        assert response.status_code == 200
        org_data = response.data['results'][0]
        assert org_data['total_downloads'] == 2
