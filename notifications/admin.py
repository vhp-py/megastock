from django.contrib import admin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['message', 'requisition', 'is_read', 'created_at']
    list_filter = ['is_read']
    list_select_related = ['requisition']
    readonly_fields = ['requisition', 'read_at', 'read_by', 'created_at']
