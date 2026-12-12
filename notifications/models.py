from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models import TimeStampedModel
from requisitions.models import Requisition


class Notification(TimeStampedModel):
    """A warehouse-wide notification (shared by every warehouse user)."""

    requisition = models.ForeignKey(
        Requisition,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='requisição',
    )
    message = models.CharField('mensagem', max_length=255)
    is_read = models.BooleanField('lida', default=False)
    read_at = models.DateTimeField('lida em', null=True, blank=True)
    read_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='read_notifications',
        verbose_name='lida por',
    )

    class Meta:
        verbose_name = 'notificação'
        verbose_name_plural = 'notificações'
        ordering = ['-created_at', '-pk']
        indexes = [models.Index(fields=['is_read'])]

    def __str__(self):
        return self.message

    def mark_as_read(self, user):
        if self.is_read:
            return
        self.is_read = True
        self.read_at = timezone.now()
        self.read_by = user
        self.save(update_fields=['is_read', 'read_at', 'read_by',
                                 'updated_at'])
