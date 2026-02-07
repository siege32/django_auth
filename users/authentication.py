from rest_framework import authentication
from rest_framework import exceptions
from django.utils import timezone
from .models import UserToken, User


class TokenAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return None
        
        if auth_header.startswith('Bearer '):
            token_key = auth_header.split(' ')[1]
        else:
            token_key = auth_header
        
        try:
            token = UserToken.objects.select_related('user').get(
                token=token_key,
                user__is_active=True,
                user__is_deleted=False
            )
            
            if token.is_expired():
                token.delete()
                raise exceptions.AuthenticationFailed('Токен истек')
            
            token.last_used_at = timezone.now()
            token.save(update_fields=['last_used_at'])
            
            return (token.user, token)
            
        except UserToken.DoesNotExist:
            raise exceptions.AuthenticationFailed('Неверный токен')