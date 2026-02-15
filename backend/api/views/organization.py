from rest_framework import viewsets
from django.db.models import Count

from core.models import Organization
from api.serializers import OrganizationSerializer
from api.permissions import IsStaffOrHasModelPermission


class OrganizationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing Organization entries with statistics.
    Requires staff privileges or organization permissions.
    """
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer
    permission_classes = [IsStaffOrHasModelPermission]
    
    def get_queryset(self):
        """
        Get organizations with total download counts.
        
        Returns:
            QuerySet: Organizations with total_downloads count
        """
        return Organization.objects.annotate(
            total_downloads=Count('files__downloads')
        ).order_by('name')
