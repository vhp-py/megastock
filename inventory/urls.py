from django.urls import path

from . import views

app_name = 'inventory'

urlpatterns = [
    path('', views.ProductListView.as_view(), name='list'),
    path('novo/', views.ProductCreateView.as_view(), name='create'),
    path(
        '<int:pk>/editar/',
        views.ProductUpdateView.as_view(),
        name='update',
    ),
]
