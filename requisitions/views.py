from django.conf import settings
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db import transaction
from django.db.models import Prefetch
from django.http import HttpResponse
from django.shortcuts import redirect
from django.views.generic import (
    CreateView,
    DetailView,
    FormView,
    ListView,
    View,
)
from django.views.generic.detail import SingleObjectMixin

from accounts.roles import is_warehouse
from core.mixins import RequisitionCreatorRequiredMixin, WarehouseRequiredMixin

from .exports import build_workbook, export_filename
from .forms import (
    HistoryFilterForm,
    RejectForm,
    RequisitionForm,
    RequisitionItemFormSet,
)
from .models import Requisition, RequisitionItem
from .services import ReviewError, approve_requisition, reject_requisition


def requisition_queryset():
    """Base queryset for listings: avoids N+1 queries."""
    items = RequisitionItem.objects.select_related('product')
    return Requisition.objects.select_related(
        'manager',
        'department',
        'reviewed_by',
        'created_by',
    ).prefetch_related(Prefetch('items', queryset=items))


class RequisitionCreateView(
    RequisitionCreatorRequiredMixin,
    SuccessMessageMixin,
    CreateView,
):
    model = Requisition
    form_class = RequisitionForm
    template_name = 'requisitions/requisition_form.html'
    success_message = 'Requisição #%(pk)s enviada ao almoxarifado.'

    def get_initial(self):
        initial = super().get_initial()
        manager = getattr(self.request.user, 'manager_profile', None)
        if manager and manager.is_active:
            initial['manager'] = manager.pk
            initial['department'] = manager.department_id
        return initial

    def get_formset(self):
        if self.request.method == 'POST':
            return RequisitionItemFormSet(self.request.POST, prefix='items')
        return RequisitionItemFormSet(prefix='items')

    def get_context_data(self, **kwargs):
        kwargs.setdefault('formset', self.get_formset())
        return super().get_context_data(**kwargs)

    def post(self, request, *args, **kwargs):
        self.object = None
        form = self.get_form()
        formset = self.get_formset()
        if form.is_valid() and formset.is_valid():
            return self.form_valid(form, formset)
        return self.form_invalid(form, formset)

    def form_valid(self, form, formset):
        form.instance.created_by = self.request.user
        with transaction.atomic():
            self.object = form.save()
            formset.instance = self.object
            formset.save()
        messages.success(
            self.request,
            self.get_success_message({'pk': self.object.pk}),
        )
        return redirect(self.object)

    def form_invalid(self, form, formset):
        messages.error(self.request, 'Corrija os campos destacados.')
        return self.render_to_response(
            self.get_context_data(form=form, formset=formset),
        )


class RequisitionDetailView(DetailView):
    template_name = 'requisitions/requisition_detail.html'
    context_object_name = 'requisition'

    def get_queryset(self):
        return requisition_queryset()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        requisition = self.object
        items = list(requisition.items.all())
        context['items'] = items
        context['total_quantity'] = sum(item.quantity for item in items)
        context['has_shortage'] = any(
            item.product.quantity < item.quantity for item in items
        )
        context['can_review'] = (
            requisition.is_pending and is_warehouse(self.request.user)
        )
        context.setdefault('reject_form', RejectForm())
        return context


class RequisitionApproveView(WarehouseRequiredMixin, SingleObjectMixin, View):
    model = Requisition
    http_method_names = ['post']

    def post(self, request, *args, **kwargs):
        requisition = self.get_object()
        try:
            approve_requisition(requisition, request.user)
        except ReviewError as error:
            messages.error(request, str(error))
        else:
            messages.success(
                request,
                f'Requisição #{requisition.pk} aprovada. '
                'O estoque foi atualizado.',
            )
        return redirect(requisition)


class RequisitionRejectView(
    WarehouseRequiredMixin,
    SingleObjectMixin,
    FormView,
):
    model = Requisition
    form_class = RejectForm
    template_name = 'requisitions/requisition_reject.html'
    context_object_name = 'requisition'

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        if not self.object.is_pending:
            return self.already_reviewed()
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if not self.object.is_pending:
            return self.already_reviewed()
        return super().post(request, *args, **kwargs)

    def already_reviewed(self):
        messages.info(self.request, 'Esta requisição já foi analisada.')
        return redirect(self.object)

    def form_valid(self, form):
        try:
            reject_requisition(
                self.object,
                self.request.user,
                form.cleaned_data['reason'],
            )
        except ReviewError as error:
            messages.error(self.request, str(error))
        else:
            messages.success(
                self.request,
                f'Requisição #{self.object.pk} recusada.',
            )
        return redirect(self.object)


class HistoryFilterMixin:
    """Shared by the history page and the Excel export (RN11)."""

    def get_filter_form(self):
        if not hasattr(self, '_filter_form'):
            self._filter_form = HistoryFilterForm(self.request.GET or None)
        return self._filter_form

    def get_filtered_queryset(self):
        return self.get_filter_form().filter_queryset(requisition_queryset())


class RequisitionHistoryView(HistoryFilterMixin, ListView):
    template_name = 'requisitions/history.html'
    context_object_name = 'requisitions'
    paginate_by = settings.HISTORY_PAGE_SIZE

    def get_queryset(self):
        return self.get_filtered_queryset()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = self.get_filter_form()
        return context


class RequisitionExportView(HistoryFilterMixin, View):
    def get(self, request, *args, **kwargs):
        form = self.get_filter_form()
        product = form.cleaned_data.get('product') if form.is_valid() else None
        content = build_workbook(self.get_filtered_queryset(), product)
        response = HttpResponse(
            content,
            content_type=(
                'application/vnd.openxmlformats-officedocument.'
                'spreadsheetml.sheet'
            ),
        )
        response['Content-Disposition'] = (
            f'attachment; filename="{export_filename()}"'
        )
        return response
