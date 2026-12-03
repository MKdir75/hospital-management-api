from django.contrib import admin

from .models import Appointment, DoctorAvailability


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "patient",
        "doctor",
        "start_at",
        "end_at",
        "status",
        "created_at",
    ]

    list_filter = [
        "status",
        "start_at",
        "doctor__specialization",
    ]

    search_fields = [
        "patient__user__email",
        "patient__user__username",
        "doctor__user__email",
        "doctor__user__username",
    ]

    readonly_fields = [
        "created_by",
        "created_at",
        "updated_at",
    ]

    ordering = ["-start_at"]

    list_per_page = 25


@admin.register(DoctorAvailability)
class DoctorAvailabilityAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "doctor",
        "weekday",
        "start_time",
        "end_time",
        "is_active",
    ]

    list_filter = [
        "weekday",
        "is_active",
        "doctor__specialization",
    ]

    search_fields = [
        "doctor__user__email",
        "doctor__user__username",
        "doctor__license_number",
    ]

    list_per_page = 25
