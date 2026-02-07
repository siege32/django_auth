from django.db import models
from django.utils import timezone
import secrets
from datetime import timedelta


class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    udated_At = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Role(BaseModel):
    name = models.CharField(max_length=100, unique=True, verbose_name='Название роли')
    code = models.CharField(max_length=50, unique=True, verbose_name='Код роли')
    description = models.TextField(blank=True, verbose_name='Описание')

    class Meta:
        db_table = 'roles'
        verbose_name = 'Роль'
        verbose_name_plural = 'Роли'
    
    def __str__(self):
        return self.name


class Resource(BaseModel):
    name = models.CharField(max_length=100, unique=True, verbose_name='Название ресурса')
    code = models.CharField(max_length=50, unique=True, verbose_name='Код ресурса')
    description = models.TextField(blank=True, verbose_name='Описание')

    class Meta:
        db_table = 'resources'
        verbose_name = 'Ресурс'
        verbose_name_plural = 'Ресурсы'

    def __str__(self):
        return f"{self.name} ({self.code})"


class User(BaseModel):
    first_name = models.CharField(max_length=100, verbose_name='Имя')
    last_name = models.CharField(max_length=100, verbose_name='Фамилия')
    middle_name = models.CharField(max_length=100, blank=True, verbose_name='Фамилия')
    email = models.CharField(max_length=255, unique=True, verbose_name='Почта')
    password_hash = models.CharField(max_length=255, verbose_name='Хэш пароля')

    is_active = models.BooleanField(default=True, verbose_name='Статус')
    is_deleted = models.BooleanField(default=False, verbose_name="Удален")
    last_login = models.DateTimeField(null=True, blank=True, verbose_name='Последний вход')

    role = models.ForeignKey(
        to=Role,
        on_delete=models.PROTECT,
        related_name='users',
        verbose_name='Роль'
    )

    class Meta:
        db_table = 'users'
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return f"{self.email} ({self.first_name} {self.last_name})"
    
    @property
    def full_name(self):
        """Полное имя пользователя"""
        parts = [self.last_name, self.first_name]
        if self.middle_name:
            parts.append(self.middle_name)
        return " ".join(parts)

    @property
    def is_authenticated(self):
        return True
    
    @property
    def is_anonymous(self):
        return False
    
    def get_username(self):
        return self.email
    
    @property
    def username(self):
        return self.email
    

class Permission(BaseModel):
    role = models.ForeignKey(
        to=Role,
        on_delete=models.CASCADE,
        related_name='permissions',
        verbose_name="Роль"
    )
    resource = models.ForeignKey(
        to=Resource,
        on_delete=models.CASCADE,
        related_name='permissions',
        verbose_name="Ресурс"
    )

    can_create = models.BooleanField(default=False, verbose_name="Может создавать")
    can_read = models.BooleanField(default=False, verbose_name="Может читать")
    can_update = models.BooleanField(default=False, verbose_name="Может обновлять")
    can_delete = models.BooleanField(default=False, verbose_name="Может удалять")
    can_manage = models.BooleanField(default=False, verbose_name="Может управлять")

    class Meta:
        db_table = 'permissions'
        verbose_name = 'Разрешение'
        verbose_name_plural = 'Разрешения'
        unique_together = ['role', 'resource']
    
    def __str__(self):
        return f"{self.role.name} - {self.resource.name}"
    
    def get_permissions_list(self):
        permissions = []
        if self.can_create:
            permissions.append('create')
        if self.can_read:
            permissions.append('read')
        if self.can_update:
            permissions.append('update')
        if self.can_delete:
            permissions.append('delete')
        if self.can_manage:
            permissions.append('manage')
        return permissions
    

class UserToken(BaseModel):
    user = models.ForeignKey(
        to=User,
        on_delete=models.CASCADE,
        related_name='tokens',
        verbose_name="Пользователь"
    )
    token = models.CharField(max_length=64, unique=True, verbose_name="Токен")
    expires_at = models.DateTimeField(verbose_name="Истекает")
    last_used_at = models.DateTimeField(auto_now=True, verbose_name="Последнее использование")
    
    class Meta:
        db_table = 'user_tokens'
        verbose_name = 'Токен'
        verbose_name_plural = 'Токены'
    
    def __str__(self):
        return f"Токен {self.user.email}"
    
    @classmethod
    def generate_token(cls):
        return secrets.token_hex(32)
    
    def is_expired(self):
        return timezone.now() > self.expires_at
    
    def refresh(self, days=7):

        self.expires_at = timezone.now() + timedelta(days=days)
        self.save()