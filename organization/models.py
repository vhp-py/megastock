from django.conf import settings
from django.db import models

from core.models import TimeStampedModel


class Department(TimeStampedModel):
    name = models.CharField('nome', max_length=100, unique=True)

    class Meta:
        verbose_name = 'setor'
        verbose_name_plural = 'setores'
        ordering = ['name']

    def __str__(self):
        return self.name


class ManagerQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)


class Manager(TimeStampedModel):
    name = models.CharField('nome', max_length=120)
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name='managers',
        verbose_name='setor',
    )
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='manager_profile',
        verbose_name='usuário de login',
        help_text='Opcional. Vincula o gestor ao usuário que faz login.',
    )
    is_active = models.BooleanField(
        'ativo',
        default=True,
        help_text='Gestores inativos não aparecem na nova requisição.',
    )

    objects = ManagerQuerySet.as_manager()

    class Meta:
        verbose_name = 'gestor'
        verbose_name_plural = 'gestores'
        ordering = ['name']

    def __str__(self):
        return self.name
