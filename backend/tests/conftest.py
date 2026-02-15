import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from core.models import Organization, File, DownloadRecord
from rest_framework.test import APIClient
from io import BytesIO
from django.core.files.uploadedfile import SimpleUploadedFile

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def organization():
    return Organization.objects.create(name='Test Org', description='Test Organization')

@pytest.fixture
def another_organization():
    return Organization.objects.create(name='Another Org', description='Another Organization')

@pytest.fixture
def user_with_all_perms(organization):
    user = User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='testpass123',
        organization=organization
    )
    upload_perm = Permission.objects.filter(codename='upload', content_type__model='file').first()
    download_perm = Permission.objects.filter(codename='download', content_type__model='file').first()
    view_perm = Permission.objects.filter(codename='view_file', content_type__model='file').first()
    user.user_permissions.add(upload_perm, download_perm, view_perm)
    return user

@pytest.fixture
def user_without_upload(organization):
    user = User.objects.create_user(
        username='viewonly',
        email='viewonly@example.com',
        password='testpass123',
        organization=organization
    )
    download_perm = Permission.objects.filter(codename='download', content_type__model='file').first()
    view_perm = Permission.objects.filter(codename='view_file', content_type__model='file').first()
    user.user_permissions.add(download_perm, view_perm)
    return user

@pytest.fixture
def other_org_user(another_organization):
    user = User.objects.create_user(
        username='otheruser',
        email='other@example.com',
        password='testpass123',
        organization=another_organization
    )
    upload_perm = Permission.objects.filter(codename='upload', content_type__model='file').first()
    download_perm = Permission.objects.filter(codename='download', content_type__model='file').first()
    view_perm = Permission.objects.filter(codename='view_file', content_type__model='file').first()
    user.user_permissions.add(upload_perm, download_perm, view_perm)
    return user

@pytest.fixture
def sample_file(user_with_all_perms, organization):
    file_content = b'Test file content'
    file = SimpleUploadedFile('test.txt', file_content, content_type='text/plain')
    
    return File.objects.create(
        name='test.txt',
        original_filename='test.txt',
        file=file,
        file_size=len(file_content),
        content_type='text/plain',
        organization=organization,
        uploaded_by=user_with_all_perms
    )
