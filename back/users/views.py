import time
import os
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.conf import settings
from .models import User
from .serializers import RegisterSerializer, LoginSerializer
from tokens.models import UserToken
from tokens.utils import generate_token, get_token_end_date
from tokens.decorators import token_required

@api_view(['POST'])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    
    if serializer.is_valid():
        user = serializer.save()
        return Response({
            'status': 'ok',
            'login': user.login
        })
    
    return Response({
        'status': 'not ok',
        'errors': serializer.errors
    })

@api_view(['POST'])
def login(request):
    serializer = LoginSerializer(data=request.data)
    
    if serializer.is_valid():
        user = serializer.validated_data['user']

        token = generate_token()
        end_date = get_token_end_date()
        
        user_token, created = UserToken.objects.update_or_create(
            user_id=user,
            defaults={
                'token': token,
                'end_date': end_date
            }
        )
        
        return Response({
            'status': 'ok',
            'user': {
                'login': user.login,
            },
            'token': token
        })
    
    return Response({
        'status': 'not ok',
        'errors': serializer.errors
    })

@api_view(['GET'])
@token_required
def get_users(request):
    users = User.objects.all().values('login', 'full_name', 'image')
    return Response({
        'status': 'ok',
        'users': list(users)
    })

@api_view(['GET'])
@token_required
def get_profile(request, login):
    try:
        user = User.objects.get(login=login)
        return Response({
            'status': 'ok',
            'user': {
                'login': user.login,
                'full_name': user.full_name,
                'description': user.description,
                'image': user.image
            }
        })
    except User.DoesNotExist:
        return Response({
            'status': 'not ok',
            'error': 'Пользователь не найден'
        })
    
@api_view(['PUT'])
@token_required
def edit_profile(request, login):
    try:
        user = User.objects.get(login=login)
        
        if request.user.login != user.login:
            return Response({
                'status': 'not ok',
                'error': 'Нельзя редактировать чужой профиль'
            })
        
        if request.data.get('remove_image') == 'true':
            if user.image and user.image != '' and user.image != 'null':
                old_image_path = os.path.join(settings.MEDIA_ROOT, user.image)
                if os.path.exists(old_image_path):
                    os.remove(old_image_path)
            user.image = None
            user.save()
            return Response({
                'status': 'ok',
                'message': 'Фото удалено'
            })
        
        user.full_name = request.data.get('full_name', user.full_name)
        user.description = request.data.get('description', user.description)
        
        if 'image' in request.FILES:
            image_file = request.FILES['image']
            
            if user.image and user.image != '' and user.image != 'null':
                old_image_path = os.path.join(settings.MEDIA_ROOT, user.image)
                if os.path.exists(old_image_path):
                    os.remove(old_image_path)
            
            ext = image_file.name.split('.')[-1]
            filename = f"avatars/{user.login}_{int(time.time())}.{ext}"
            path = default_storage.save(filename, ContentFile(image_file.read()))
            user.image = path
        
        user.save()
        
        return Response({
            'status': 'ok',
            'message': 'Профиль обновлён'
        })
        
    except User.DoesNotExist:
        return Response({
            'status': 'not ok',
            'error': 'Пользователь не найден'
        })