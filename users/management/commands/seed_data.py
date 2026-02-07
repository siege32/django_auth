from django.core.management.base import BaseCommand
from users.models import Role, Resource, Permission, User
from django.contrib.auth.hashers import make_password


class Command(BaseCommand):
    help = 'Заполнение базы данных тестовыми данными'
    
    def handle(self, *args, **kwargs):
        self.stdout.write('Создание тестовых данных...')
        
        admin_role, created = Role.objects.get_or_create(
            code='admin',
            defaults={
                'name': 'Администратор',
                'description': 'Полный доступ ко всему'
            }
        )
        
        manager_role, created = Role.objects.get_or_create(
            code='manager',
            defaults={
                'name': 'Менеджер',
                'description': 'Управление проектами и задачами'
            }
        )
        
        user_role, created = Role.objects.get_or_create(
            code='user',
            defaults={
                'name': 'Пользователь',
                'description': 'Обычный пользователь'
            }
        )
        
        resources_data = [
            {'name': 'Проекты', 'code': 'projects', 'description': 'Управление проектами'},
            {'name': 'Задачи', 'code': 'tasks', 'description': 'Управление задачами'},
            {'name': 'Отчеты', 'code': 'reports', 'description': 'Просмотр отчетов'},
            {'name': 'Пользователи', 'code': 'users', 'description': 'Управление пользователями'},
            {'name': 'Настройки', 'code': 'settings', 'description': 'Системные настройки'},
        ]
        
        resources = {}
        for data in resources_data:
            resource, created = Resource.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            resources[data['code']] = resource
        
        for resource in resources.values():
            Permission.objects.get_or_create(
                role=admin_role,
                resource=resource,
                defaults={
                    'can_create': True,
                    'can_read': True,
                    'can_update': True,
                    'can_delete': True,
                    'can_manage': True,
                }
            )
        
        Permission.objects.get_or_create(
            role=manager_role,
            resource=resources['projects'],
            defaults={
                'can_create': True,
                'can_read': True,
                'can_update': True,
                'can_delete': False,
                'can_manage': False,
            }
        )
        
        Permission.objects.get_or_create(
            role=manager_role,
            resource=resources['tasks'],
            defaults={
                'can_create': True,
                'can_read': True,
                'can_update': True,
                'can_delete': True,
                'can_manage': False,
            }
        )
        
        Permission.objects.get_or_create(
            role=manager_role,
            resource=resources['reports'],
            defaults={
                'can_create': False,
                'can_read': True,
                'can_update': False,
                'can_delete': False,
                'can_manage': False,
            }
        )
        
        Permission.objects.get_or_create(
            role=user_role,
            resource=resources['tasks'],
            defaults={
                'can_create': True,
                'can_read': True,
                'can_update': True,
                'can_delete': False,
                'can_manage': False,
            }
        )
        
        Permission.objects.get_or_create(
            role=user_role,
            resource=resources['reports'],
            defaults={
                'can_create': False,
                'can_read': True,
                'can_update': False,
                'can_delete': False,
                'can_manage': False,
            }
        )
        
        test_users = [
            {
                'email': 'admin@example.com',
                'password': 'admin123',
                'first_name': 'Админ',
                'last_name': 'Админов',
                'role': admin_role
            },
            {
                'email': 'manager@example.com',
                'password': 'manager123',
                'first_name': 'Марина',
                'last_name': 'Менеджерова',
                'role': manager_role
            },
            {
                'email': 'user@example.com',
                'password': 'user123',
                'first_name': 'Иван',
                'last_name': 'Иванов',
                'middle_name': 'Иванович',
                'role': user_role
            },
        ]
        
        for user_data in test_users:
            email = user_data.pop('email')
            password = user_data.pop('password')
            
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    **user_data,
                    'password_hash': make_password(password)
                }
            )
            
            if created:
                self.stdout.write(f'Создан пользователь: {email}')
        
        self.stdout.write(self.style.SUCCESS('Тестовые данные успешно созданы!'))