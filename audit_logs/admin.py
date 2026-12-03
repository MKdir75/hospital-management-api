from django.contrib import admin

from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "actor",
        "action",
        "target_model",
        "object_id",
        "ip_address",
        "created_at",
    ]

    list_filter = [
        "action",
        "target_model",
        "created_at",
    ]

    search_fields = [
        "actor__email",
        "target_model",
        "object_id",
        "description",
    ]

    readonly_fields = [
        "actor",
        "action",
        "target_model",
        "object_id",
        "description",
        "metadata",
        "ip_address",
        "user_agent",
        "created_at",
    ]

    ordering = ["-created_at"]

    list_per_page = 50

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return super().has_view_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        return False