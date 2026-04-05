from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from django.contrib.auth.hashers import check_password
from django.conf import settings
from .models import User
from .utils import validate_login, validate_password

class RegisterSerializer(serializers.Serializer):
    login = serializers.CharField(max_length=20, write_only=True)
    password = serializers.CharField(max_length=200, write_only=True)
    full_name = serializers.CharField(max_length=50, allow_blank=True)
    admin_password = serializers.CharField(write_only=True)
    
    def validate_login(self, value):
        valid, message = validate_login(value)
        if not valid:
            raise serializers.ValidationError(message)
        
        if User.objects.filter(login=value).exists():
            raise serializers.ValidationError("Пользователь с таким логином уже существует")
        
        return value
    
    def validate_password(self, value):
        valid, message = validate_password(value)
        if not valid:
            raise serializers.ValidationError(message)
        return value
    
    def validate_admin_password(self, value):
        if value != settings.ADMIN_PASSWORD:
            raise serializers.ValidationError("Неправильный пароль администратора")
        return value
    
    def create(self, validated_data):
        user = User(
            login=validated_data['login'],
            password=make_password(validated_data['password']),
            full_name=validated_data.get('full_name', 'Пользователь'),
            description='',
            image=''
        )
        user.save()
        return user
    


class LoginSerializer(serializers.Serializer):
    login = serializers.CharField(max_length=20, write_only=True)
    password = serializers.CharField(max_length=200, write_only=True)
    
    def validate(self, data):
        login = data.get('login')
        password = data.get('password')

        try:
            user = User.objects.get(login=login)
        except User.DoesNotExist:
            raise serializers.ValidationError("Неверный логин или пароль")
        
        if not check_password(password, user.password):
            raise serializers.ValidationError("Неверный логин или пароль")
        
        data['user'] = user
        return data