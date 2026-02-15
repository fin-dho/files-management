from rest_framework import serializers
from core.models import DownloadRecord


class DownloadRecordSerializer(serializers.ModelSerializer):
    """
    Serializer for DownloadRecord with user and file details.
    """
    user_username = serializers.CharField(source='user.username', read_only=True)
    file_name = serializers.CharField(source='file.name', read_only=True)
    
    class Meta:
        model = DownloadRecord
        fields = ['id', 'user', 'user_username', 'file', 'file_name', 'downloaded_at', 'ip_address']
        read_only_fields = ['id', 'downloaded_at']
