"""ES: Administración de solo apoyo para citas; los flujos viven en servicios autorizados.

EN: Support-only appointment administration; authorized services own business flows.
"""

from django.contrib import admin

from apps.appointments.models import (
    AppointmentAvailability,
    AppointmentContact,
    AppointmentHistory,
    AppointmentRequest,
    AppointmentType,
)


@admin.register(AppointmentType)
class AppointmentTypeAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "duration_minutes", "default_capacity", "is_active"]
    list_filter = ["is_active", "requires_vehicle"]
    search_fields = ["code", "name"]


@admin.register(AppointmentAvailability)
class AppointmentAvailabilityAdmin(admin.ModelAdmin):
    list_display = ["branch", "appointment_type", "weekday", "starts_at", "ends_at", "capacity", "is_active"]
    list_filter = ["weekday", "is_active", "branch", "appointment_type"]


@admin.register(AppointmentRequest)
class AppointmentRequestAdmin(admin.ModelAdmin):
    list_display = ["public_id", "customer", "appointment_type", "branch", "status", "display_start"]
    list_filter = ["status", "source", "branch", "appointment_type"]
    search_fields = ["public_id", "customer__first_name", "customer__last_name", "customer__email"]
    readonly_fields = ["public_id", "version", "created_at", "updated_at"]


admin.site.register(AppointmentHistory)
admin.site.register(AppointmentContact)
