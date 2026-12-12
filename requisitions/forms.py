from django import forms
from django.core.exceptions import ValidationError
from django.forms import BaseInlineFormSet, inlineformset_factory

from core.widgets import DataAttrsSelect
from inventory.models import Product
from organization.models import Department, Manager

from .models import Requisition, RequisitionItem


class RequisitionForm(forms.ModelForm):
    class Meta:
        model = Requisition
        fields = ['manager', 'department', 'employee_name']
        widgets = {
            'manager': DataAttrsSelect(
                data_attrs={'department': lambda m: m.department_id},
            ),
            'employee_name': forms.TextInput(attrs={
                'placeholder': 'Nome de quem vai receber o material',
                'autocomplete': 'off',
            }),
        }
        help_texts = {
            'department': 'Preenchido automaticamente com o setor do gestor.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # RN02: only active managers are listed.
        self.fields['manager'].queryset = (
            Manager.objects.active().select_related('department')
        )
        self.fields['department'].queryset = Department.objects.all()
        self.fields['manager'].empty_label = 'Selecione o gestor'
        self.fields['department'].empty_label = 'Selecione o setor'

    def clean_employee_name(self):
        name = ' '.join(self.cleaned_data['employee_name'].split())
        if not name:
            raise ValidationError('Informe o nome do colaborador.')
        return name

    def clean(self):
        cleaned_data = super().clean()
        manager = cleaned_data.get('manager')
        department = cleaned_data.get('department')
        # RN01: the department must be the manager's department.
        if manager and department and manager.department_id != department.pk:
            self.add_error(
                'department',
                f'O gestor {manager.name} pertence ao setor '
                f'{manager.department.name}.',
            )
        return cleaned_data


class RequisitionItemForm(forms.ModelForm):
    class Meta:
        model = RequisitionItem
        fields = ['product', 'quantity']
        widgets = {
            'product': DataAttrsSelect(
                attrs={'class': 'js-product-select'},
                data_attrs={
                    'stock': lambda p: p.quantity,
                    'unit': lambda p: p.unit,
                    'low': lambda p: int(p.is_low_stock),
                },
            ),
            'quantity': forms.NumberInput(attrs={
                'min': 1,
                'step': 1,
                'inputmode': 'numeric',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # RN02: only active products are listed.
        self.fields['product'].queryset = Product.objects.active()
        self.fields['product'].empty_label = 'Selecione o produto'

    def clean_quantity(self):
        quantity = self.cleaned_data['quantity']
        if quantity is None or quantity < 1:
            raise ValidationError('A quantidade deve ser no mínimo 1.')
        return quantity


class BaseRequisitionItemFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return
        seen = set()
        for form in self.forms:
            product = form.cleaned_data.get('product')
            if product is None:
                continue
            # RN03: the same product cannot appear twice.
            if product.pk in seen:
                form.add_error(
                    'product',
                    'Produto repetido. Some as quantidades em uma única '
                    'linha.',
                )
                raise ValidationError(
                    'Há produtos repetidos na requisição.'
                )
            seen.add(product.pk)

    def validate_unique(self):
        # Duplicates are already reported by clean() with a clearer text.
        pass


RequisitionItemFormSet = inlineformset_factory(
    Requisition,
    RequisitionItem,
    form=RequisitionItemForm,
    formset=BaseRequisitionItemFormSet,
    extra=0,
    min_num=1,
    validate_min=True,
    max_num=50,
    validate_max=True,
    can_delete=False,
    error_messages={
        'too_few_forms': 'Adicione pelo menos um item à requisição.',
        'too_many_forms': 'A requisição pode ter no máximo 50 itens.',
    },
)


class RejectForm(forms.Form):
    reason = forms.CharField(
        label='Motivo da recusa',
        widget=forms.Textarea(attrs={
            'rows': 3,
            'placeholder': 'Explique ao gestor por que o pedido foi recusado',
        }),
        max_length=1000,
    )

    def clean_reason(self):
        reason = self.cleaned_data['reason'].strip()
        if not reason:
            raise ValidationError('Informe o motivo da recusa.')
        return reason


class HistoryFilterForm(forms.Form):
    manager = forms.ModelChoiceField(
        label='Gestor',
        queryset=Manager.objects.all(),
        required=False,
        empty_label='Todos',
    )
    department = forms.ModelChoiceField(
        label='Setor',
        queryset=Department.objects.all(),
        required=False,
        empty_label='Todos',
    )
    product = forms.ModelChoiceField(
        label='Produto',
        queryset=Product.objects.all(),
        required=False,
        empty_label='Todos',
    )
    date = forms.DateField(
        label='Dia',
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        input_formats=['%Y-%m-%d', '%d/%m/%Y'],
    )
    status = forms.ChoiceField(
        label='Status',
        required=False,
        choices=[('', 'Todos')] + Requisition.Status.choices,
    )

    def filter_queryset(self, queryset):
        """Apply every filled filter (AND). Invalid values are ignored."""
        if not self.is_valid():
            return queryset
        data = self.cleaned_data
        if data.get('manager'):
            queryset = queryset.filter(manager=data['manager'])
        if data.get('department'):
            queryset = queryset.filter(department=data['department'])
        if data.get('product'):
            queryset = queryset.filter(
                items__product=data['product'],
            ).distinct()
        if data.get('date'):
            queryset = queryset.filter(created_at__date=data['date'])
        if data.get('status'):
            queryset = queryset.filter(status=data['status'])
        return queryset

    @property
    def has_filters(self):
        return self.is_valid() and any(self.cleaned_data.values())
