from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    """
    Custom user manager to handle user creation with organization association.
    """
    
    def create_user(self, username, email, password=None, **extra_fields):
        """Create and return a user with email and password."""
        if not username:
            raise ValueError('Username is required')
        if not email:
            raise ValueError('Email is required')
        
        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, username, email, password=None, **extra_fields):
        """Create and return a superuser with admin privileges."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True')
        
        return self.create_user(username, email, password, **extra_fields)


class User(AbstractUser):
    """
    Extended user model with organization and file permissions.
    
    Each user belongs to an organization and can be granted permissions
    to upload, download, and view files.
    """
    organization = models.ForeignKey(
        'Organization',
        on_delete=models.CASCADE,
        related_name='users',
        null=True,
        blank=True
    )
    email = models.EmailField(unique=True)
    
    objects = UserManager()

    class Meta:
        db_table = 'core_user'
        ordering = ['username']
        indexes = [
            models.Index(fields=['username']),
            models.Index(fields=['organization']),
        ]

    def __str__(self):
        return f"{self.username} ({self.organization})"
