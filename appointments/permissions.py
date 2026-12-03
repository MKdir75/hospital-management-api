from rest_framework.permissions import BasePermission, SAFE_METHODS


class AppointmentAccessPermission(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user or not user.is_authenticated or not user.is_active:
            return False

        if user.role not in [
            "ADMIN",
            "DOCTOR",
            "RECEPTIONIST",
            "PATIENT",
        ]:
            return False

        if request.method in SAFE_METHODS:
            return True

        if request.method == "POST":
            return user.role in [
                "ADMIN",
                "RECEPTIONIST",
                "PATIENT",
            ] or user.is_superuser

        if request.method == "PATCH":
            return True

        return False

    def has_object_permission(self, request, view, obj):

        user = request.user

        if user.is_superuser or user.role in [
            "ADMIN",
            "RECEPTIONIST",
        ]:
            return True

        if user.role == "DOCTOR":
            return obj.doctor.user_id == user.id

        if user.role == "PATIENT":
            return obj.patient.user_id == user.id

        return False


class AvailabilityManagementPermission(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user or not user.is_authenticated or not user.is_active:
            return False

        if request.method in SAFE_METHODS:
            return user.role in [
                "ADMIN",
                "DOCTOR",
                "RECEPTIONIST",
                "PATIENT",
            ]

        return (
            user.is_superuser
            or user.role in ["ADMIN", "RECEPTIONIST"]
        )
