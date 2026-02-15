from django.db import models
from django.conf import settings


class DownloadRecord(models.Model):
    """
    Records each file download by a user with timestamp and IP address.

    Attributes:
        user (ForeignKey): The user who downloaded the file.
        file (ForeignKey): The file that was downloaded.
        downloaded_at (DateTime): Timestamp of when the download occurred.
        ip_address (GenericIPAddress): IP address from which the file was downloaded.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='downloads'
    )
    file = models.ForeignKey(
        'File',
        on_delete=models.CASCADE,
        related_name='downloads'
    )
    downloaded_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        db_table = 'core_download_record'
        ordering = ['-downloaded_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['file']),
            models.Index(fields=['-downloaded_at']),
            models.Index(fields=['user', 'file']),
        ]

    def __str__(self):
        return f"{self.user.username} downloaded {self.file.name} at {self.downloaded_at}"
