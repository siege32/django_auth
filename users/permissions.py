from rest_framework import permissions
from .models import Resource, Permission as PermissionModel


class HasPermission(permissions.BasePermission):
    def __init__(self, resource_code, action):
        self.resource_code = resource_code
        self.action = action
        super().__init__()

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        if not request.user.is_active or request.user.is_deleted:
            return False
        
        role = request.user.role

        try:
            resource = Resource.objects.get(code=self.resource_code)
        except Resource.DoesNotExist:
            return False
        
        try:
            permission = PermissionModel.objects.get(role=role, resource=resource)
        except PermissionModel.DoesNotExist:
            return False
        
        action_map = {
            'create': permission.can_create,
            'read': permission.can_read,
            'update': permission.can_update,
            'delete': permission.can_delete,
            'manage': permission.can_manage,
        }

        return action_map.get(self.action, False)
    

class IsAdminUser(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.role.code == 'admin'