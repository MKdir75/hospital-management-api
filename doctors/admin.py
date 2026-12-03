from django.contrib import admin

from .models import Doctor


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "user",
        "specialization",
        "license_number",
        "experience_years",
        "consultation_fee",
        "is_available",
    ]

    list_filter = [
        "specialization",
        "is_available",
    ]

    search_fields = [
        "user__email",
        "user__username",
        "user__first_name",
        "user__last_name",
        "license_number",
    ]

    readonly_fields = [
        "created_at",
        "updated_at",
    ]

    ordering = ["user__first_name"]

    list_per_page = 25
