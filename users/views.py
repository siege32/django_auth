from rest_framework import viewsets, status, generics
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.utils import timezone
from .models import User, Role, Resource, Permission, UserToken
from .serializers import (
    UserRegistrationSerializer, UserLoginSerializer, 
    UserProfileSerializer, UserUpdateSerializer,
    ResourceSerializer, PermissionSerializer
)
from .permissions import HasPermission, IsAdminUser
from .authentication import TokenAuthentication


class AuthViewSet(viewsets.GenericViewSet):
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['post'])
    def register(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            return Response({
                'message': 'Регистрация успешна',
                'user_id': user.id,
                'email': user.email
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            token = serializer.validated_data['token']
            
            return Response({
                'token': token.token,
                'expires_at': token.expires_at,
                'user': UserProfileSerializer(user).data
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def logout(self, request):
        auth_header = request.headers.get('Authorization', '')
        
        if auth_header.startswith('Bearer '):
            token_key = auth_header.split(' ')[1]
            UserToken.objects.filter(token=token_key).delete()
        
        return Response({'message': 'Успешный выход из системы'})
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated])
    def logout_all(self, request):
        UserToken.objects.filter(user=request.user).delete()
        return Response({'message': 'Вы вышли из всех устройств'})


class UserProfileViewSet(viewsets.GenericViewSet):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'update_profile':
            return UserUpdateSerializer
        return UserProfileSerializer
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['put'])
    def update_profile(self, request):
        serializer = self.get_serializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Профиль обновлен',
                'user': UserProfileSerializer(request.user).data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['delete'])
    def delete_account(self, request):
        user = request.user
        user.is_active = False
        user.is_deleted = True
        user.save(update_fields=['is_active', 'is_deleted'])
        
        UserToken.objects.filter(user=user).delete()
        
        return Response({'message': 'Аккаунт успешно удален'})


class ResourceViewSet(viewsets.ModelViewSet):
    queryset = Resource.objects.all()
    serializer_class = ResourceSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAdminUser]


class PermissionViewSet(viewsets.ModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAdminUser]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        role_id = self.request.query_params.get('role_id')
        if role_id:
            queryset = queryset.filter(role_id=role_id)
        
        resource_id = self.request.query_params.get('resource_id')
        if resource_id:
            queryset = queryset.filter(resource_id=resource_id)
        
        return queryset


class MockProjectView(generics.GenericAPIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get_permissions(self):
        if self.request.method == 'GET':
            permission_instance = HasPermission('projects', 'read')
        elif self.request.method == 'POST':
            permission_instance = HasPermission('projects', 'create')
        elif self.request.method in ['PUT', 'PATCH']:
            permission_instance = HasPermission('projects', 'update')
        elif self.request.method == 'DELETE':
            permission_instance = HasPermission('projects', 'delete')
        else:
            permission_instance = IsAuthenticated()
        
        return [permission_instance]
    
    def get(self, request):
        return Response({
            'message': 'Доступ разрешен к проектам',
            'projects': [
                {'id': 1, 'name': 'Проект 1', 'status': 'active'},
                {'id': 2, 'name': 'Проект 2', 'status': 'completed'},
                {'id': 3, 'name': 'Проект 3', 'status': 'pending'},
            ]
        })
    
    def post(self, request):
        """Создание проекта"""
        return Response({
            'message': 'Проект создан успешно',
            'project': {'id': 4, 'name': request.data.get('name', 'Новый проект')}
        }, status=status.HTTP_201_CREATED)


class MockTaskView(generics.GenericAPIView):
    authentication_classes = [TokenAuthentication]
    
    def get_permissions(self):
        if self.request.method == 'GET':
            return [HasPermission('tasks', 'read')]
        return [IsAuthenticated()]
    
    def get(self, request):
        return Response({
            'message': 'Доступ разрешен к задачам',
            'tasks': [
                {'id': 1, 'title': 'Задача 1', 'completed': True},
                {'id': 2, 'title': 'Задача 2', 'completed': False},
            ]
        })