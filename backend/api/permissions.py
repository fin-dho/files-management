from rest_framework import permissions
from django.conf import settings


class IsStaffOrHasModelPermission(permissions.BasePermission):
    """
    Permission class that allows access if user is staff OR has specific model permissions.
    Staff users have automatic access to all operations.

    For organizations: checks add_organization, change_organization, view_organization
    For users: checks add_user, change_user, view_user
    For files: checks upload, download, view_file
    For download records: checks view_downloadrecord
    """
    
    def has_permission(self, request, view):
        """
        Check if user is staff or has required permissions.
        
        Args:
            request: The HTTP request
            view: The view being accessed
            
        Returns:
            bool: True if user is staff or has required permission
        """
        if not request.user or not request.user.is_authenticated:
            return False
        
        if request.user.is_staff:
            return True
        
        model_name = getattr(view, 'queryset', None)
        if model_name is not None:
            model_name = model_name.model._meta.model_name
        else:
            return False
        
        if view.action == 'create':
            perm = f'core.add_{model_name}'
        elif view.action in ['update', 'partial_update']:
            perm = f'core.change_{model_name}'
        elif view.action == 'destroy':
            perm = f'core.delete_{model_name}'
        elif view.action in ['list', 'retrieve']:
            perm = f'core.view_{model_name}'
        else:
            return False
        
        return request.user.has_perm(perm)


class HasFilePermission(permissions.BasePermission):
    """
    Permission class to check Django permissions for file operations.
    
    Validates that authenticated users have the appropriate permission
    for the requested action (upload, download, or view files).
    """
    
    def has_permission(self, request, view):
        """
        Check if user has permission for the requested action.
        
        Args:
            request: The HTTP request
            view: The view being accessed
            
        Returns:
            bool: True if user has required permission, False otherwise
        """
        if not request.user or not request.user.is_authenticated:
            return False
        
        if request.user.is_staff:
            return True
        
        if view.action == 'create' or view.action == 'upload':
            return request.user.has_perm('core.upload')
        elif view.action in ['download', 'downloads']:
            return request.user.has_perm('core.download')
        elif view.action in ['list', 'retrieve']:
            return request.user.has_perm('core.view_file')
        
        return True


class CanAccessFile(permissions.BasePermission):
    """
    Object-level permission to check if user can access a specific file.
    """
    
    def has_object_permission(self, request, _view, obj):
        """
        Check if user can access a specific file.
        
        Args:
            request: The HTTP request
            _view: The view being accessed
            obj: The File object
            
        Returns:
            bool: True if user can access the file, False otherwise
        """
        if request.user.is_superuser:
            return True
        
        if settings.ALLOW_CROSS_ORG_ACCESS:
            return True
        
        return obj.organization == request.user.organization
