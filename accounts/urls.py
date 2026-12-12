from django.contrib.auth.views import LogoutView
from django.urls import path

from .views import MegaStockLoginView

urlpatterns = [
    path('login/', MegaStockLoginView.as_view(), name='login'),
    path('sair/', LogoutView.as_view(), name='logout'),
]
