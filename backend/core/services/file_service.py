class FileService:
    """
    Service class for file-related operations.
    """
    
    @staticmethod
    def get_client_ip(request):
        """
        Extract client IP address from request headers.
                
        Args:
            request: The HTTP request
            
        Returns:
            str: The client's IP address
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
