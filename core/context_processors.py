from django.conf import settings

from accounts.roles import (
    can_create_requisition,
    is_manager,
    is_warehouse,
    role_label,
)


def user_roles(request):
    user = getattr(request, 'user', None)
    if user is None or not user.is_authenticated:
        return {}
    warehouse = is_warehouse(user)
    unread = 0
    if warehouse:
        from notifications.models import Notification
        unread = Notification.objects.filter(is_read=False).count()
    return {
        'unread_notifications': unread,
        'is_warehouse': warehouse,
        'is_manager': is_manager(user),
        'can_create_requisition': can_create_requisition(user),
        'user_role_label': role_label(user),
        'notification_poll_ms': settings.NOTIFICATION_POLL_SECONDS * 1000,
    }
