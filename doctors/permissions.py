from rest_framework.permissions import BasePermission, SAFE_METHODS


class DoctorManagementPermission(BasePermission):
    """
    All authenticated users can view doctor profiles.

    Only ADMIN and RECEPTIONIST can create, update,
    or delete doctor profiles.
    """

    def has_permission(self, request, view):

        user = request.user

        if not user or not user.is_authenticated or not user.is_active:
            return False

        if request.method in SAFE_METHODS:
            return True

        return (
            user.is_superuser
            or user.role in ["ADMIN", "RECEPTIONIST"]
        )

    def has_object_permission(self, request, view, obj):

        user = request.user

        if request.method in SAFE_METHODS:
            return True

        return (
            user.is_superuser
            or user.role in ["ADMIN", "RECEPTIONIST"]
        )
