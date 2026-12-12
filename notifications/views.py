from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect
from django.utils import timezone
from django.views.generic import ListView, View
from django.views.generic.detail import SingleObjectMixin

from core.mixins import WarehouseRequiredMixin

from .models import Notification


class NotificationListView(WarehouseRequiredMixin, ListView):
    template_name = 'notifications/notification_list.html'
    context_object_name = 'notifications'
    paginate_by = 20

    def get_show(self):
        return 'all' if self.request.GET.get('show') == 'all' else 'unread'

    def get_queryset(self):
        queryset = Notification.objects.select_related(
            'requisition',
            'read_by',
        )
        if self.get_show() == 'unread':
            queryset = queryset.filter(is_read=False)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['show'] = self.get_show()
        context['unread_total'] = Notification.objects.filter(
            is_read=False,
        ).count()
        return context


class NotificationCountView(WarehouseRequiredMixin, View):
    """Lightweight JSON endpoint polled by notifications.js."""

    def get(self, request, *args, **kwargs):
        unread = Notification.objects.filter(is_read=False).count()
        return JsonResponse({'unread': unread})


class NotificationReadView(WarehouseRequiredMixin, SingleObjectMixin, View):
    model = Notification
    http_method_names = ['post']

    def post(self, request, *args, **kwargs):
        notification = self.get_object()
        notification.mark_as_read(request.user)
        if request.POST.get('next') == 'list':
            return redirect('notifications:list')
        return redirect(notification.requisition)


class NotificationReadAllView(WarehouseRequiredMixin, View):
    http_method_names = ['post']

    def post(self, request, *args, **kwargs):
        updated = Notification.objects.filter(is_read=False).update(
            is_read=True,
            read_at=timezone.now(),
            read_by=request.user,
            updated_at=timezone.now(),
        )
        if updated:
            messages.success(
                request,
                f'{updated} notificação(ões) marcada(s) como lida(s).',
            )
        return redirect('notifications:list')
