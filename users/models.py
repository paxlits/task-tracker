from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    class Role(models.TextChoices):
        USER = 'user', 'Пользователь',
        ADMIN = 'admin', 'Админ'

    role = models.CharField(
        max_length = 20,
        choices=Role.choices,
        default=Role.USER,
        verbose_name='Role'
    )

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'
    