from django.contrib import admin

from .models import MedicalRecord


@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "appointment",
        "created_by",
        "follow_up_date",
        "created_at",
    ]

    list_filter = [
        "created_at",
        "follow_up_date",
    ]

    search_fields = [
        "appointment__patient__user__email",
        "appointment__patient__user__username",
        "appointment__doctor__user__email",
        "appointment__doctor__user__username",
        "diagnosis",
    ]

    readonly_fields = [
        "appointment",
        "created_by",
        "chief_complaint",
        "symptoms",
        "diagnosis",
        "examination",
        "treatment_plan",
        "medications",
        "notes",
        "follow_up_date",
        "created_at",
        "updated_at",
    ]

    ordering = ["-created_at"]
    list_per_page = 25

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
