from rest_framework import serializers
from core.models import Organization


class OrganizationSerializer(serializers.ModelSerializer):
    """
    Serializer for Organization model with statistics.
    
    Includes total downloads across all files and counts of users/files.
    """
    total_downloads = serializers.IntegerField(read_only=True)
    file_count = serializers.SerializerMethodField()
    user_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Organization
        fields = ['id', 'name', 'description', 'total_downloads', 'file_count', 'user_count', 'created_at']
    
    def get_file_count(self, obj):
        """
        Get total number of files in organization.
        """
        return obj.files.count()
    
    def get_user_count(self, obj):
        """
        Get total number of users in organization.
        """
        return obj.users.count()
