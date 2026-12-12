from django.urls import path

from . import views

app_name = 'notifications'

urlpatterns = [
    path('', views.NotificationListView.as_view(), name='list'),
    path(
        'contador/',
        views.NotificationCountView.as_view(),
        name='count',
    ),
    path(
        '<int:pk>/lida/',
        views.NotificationReadView.as_view(),
        name='read',
    ),
    path(
        'lidas/',
        views.NotificationReadAllView.as_view(),
        name='read_all',
    ),
]
