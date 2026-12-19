from django.contrib.messages.views import SuccessMessageMixin
from django.db import transaction
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, ListView, UpdateView

from accounts.roles import is_warehouse
from core.mixins import WarehouseRequiredMixin

from .forms import ProductForm, ProductSearchForm
from .models import Product


class ProductListView(ListView):
    template_name = 'inventory/product_list.html'
    context_object_name = 'products'
    paginate_by = 20

    def get_search_form(self):
        if not hasattr(self, '_search_form'):
            self._search_form = ProductSearchForm(self.request.GET or None)
        return self._search_form

    def get_queryset(self):
        queryset = Product.objects.all()
        warehouse = is_warehouse(self.request.user)
        if not warehouse:
            queryset = queryset.active()

        form = self.get_search_form()
        if form.is_valid():
            term = form.cleaned_data['q'].strip()
            if term:
                queryset = queryset.filter(
                    Q(name__icontains=term) | Q(code__icontains=term),
                )
            stock = form.cleaned_data['stock']
            if stock == 'low':
                queryset = queryset.active().low_stock()
            elif stock == 'inactive' and warehouse:
                queryset = queryset.filter(is_active=False)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = self.get_search_form()
        return context


class ProductCreateView(
    WarehouseRequiredMixin,
    SuccessMessageMixin,
    CreateView,
):
    model = Product
    form_class = ProductForm
    template_name = 'inventory/product_form.html'
    success_url = reverse_lazy('inventory:list')
    success_message = 'Produto "%(name)s" cadastrado.'


class ProductUpdateView(
    WarehouseRequiredMixin,
    SuccessMessageMixin,
    UpdateView,
):
    model = Product
    form_class = ProductForm
    template_name = 'inventory/product_form.html'
    success_url = reverse_lazy('inventory:list')
    success_message = 'Produto "%(name)s" atualizado.'

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        # Loads, validates and saves under one write lock (see ProductForm).
        return super().post(request, *args, **kwargs)
