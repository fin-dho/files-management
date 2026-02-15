from django.db import models
from django.conf import settings
import hashlib
import os
from datetime import datetime


def upload_to_path(instance, filename):
    """
    Generate unique upload path for file storage.
    
    Creates a path with timestamp and hash to prevent filename duplications.
    
    Args:
        instance: The File model instance
        filename: Original filename from upload
        
    Returns:
        str: Path in format 'uploads/YYYY/MM/DD/HHMMSS_hash.ext'
    """
    ext = os.path.splitext(filename)[1]
    timestamp = datetime.now().strftime('%Y/%m/%d/%H%M%S')
    unique_str = f"{filename}{timestamp}"
    file_hash = hashlib.md5(unique_str.encode()).hexdigest()[:8]
    return f'uploads/{timestamp}_{file_hash}{ext}'


class File(models.Model):
    """
    Model representing an uploaded file within an organization.
    Each file is associated with an organization and the user who uploaded it.

    Attributes:
        name (str): Name of the file.
        original_filename (str): Original filename as uploaded.
        file (FileField): The actual file stored.
        file_size (int): Size of the file in bytes.
        content_type (str): MIME type of the file.
        organization (ForeignKey): Organization the file belongs to.
        uploaded_by (ForeignKey): User who uploaded the file.
        created_at (DateTime): Timestamp when the file was created.
        updated_at (DateTime): Timestamp when the file was last updated.
    """
    name = models.CharField(max_length=255)
    original_filename = models.CharField(max_length=255, default='unknown')
    file = models.FileField(upload_to=upload_to_path)
    file_size = models.BigIntegerField()
    content_type = models.CharField(max_length=100)
    organization = models.ForeignKey(
        'Organization',
        on_delete=models.CASCADE,
        related_name='files'
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='uploaded_files'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'core_file'
        ordering = ['-created_at']
        permissions = [
            ('upload', 'Can upload files'),
            ('download', 'Can download files'),
        ]
        indexes = [
            models.Index(fields=['organization']),
            models.Index(fields=['uploaded_by']),
            models.Index(fields=['-created_at']),
            models.Index(fields=['name']),
        ]

    def __str__(self):
        return f"{self.name} ({self.organization})"
