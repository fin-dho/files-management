from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from django.http import FileResponse, Http404
from django.conf import settings

from core.models import File, DownloadRecord
from api.serializers import FileSerializer, FileUploadSerializer, DownloadRecordSerializer
from api.permissions import HasFilePermission, CanAccessFile
from core.services.file_service import FileService


class FileViewSet(viewsets.ModelViewSet):
    """
    API endpoints for file operations (list, upload, download, delete).
    """
    queryset = File.objects.all()
    serializer_class = FileSerializer
    permission_classes = [IsAuthenticated, HasFilePermission]
    
    def get_queryset(self):
        """
        Return files with download counts, filtered by organization if needed.
        
        Returns:
            QuerySet: Files with annotated download counts
        """
        queryset = File.objects.select_related(
            'organization', 'uploaded_by'
        ).annotate(
            download_count=Count('downloads')
        )
        
        if not settings.ALLOW_CROSS_ORG_ACCESS and not self.request.user.is_superuser:
            queryset = queryset.filter(organization=self.request.user.organization)
        
        return queryset.order_by('-created_at')
    
    def get_serializer_class(self):
        """
        Use FileUploadSerializer for create, FileSerializer for everything else.
        """
        if self.action == 'create':
            return FileUploadSerializer
        return FileSerializer
    
    def create(self, request, *args, **kwargs):
        """
        Upload a file to the user's organization.
            201: File uploaded successfully with full details
            400: User not in an organization or validation error
        """
        if not request.user.organization:
            return Response(
                {'detail': 'User must belong to an organization to upload files'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        file_obj = File.objects.annotate(
            download_count=Count('downloads')
        ).get(pk=serializer.instance.pk)
        output_serializer = FileSerializer(file_obj, context={'request': request})
        
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated, HasFilePermission, CanAccessFile])
    def download(self, request, pk=None):
        """
        Download a file and record the download event.
            200: File download initiated
            404: File not found
        """
        file_obj = self.get_object()
        
        ip_address = FileService.get_client_ip(request)
        DownloadRecord.objects.create(
            user=request.user,
            file=file_obj,
            ip_address=ip_address
        )
        
        try:
            response = FileResponse(
                file_obj.file.open('rb'),
                content_type=file_obj.content_type,
                as_attachment=True,
                filename=file_obj.original_filename
            )
            return response
        except Exception as e:
            raise Http404(f"File not found: {str(e)}")

    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated, HasFilePermission, CanAccessFile], url_path='downloads')
    def downloads(self, request, pk=None):
        """
        List all downloads (user, timestamp) for a specific file.
            200: Paginated list of download records
            404: File not found
        """
        file_obj = self.get_object()
        
        downloads = DownloadRecord.objects.filter(
            file=file_obj
        ).select_related('user').order_by('-downloaded_at')
        
        page = self.paginate_queryset(downloads)
        if page is not None:
            serializer = DownloadRecordSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = DownloadRecordSerializer(downloads, many=True)
        return Response(serializer.data)

