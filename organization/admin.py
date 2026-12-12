from django.contrib import admin

from .models import Department, Manager


class ManagerInline(admin.TabularInline):
    model = Manager
    extra = 0
    fields = ['name', 'user', 'is_active']
    autocomplete_fields = ['user']


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']
    inlines = [ManagerInline]


@admin.register(Manager)
class ManagerAdmin(admin.ModelAdmin):
    list_display = ['name', 'department', 'user', 'is_active']
    list_filter = ['is_active', 'department']
    list_editable = ['is_active']
    search_fields = ['name', 'user__username']
    autocomplete_fields = ['user']
    list_select_related = ['department', 'user']
