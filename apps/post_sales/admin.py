from django.contrib import admin

from apps.post_sales.models import ServiceOrder, ServiceOrderHistory, ServiceOrderLine


@admin.register(ServiceOrder)
class ServiceOrderAdmin(admin.ModelAdmin):
    list_display = ("number", "branch", "customer", "vehicle", "responsible", "status", "total_cost")
    list_filter = ("status", "branch")
    search_fields = ("number", "customer__first_name", "customer__last_name", "vehicle__vin", "vehicle__plate")
    readonly_fields = ("total_cost", "created_by", "started_at", "completed_at")


@admin.register(ServiceOrderLine)
class ServiceOrderLineAdmin(admin.ModelAdmin):
    list_display = ("order", "line_type", "description", "quantity", "unit_cost", "total_cost")
    readonly_fields = ("total_cost",)


@admin.register(ServiceOrderHistory)
class ServiceOrderHistoryAdmin(admin.ModelAdmin):
    list_display = ("order", "previous_status", "new_status", "changed_by", "created_at")
    readonly_fields = tuple(field.name for field in ServiceOrderHistory._meta.fields)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
