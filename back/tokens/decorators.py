from functools import wraps
from django.http import JsonResponse
from django.utils import timezone
from django.conf import settings
from .models import UserToken
from .utils import generate_token, get_token_end_date

def token_required(view_func):
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return JsonResponse({
                'status': 'not a',
                'message': 'Токен не предоставлен'
            })
        
        try:
            token = auth_header.split(' ')[1]
        except IndexError:
            return JsonResponse({
                'status': 'not a',
                'message': 'Неверный формат токена. Используйте: Bearer <token>'
            })
        
        try:
            user_token = UserToken.objects.get(token=token)
        except UserToken.DoesNotExist:
            return JsonResponse({
                'status': 'not a',
                'message': 'Неверный токен'
            })
        
        if user_token.end_date < timezone.now():
            user_token.token = None
            user_token.end_date = None
            user_token.save()
            
            return JsonResponse({
                'status': 'not a',
                'message': 'Токен истёк'
            })
        
        user = user_token.user_id
        
        days_until_expiry = (user_token.end_date - timezone.now()).days
        if days_until_expiry < settings.TOKEN_RENEWAL_DAYS:
            new_token = generate_token()
            new_end_date = get_token_end_date()
            
            user_token.token = new_token
            user_token.end_date = new_end_date
            user_token.save()
            
            request.new_token = new_token
        
        request.user = user
        
        response = view_func(request, *args, **kwargs)
        
        if hasattr(request, 'new_token'):
            response.headers['new_token'] = request.new_token
        
        response.headers['login'] = user.login
        
        return response
    
    return wrapped_view