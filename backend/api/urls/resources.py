from django.urls import path, include
from rest_framework.routers import DefaultRouter
from api.views.organization import OrganizationViewSet
from api.views.file import FileViewSet
from api.views.download_record import DownloadRecordViewSet
from api.views.user import UserViewSet

router = DefaultRouter()
router.register(r'organizations', OrganizationViewSet, basename='organization')
router.register(r'files', FileViewSet, basename='file')
router.register(r'downloads', DownloadRecordViewSet, basename='download')
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
]
