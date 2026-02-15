import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from core.models import DownloadRecord

User = get_user_model()


@pytest.mark.django_db
class TestDownloadRecords:
    """Test download record tracking and filtering."""
    
    def test_list_all_downloads(self, api_client, user_with_all_perms, sample_file):
        """Regular users can only see their own downloads."""
        DownloadRecord.objects.create(user=user_with_all_perms, file=sample_file)
        api_client.force_authenticate(user=user_with_all_perms)
        url = reverse('download-list')
        response = api_client.get(url)
        
        assert response.status_code == 200
        # Regular user should only see their own download
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['user'] == user_with_all_perms.id

    def test_filter_downloads_by_user(self, api_client, user_with_all_perms, other_org_user, sample_file):
        """Staff or users with view_downloadrecord permission can filter by user."""
        view_perm = Permission.objects.get(codename='view_downloadrecord')
        user_with_all_perms.user_permissions.add(view_perm)
        
        DownloadRecord.objects.create(user=user_with_all_perms, file=sample_file)
        DownloadRecord.objects.create(user=other_org_user, file=sample_file)
        
        api_client.force_authenticate(user=user_with_all_perms)
        url = f"{reverse('download-list')}?user={user_with_all_perms.id}"
        response = api_client.get(url)
        
        assert response.status_code == 200
        assert all(d['user'] == user_with_all_perms.id for d in response.data['results'])

    def test_filter_downloads_by_file(self, api_client, user_with_all_perms, sample_file):
        """Users can filter their own downloads by file."""
        DownloadRecord.objects.create(user=user_with_all_perms, file=sample_file)
        
        api_client.force_authenticate(user=user_with_all_perms)
        url = f"{reverse('download-list')}?file={sample_file.id}"
        response = api_client.get(url)
        
        assert response.status_code == 200
        assert all(d['file'] == sample_file.id for d in response.data['results'])

    def test_my_downloads(self, api_client, user_with_all_perms, other_org_user, sample_file):
        """Users can view their own downloads via my_downloads endpoint."""
        DownloadRecord.objects.create(user=user_with_all_perms, file=sample_file)
        DownloadRecord.objects.create(user=other_org_user, file=sample_file)
        
        api_client.force_authenticate(user=user_with_all_perms)
        url = reverse('download-my-downloads')
        response = api_client.get(url)
        
        assert response.status_code == 200
        assert all(d['user'] == user_with_all_perms.id for d in response.data['results'])
    
    def test_regular_user_cannot_see_others_downloads(self, api_client, user_with_all_perms, other_org_user, sample_file):
        """Regular users without permission cannot see other users' downloads."""
        # Create downloads for different users
        DownloadRecord.objects.create(user=user_with_all_perms, file=sample_file)
        DownloadRecord.objects.create(user=other_org_user, file=sample_file)
        
        api_client.force_authenticate(user=user_with_all_perms)
        url = reverse('download-list')
        response = api_client.get(url)
        
        assert response.status_code == 200
        # Should only see their own download
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['user'] == user_with_all_perms.id
    
    def test_staff_can_see_all_downloads(self, api_client, organization, sample_file, user_with_all_perms, other_org_user):
        """Staff users can see all downloads."""
        staff_user = User.objects.create_user(
            username='staffuser',
            email='staff@example.com',
            password='testpass123',
            organization=organization,
            is_staff=True
        )
        
        DownloadRecord.objects.create(user=user_with_all_perms, file=sample_file)
        DownloadRecord.objects.create(user=other_org_user, file=sample_file)
        
        api_client.force_authenticate(user=staff_user)
        url = reverse('download-list')
        response = api_client.get(url)
        
        assert response.status_code == 200
        # Staff should see all downloads
        assert len(response.data['results']) == 2
