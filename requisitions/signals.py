from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from notifications.models import Notification

from .models import Requisition


@receiver(post_save, sender=Requisition)
def create_notification(sender, instance, created, **kwargs):
    """Notify the warehouse once the requisition and its items are saved.

    on_commit waits for the surrounding transaction (requisition + item
    formset), so the warehouse never opens a requisition without items.
    """
    if not created:
        return

    def notify():
        Notification.objects.create(
            requisition=instance,
            message=(
                f'Nova requisição de {instance.employee_name} '
                f'({instance.department.name})'
            ),
        )

    transaction.on_commit(notify)
