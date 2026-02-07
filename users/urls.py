from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    AuthViewSet, UserProfileViewSet, 
    ResourceViewSet, PermissionViewSet,
    MockProjectView, MockTaskView
)

router = DefaultRouter()
router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'profile', UserProfileViewSet, basename='profile')
router.register(r'resources', ResourceViewSet, basename='resource')
router.register(r'permissions', PermissionViewSet, basename='permission')

urlpatterns = [
    path('', include(router.urls)),
    path('mock/projects/', MockProjectView.as_view(), name='mock-projects'),
    path('mock/tasks/', MockTaskView.as_view(), name='mock-tasks'),
]