from django import forms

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
