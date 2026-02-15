from django.db import models


class Organization(models.Model):
    """
    Organization Model

    Attributes:
        name (str): Name of the organization.
        description (str): Description of the organization.
        created_at (DateTime): Timestamp when the organization was created.
        updated_at (DateTime): Timestamp when the organization was last updated.
    """
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'core_organization'
        ordering = ['name']
        indexes = [
            models.Index(fields=['name']),
        ]

    def __str__(self):
        return self.name
