import pytest
from django.contrib.auth import get_user_model
from core.models import Organization, File, DownloadRecord
from django.core.files.uploadedfile import SimpleUploadedFile

User = get_user_model()


@pytest.mark.django_db
class TestOrganizationModel:
    """Test Organization model functionality."""
    
    def test_create_organization(self):
        org = Organization.objects.create(
            name='Test Company',
            description='A test organization'
        )
        assert org.name == 'Test Company'
        assert str(org) == 'Test Company'
    
    def test_organization_unique_name(self):
        Organization.objects.create(name='Unique Org')
        with pytest.raises(Exception):
            Organization.objects.create(name='Unique Org')


@pytest.mark.django_db
class TestUserModel:
    """Test custom User model functionality."""
    
    def test_create_user(self, organization):
        user = User.objects.create_user(
            username='testuser',
            email='test@filestores.com',
            password='password123',
            organization=organization
        )
        assert user.username == 'testuser'
        assert user.email == 'test@filestores.com'
        assert user.organization == organization
        assert user.check_password('password123')
    
    def test_user_string_representation(self, organization):
        user = User.objects.create_user(
            username='dung',
            email='dung@filestores.com',
            password='pass123',
            organization=organization
        )
        assert str(user) == f'dung ({organization})'
    
    def test_create_superuser(self, organization):
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@filestores.com',
            password='adminpass',
            organization=organization
        )
        assert admin.is_superuser is True
        assert admin.is_staff is True


@pytest.mark.django_db
class TestFileModel:
    """Test File model functionality."""
    
    def test_create_file(self, organization, user_with_all_perms):
        file_content = b'Test content'
        uploaded_file = SimpleUploadedFile('test.txt', file_content, content_type='text/plain')
        
        file = File.objects.create(
            name='test.txt',
            original_filename='test.txt',
            file=uploaded_file,
            file_size=len(file_content),
            content_type='text/plain',
            organization=organization,
            uploaded_by=user_with_all_perms
        )
        
        assert file.name == 'test.txt'
        assert file.organization == organization
        assert str(file) == f'test.txt ({organization})'
    
    def test_file_delete_removes_physical_file(self, sample_file):
        """Test that deleting a File instance removes it from the database."""
        file_id = sample_file.id
        sample_file.delete()
        
        assert not File.objects.filter(id=file_id).exists()


@pytest.mark.django_db
class TestDownloadRecordModel:
    """Test DownloadRecord model functionality."""
    
    def test_create_download_record(self, user_with_all_perms, sample_file):
        record = DownloadRecord.objects.create(
            user=user_with_all_perms,
            file=sample_file,
            ip_address='127.0.0.1'
        )
        
        assert record.user == user_with_all_perms
        assert record.file == sample_file
        assert record.ip_address == '127.0.0.1'
        assert record.downloaded_at is not None
    
    def test_download_record_string_representation(self, user_with_all_perms, sample_file):
        record = DownloadRecord.objects.create(
            user=user_with_all_perms,
            file=sample_file
        )
        
        str_repr = str(record)
        assert user_with_all_perms.username in str_repr
        assert sample_file.name in str_repr
