import pytest
from io import BytesIO
from django.urls import reverse
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from core.models import DownloadRecord, File

User = get_user_model()


@pytest.mark.django_db
class TestFileUpload:
    """Test file upload functionality and permissions."""
    
    def test_upload_file_success(self, api_client, user_with_all_perms):
        api_client.force_authenticate(user=user_with_all_perms)
        
        file_content = b'Test file content for upload'
        file = SimpleUploadedFile('upload_test.txt', file_content, content_type='text/plain')
        
        url = reverse('file-list')
        data = {'file': file, 'name': 'My Test File'}
        response = api_client.post(url, data, format='multipart')
        
        assert response.status_code == 201
        assert response.data['name'] == 'My Test File'
        assert response.data['organization'] == user_with_all_perms.organization.id

    def test_upload_without_permission(self, api_client, user_without_upload):
        api_client.force_authenticate(user=user_without_upload)
        
        file_content = b'Test file content'
        file = SimpleUploadedFile('test.txt', file_content, content_type='text/plain')
        
        url = reverse('file-list')
        data = {'file': file}
        response = api_client.post(url, data, format='multipart')
        
        assert response.status_code == 403

    def test_upload_without_organization(self, api_client):
        user = User.objects.create_user(
            username='noorg',
            email='noorg@example.com',
            password='testpass123',
            organization=None
        )
        upload_perm = Permission.objects.filter(codename='upload', content_type__model='file').first()
        user.user_permissions.add(upload_perm)
        
        api_client.force_authenticate(user=user)
        
        file_content = b'Test file'
        file = SimpleUploadedFile('test.txt', file_content, content_type='text/plain')
        
        url = reverse('file-list')
        data = {'file': file}
        response = api_client.post(url, data, format='multipart')
        
        assert response.status_code == 400


@pytest.mark.django_db
class TestFileList:
    """Test file listing and statistics."""
    
    def test_list_files(self, api_client, user_with_all_perms, sample_file):
        api_client.force_authenticate(user=user_with_all_perms)
        url = reverse('file-list')
        response = api_client.get(url)
        
        assert response.status_code == 200
        assert len(response.data['results']) >= 1

    def test_file_download_count(self, api_client, user_with_all_perms, sample_file):
        DownloadRecord.objects.create(user=user_with_all_perms, file=sample_file)
        DownloadRecord.objects.create(user=user_with_all_perms, file=sample_file)
        
        api_client.force_authenticate(user=user_with_all_perms)
        url = reverse('file-list')
        response = api_client.get(url)
        
        assert response.status_code == 200
        file_data = response.data['results'][0]
        assert file_data['download_count'] == 2


@pytest.mark.django_db
class TestFileDownload:
    """Test file download functionality and permissions."""
    
    def test_download_file(self, api_client, user_with_all_perms, sample_file):
        api_client.force_authenticate(user=user_with_all_perms)
        url = reverse('file-download', kwargs={'pk': sample_file.id})
        response = api_client.get(url)
        
        assert response.status_code == 200
        assert response['Content-Disposition'] == f'attachment; filename="{sample_file.name}"'
        
        assert DownloadRecord.objects.filter(user=user_with_all_perms, file=sample_file).exists()

    def test_download_without_permission(self, api_client, sample_file):
        user = User.objects.create_user(
            username='noperm',
            email='noperm@example.com',
            password='testpass123',
            organization=sample_file.organization
        )
        api_client.force_authenticate(user=user)
        
        url = reverse('file-download', kwargs={'pk': sample_file.id})
        response = api_client.get(url)
        
        assert response.status_code == 403


@pytest.mark.django_db
class TestFileDownloads:
    """Test listing downloads for a specific file."""
    
    def test_list_file_downloads(self, api_client, user_with_all_perms, sample_file):
        """Test listing all downloads for a file."""
        # Create some download records
        user2 = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='testpass123',
            organization=sample_file.organization
        )
        
        DownloadRecord.objects.create(user=user_with_all_perms, file=sample_file, ip_address='127.0.0.1')
        DownloadRecord.objects.create(user=user2, file=sample_file, ip_address='127.0.0.2')
        DownloadRecord.objects.create(user=user_with_all_perms, file=sample_file, ip_address='127.0.0.1')
        
        api_client.force_authenticate(user=user_with_all_perms)
        url = reverse('file-downloads', kwargs={'pk': sample_file.id})
        response = api_client.get(url)
        
        assert response.status_code == 200
        assert len(response.data['results']) == 3
        
        # Verify download records are ordered by most recent first
        downloads = response.data['results']
        assert downloads[0]['user_username'] == 'testuser'
        assert downloads[1]['user_username'] == 'user2'
        
    def test_list_file_downloads_without_permission(self, api_client, sample_file):
        """Test that users without permission cannot list downloads."""
        user = User.objects.create_user(
            username='noperm',
            email='noperm@example.com',
            password='testpass123',
            organization=sample_file.organization
        )
        api_client.force_authenticate(user=user)
        
        url = reverse('file-downloads', kwargs={'pk': sample_file.id})
        response = api_client.get(url)
        
        assert response.status_code == 403


@pytest.mark.django_db
class TestStaffFileAccess:
    """Test that staff users have automatic access to file operations."""
    
    def test_staff_can_upload_without_permission(self, api_client, organization):
        """Staff users can upload files without upload permission."""
        staff_user = User.objects.create_user(
            username='staffuser',
            email='staff@example.com',
            password='testpass123',
            organization=organization,
            is_staff=True
        )
        
        api_client.force_authenticate(user=staff_user)
        url = reverse('file-list')
        
        file_content = b'Test file content'
        file = BytesIO(file_content)
        file.name = 'test.txt'
        
        data = {
            'name': 'Test File',
            'file': file
        }
        response = api_client.post(url, data, format='multipart')
        
        assert response.status_code == 201
    
    def test_staff_can_download_without_permission(self, api_client, organization, user_with_all_perms):
        """Staff users can download files without download permission."""
        staff_user = User.objects.create_user(
            username='staffuser',
            email='staff@example.com',
            password='testpass123',
            organization=organization,
            is_staff=True
        )
        
        # Create a file
        file_content = b'Test file content'
        from django.core.files.uploadedfile import SimpleUploadedFile
        uploaded_file = SimpleUploadedFile('test.txt', file_content, content_type='text/plain')
        
        sample_file = File.objects.create(
            name='test.txt',
            original_filename='test.txt',
            file=uploaded_file,
            file_size=len(file_content),
            content_type='text/plain',
            organization=organization,
            uploaded_by=user_with_all_perms
        )
        
        api_client.force_authenticate(user=staff_user)
        url = reverse('file-download', kwargs={'pk': sample_file.id})
        response = api_client.get(url)
        
        assert response.status_code == 200
    
    def test_staff_can_list_files_without_permission(self, api_client, organization):
        """Staff users can list files without view permission."""
        staff_user = User.objects.create_user(
            username='staffuser',
            email='staff@example.com',
            password='testpass123',
            organization=organization,
            is_staff=True
        )
        
        api_client.force_authenticate(user=staff_user)
        url = reverse('file-list')
        response = api_client.get(url)
        
        assert response.status_code == 200
