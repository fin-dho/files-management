from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.contrib.auth import authenticate, login, logout


class AuthViewSet(viewsets.ViewSet):
    """
    ViewSet for user authentication: login and logout.
    """
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        """
        Authenticate user and create session.
        
        Expects:
            username: User's username
            password: User's password
            
        Returns:
            200: Successfully logged in
            401: Invalid credentials
        """
        username = request.data.get('username')
        password = request.data.get('password')
        
        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            return Response({'detail': 'Successfully logged in'})
        return Response(
            {'detail': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    @action(detail=False, methods=['post'])
    def logout(self, request):
        """
        End user session.
        
        Returns:
            200: Successfully logged out
        """
        logout(request)
        return Response({'detail': 'Successfully logged out'})
