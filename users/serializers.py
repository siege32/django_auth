from rest_framework import serializers
from django.contrib.auth.hashers import make_password, check_password
from .models import User, Role, Resource, Permission, UserToken
from django.utils import timezone
from datetime import timedelta


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    password_confirm = serializers.CharField(write_only=True, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'middle_name', 'password', 'password_confirm']
    
    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({'password_confirm': 'Пароли не совпадают'})
        
        if User.objects.filter(email=data['email']).exists():
            raise serializers.ValidationError({'email': 'Пользовтель с такой почтой уже существует'})
        
        return data
    
    def create(self, validated_data):
        try:
            user_role = Role.objects.get(code='user')
        except Role.DoesNotExist:
            user_role = Role.objects.create(
                name='Пользователь',
                code='user',
                description='Обычный пользователь'
            )

        user = User.objects.create(
            email=validated_data['email'],
            password_hash=make_password(validated_data['password']),
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            middle_name=validated_data.get('middle_name', ''),
            role=user_role
        )

        return user
    

class UserLoginSerializer(serializers.ModelSerializer):
    email = serializers.EmailField()
    password = serializers.CharField(style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ['email', 'password']

    def validate(self, data):
        email = data['email']
        password = data['password']

        try:
            user = User.objects.get(email=email, is_deleted=False)
        except User.DoesNotExist:
            raise serializers.ValidationError('Неверная почта или пароль')
        
        if not check_password(password, user.password_hash):
            raise serializers.ValidationError('Неверная почта или пароль')
        
        if not user.is_active:
            raise serializers.ValidationError('Аккаунт не активен')
        
        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])

        token, created = UserToken.objects.get_or_create(
            user=user,
            defaults={
                'token': UserToken.generate_token(),
                'expires_at': timezone.now() + timedelta(days=7)
            }
        )

        if not created and token.is_expired():
            token.token = UserToken.generate_token()
            token.expires_at = timezone.now() + timedelta(days=7)
            token.save()

        data['user'] = user
        data['token'] = token
        return data
    

class UserProfileSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source='role.name', read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'middle_name', 
                 'role_name', 'last_login', 'created_at']
        read_only_fields = ['id', 'email', 'role_name', 'last_login', 'created_at']


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'middle_name']


class ResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resource
        fields = ['id', 'name', 'code', 'description']


class PermissionSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source='role.name', read_only=True)
    resource_name = serializers.CharField(source='resource.name', read_only=True)
    
    class Meta:
        model = Permission
        fields = ['id', 'role', 'role_name', 'resource', 'resource_name',
                 'can_create', 'can_read', 'can_update', 'can_delete', 'can_manage']