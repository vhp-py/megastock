from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.generic import TemplateView

from accounts.roles import is_warehouse
from inventory.models import Product
from requisitions.models import Requisition
from requisitions.views import requisition_queryset


class DashboardView(TemplateView):
    template_name = 'core/dashboard.html'
    recent_limit = 10

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        warehouse = is_warehouse(self.request.user)
        pending = Requisition.objects.filter(
            status=Requisition.Status.PENDING,
        )
        today = timezone.localdate()

        context['pending_count'] = pending.count()
        context['today_count'] = Requisition.objects.filter(
            created_at__date=today,
        ).count()
        context['recent_requisitions'] = (
            requisition_queryset()[:self.recent_limit]
        )
        if warehouse:
            context['low_stock_count'] = (
                Product.objects.active().low_stock().count()
            )
            context['pending_requisitions'] = requisition_queryset().filter(
                status=Requisition.Status.PENDING,
            ).order_by('created_at')[:5]
        return context


def csrf_failure(request, reason=''):
    """Friendly replacement for Django's CSRF failure page.

    The most common cause is a stale login page: logging in rotates the
    CSRF token, so a second submit (double click, back button, two tabs)
    is rejected. A function view is required by CSRF_FAILURE_VIEW.
    """
    login_path = reverse('login')
    if request.path == login_path:
        if request.user.is_authenticated:
            return redirect('dashboard')
        messages.warning(
            request,
            'A página de login estava desatualizada. Entre novamente.',
        )
        return redirect('login')
    back_url = request.META.get('HTTP_REFERER', '')
    if not url_has_allowed_host_and_scheme(
        back_url,
        allowed_hosts={request.get_host()},
    ):
        back_url = reverse('dashboard')
    return render(
        request,
        '403_csrf.html',
        {'back_url': back_url},
        status=403,
    )
