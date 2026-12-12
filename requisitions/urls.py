from django.urls import path

from . import views

app_name = 'requisitions'

urlpatterns = [
    path(
        'requisicoes/nova/',
        views.RequisitionCreateView.as_view(),
        name='create',
    ),
    path(
        'requisicoes/<int:pk>/',
        views.RequisitionDetailView.as_view(),
        name='detail',
    ),
    path(
        'requisicoes/<int:pk>/aceitar/',
        views.RequisitionApproveView.as_view(),
        name='approve',
    ),
    path(
        'requisicoes/<int:pk>/recusar/',
        views.RequisitionRejectView.as_view(),
        name='reject',
    ),
    path(
        'historico/',
        views.RequisitionHistoryView.as_view(),
        name='history',
    ),
    path(
        'historico/exportar/',
        views.RequisitionExportView.as_view(),
        name='export',
    ),
]
