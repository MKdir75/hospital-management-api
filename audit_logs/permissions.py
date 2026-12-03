from rest_framework.permissions import BasePermission


class AuditLogPermission(BasePermission):

    def has_permission(self, request, view):
        user = request.user

        return (
            user
            and user.is_authenticated
            and user.is_active
            and (
                user.is_superuser
                or user.role == "ADMIN"
            )
        )

    def has_object_permission(self, request, view, obj):
        user = request.user

        return (
            user.is_superuser
            or user.role == "ADMIN"
        )