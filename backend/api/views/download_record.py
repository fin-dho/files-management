from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from core.models import DownloadRecord
from api.serializers import DownloadRecordSerializer


class DownloadRecordViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for viewing DownloadRecord entries.
    
    Permissions:
    - Staff users or users with view_downloadrecord permission can view all records
    - Regular users can only see their own downloads
    """
    queryset = DownloadRecord.objects.all()
    serializer_class = DownloadRecordSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        Get download records with optional filtering.
        
        Query Parameters:
            user: Filter by user ID (staff/permitted users only)
            file: Filter by file ID
            
        Returns:
            QuerySet: Download records ordered by most recent first
        """
        queryset = DownloadRecord.objects.select_related('user', 'file')
        
        can_view_all = (
            self.request.user.is_staff or 
            self.request.user.has_perm('core.view_downloadrecord')
        )
        
        if not can_view_all:
            queryset = queryset.filter(user=self.request.user)
        else:
            user_id = self.request.query_params.get('user')
            if user_id:
                queryset = queryset.filter(user_id=user_id)
        
        file_id = self.request.query_params.get('file')
        if file_id:
            queryset = queryset.filter(file_id=file_id)
        
        return queryset.order_by('-downloaded_at')
    
    @action(detail=False, methods=['get'])
    def my_downloads(self, request):
        """
        Get downloads for the authenticated user.
        
        Returns:
            Response: Paginated list of user's download records
        """
        downloads = self.get_queryset().filter(user=request.user)
        page = self.paginate_queryset(downloads)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(downloads, many=True)
        return Response(serializer.data)
