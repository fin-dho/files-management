from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from core.models import Organization, User, File, DownloadRecord


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    """
    Admin interface for Organization model.
    """
    list_display = ['name', 'description', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['name']


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """
    Admin interface for User model.
    """
    list_display = ['id', 'username', 'email', 'organization', 'is_staff', 'is_active']
    list_filter = ['is_staff', 'is_active', 'organization']
    search_fields = ['username', 'email']
    ordering = ['username']


@admin.register(File)
class FileAdmin(admin.ModelAdmin):
    """
    Admin interface for File model.
    """
    list_display = ['name', 'original_filename', 'organization', 'uploaded_by', 'file_size', 'created_at', 'download_link']
    list_filter = ['organization', 'created_at']
    search_fields = ['name', 'original_filename']
    readonly_fields = ['file_size', 'content_type', 'created_at', 'updated_at']
    ordering = ['-created_at']

    def download_link(self, obj):
        if obj.file:
            download_url = reverse('file-download', kwargs={'pk': obj.pk})
            return format_html('<a href="{}" target="_blank">Download</a>', download_url)
        return '-'
    download_link.short_description = 'Download'

    def save_model(self, request, obj, form, change):
        if obj.file and not change:
            obj.file_size = obj.file.size
            obj.content_type = obj.file.file.content_type if hasattr(obj.file.file, 'content_type') else 'application/octet-stream'
        super().save_model(request, obj, form, change)


@admin.register(DownloadRecord)
class DownloadRecordAdmin(admin.ModelAdmin):
    """
    Admin interface for DownloadRecord model.
    """
    list_display = ['file', 'user', 'downloaded_at', 'ip_address']
    list_filter = ['downloaded_at']
    search_fields = ['file__name', 'user__username', 'ip_address']
    readonly_fields = ['file', 'user', 'downloaded_at', 'ip_address']
    ordering = ['-downloaded_at']

    def has_add_permission(self, request):
        return False
