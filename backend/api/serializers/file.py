from rest_framework import serializers
from django.conf import settings
from core.models import File


class FileSerializer(serializers.ModelSerializer):
    """
    Serializer for File model with download count and file URL.
    """
    download_count = serializers.IntegerField(read_only=True, default=0)
    uploaded_by_username = serializers.CharField(source='uploaded_by.username', read_only=True)
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = File
        fields = [
            'id', 'name', 'original_filename', 'file', 'file_url', 'file_size', 'content_type',
            'organization', 'organization_name', 'uploaded_by', 'uploaded_by_username',
            'download_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'original_filename', 'file_size', 'content_type', 'organization', 'uploaded_by', 'created_at', 'updated_at']
    
    def get_file_url(self, obj):
        """
        Generate full download URL for the file.

        Args:
            obj: File instance

        Returns:
            str: Full URL to download the file
        """
        request = self.context.get('request')
        if request and obj.file:
            return request.build_absolute_uri(f'/api/files/{obj.id}/download/')
        return None


class FileUploadSerializer(serializers.ModelSerializer):
    """
    Serializer for file upload with validation.
    
    Handles file size validation and auto-populates metadata fields.
    """
    class Meta:
        model = File
        fields = ['file', 'name']
    
    def validate_file(self, value):
        """
        Validate uploaded file size against configured maximum.
        
        Args:
            value: The uploaded file
            
        Returns:
            The validated file

        Raises:
            serializers.ValidationError: If file size exceeds maximum allowed size
        """
        max_size = settings.MAX_FILE_SIZE
        if value.size > max_size:
            raise serializers.ValidationError(
                f"File size exceeds maximum allowed size of {max_size / (1024*1024):.2f} MB"
            )
        return value
    
    def create(self, validated_data):
        """
        Create File with auto-populated metadata.
        
        Args:
            validated_data: Validated form data
            
        Returns:
            Created File instance
        """
        request = self.context.get('request')
        file_obj = validated_data['file']
        
        validated_data['file_size'] = file_obj.size
        validated_data['content_type'] = file_obj.content_type
        validated_data['organization'] = request.user.organization
        validated_data['uploaded_by'] = request.user
        validated_data['original_filename'] = file_obj.name
        
        if 'name' not in validated_data or not validated_data['name']:
            validated_data['name'] = file_obj.name
        
        return super().create(validated_data)
