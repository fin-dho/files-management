from rest_framework import viewsets
from django.contrib.auth import get_user_model

from api.serializers import UserSerializer
from api.permissions import IsStaffOrHasModelPermission

User = get_user_model()


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing users.
    Requires staff privileges or user permissions.
    
    Provides list and retrieve endpoints for users.
    """
    queryset = User.objects.select_related('organization').all()
    serializer_class = UserSerializer
    permission_classes = [IsStaffOrHasModelPermission]
    
    def get_queryset(self):
        """
        Get users with optional filtering by organization.
        
        Query Parameters:
            organization: Filter by organization ID
            
        Returns:
            QuerySet: Users ordered by username
        """
        queryset = User.objects.select_related('organization')
        
        org_id = self.request.query_params.get('organization')
        if org_id:
            queryset = queryset.filter(organization_id=org_id)
        
        return queryset.order_by('username')
