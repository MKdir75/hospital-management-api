from django.contrib import admin

from .models import Prescription, PrescriptionItem


class PrescriptionItemInline(admin.TabularInline):
    model = PrescriptionItem
    extra = 0
    can_delete = False
    readonly_fields = [
        "medicine_name",
        "dosage",
        "route",
        "frequency",
        "duration",
        "quantity",
        "instructions",
    ]

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "medical_record",
        "prescribed_by",
        "status",
        "valid_until",
        "created_at",
    ]

    list_filter = [
        "status",
        "created_at",
        "valid_until",
    ]

    search_fields = [
        "medical_record__appointment__patient__user__email",
        "medical_record__appointment__doctor__user__email",
        "items__medicine_name",
    ]

    readonly_fields = [
        "medical_record",
        "prescribed_by",
        "instructions",
        "valid_until",
        "status",
        "cancellation_reason",
        "cancelled_at",
        "created_at",
        "updated_at",
    ]

    inlines = [PrescriptionItemInline]

    ordering = ["-created_at"]

    list_per_page = 25

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return super().has_view_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        return False