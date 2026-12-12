from django.contrib import admin

from .models import Requisition, RequisitionItem


class RequisitionItemInline(admin.TabularInline):
    model = RequisitionItem
    extra = 0
    autocomplete_fields = ['product']


@admin.register(Requisition)
class RequisitionAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'created_at',
        'manager',
        'department',
        'employee_name',
        'status',
    ]
    list_filter = ['status', 'department', 'manager']
    search_fields = ['employee_name', 'manager__name']
    date_hierarchy = 'created_at'
    list_select_related = ['manager', 'department']
    inlines = [RequisitionItemInline]
    # Status changes must go through the app so stock is always deducted
    # by requisitions.services (RN04 to RN07).
    readonly_fields = [
        'status',
        'created_by',
        'reviewed_by',
        'reviewed_at',
        'rejection_reason',
        'created_at',
        'updated_at',
    ]

    def has_change_permission(self, request, obj=None):
        if obj is not None and not obj.is_pending:
            return False
        return super().has_change_permission(request, obj)

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
