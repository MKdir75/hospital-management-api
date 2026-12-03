from django.contrib import admin

from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "user",
        "date_of_birth",
        "gender",
        "blood_group",
        "created_at",
    ]

    list_filter = [
        "gender",
        "blood_group",
        "created_at",
    ]

    search_fields = [
        "user__email",
        "user__username",
        "user__first_name",
        "user__last_name",
    ]

    readonly_fields = [
        "created_at",
        "updated_at",
    ]

    ordering = ["-created_at"]

    list_per_page = 25
