from django import forms
from django.core.exceptions import ValidationError

from .models import Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'code',
            'name',
            'unit',
            'quantity',
            'min_quantity',
            'is_active',
        ]
        widgets = {
            'code': forms.TextInput(attrs={'placeholder': 'Opcional'}),
            'quantity': forms.NumberInput(attrs={'min': 0}),
            'min_quantity': forms.NumberInput(attrs={'min': 0}),
        }
        help_texts = {
            'min_quantity': 'Abaixo ou igual a este valor o produto aparece '
                            'como estoque baixo.',
            'is_active': 'Produtos inativos não aparecem em novas '
                         'requisições.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            # Also sends the balance the user saw, so clean_quantity() can
            # tell a real change from a stale form.
            self.fields['quantity'].show_hidden_initial = True

    def clean_quantity(self):
        """Never overwrite a balance that changed after the form opened.

        Must run in the same transaction that loaded the instance.
        """
        quantity = self.cleaned_data['quantity']
        if not self.instance.pk:
            return quantity
        current = self.instance.quantity
        seen = self.data.get(self.add_initial_prefix('quantity'))
        if seen == str(quantity):
            return current
        if seen != str(current):
            raise ValidationError(
                f'O saldo mudou para {current} depois que esta página foi '
                'aberta. Abra o produto novamente para ajustar a quantidade.'
            )
        return quantity

    def clean_code(self):
        code = (self.cleaned_data.get('code') or '').strip()
        return code or None

    def clean_name(self):
        return ' '.join(self.cleaned_data['name'].split())


class ProductSearchForm(forms.Form):
    STOCK_CHOICES = [
        ('', 'Todos'),
        ('low', 'Estoque baixo'),
        ('inactive', 'Inativos'),
    ]

    q = forms.CharField(
        label='Buscar',
        required=False,
        widget=forms.SearchInput(attrs={
            'placeholder': 'Nome ou código',
        }),
    )
    stock = forms.ChoiceField(
        label='Situação',
        required=False,
        choices=STOCK_CHOICES,
    )
