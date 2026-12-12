from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LoginView


class UsernameAuthenticationForm(AuthenticationForm):
    """Native login form (username + password) with friendlier labels."""

    error_messages = {
        'invalid_login': 'Usuário ou senha incorretos. Verifique e tente '
                         'novamente.',
        'inactive': 'Este usuário está inativo. Procure o administrador.',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Usuário'
        self.fields['username'].widget.attrs.update({
            'placeholder': 'Usuario',
            'autocapitalize': 'none',
        })
        self.fields['password'].widget.attrs['placeholder'] = '••••••••'


class MegaStockLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = UsernameAuthenticationForm
    redirect_authenticated_user = True
