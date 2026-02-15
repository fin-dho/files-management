from django.urls import path
from api.views.auth import AuthViewSet
from rest_framework.authtoken.views import obtain_auth_token

urlpatterns = [
    path('login/', AuthViewSet.as_view({'post': 'login'}), name='login'),
    path('logout/', AuthViewSet.as_view({'post': 'logout'}), name='logout'),
    path('token/', obtain_auth_token, name='api-token-auth'),
]
