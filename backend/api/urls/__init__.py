"""
API URL Configuration

Organized URL routing for different API endpoints.
"""
from django.urls import path, include

urlpatterns = [
    path('auth/', include('api.urls.auth')),
    path('', include('api.urls.resources')),
]
