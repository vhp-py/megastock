from django.contrib import admin
from django.urls import include, path

from core.views import DashboardView

admin.site.site_header = 'MegaStock — Administração'
admin.site.site_title = 'MegaStock'
admin.site.index_title = 'Cadastros'

urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),
    path('', include('accounts.urls')),
    path('', include('requisitions.urls')),
    path('produtos/', include('inventory.urls')),
    path('notificacoes/', include('notifications.urls')),
    path('admin/', admin.site.urls),
]
