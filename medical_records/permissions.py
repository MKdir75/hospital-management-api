from rest_framework.permissions import BasePermission, SAFE_METHODS


class MedicalRecordAccessPermission(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user or not user.is_authenticated or not user.is_active:
            return False

        if user.is_superuser:
            return request.method in SAFE_METHODS

        if user.role in ["ADMIN", "DOCTOR", "PATIENT"]:
            if request.method in SAFE_METHODS:
                return True

        if request.method == "POST":
            return user.role == "DOCTOR"

        if request.method in ["PUT", "PATCH"]:
            return user.role == "DOCTOR"

        return False

    def has_object_permission(self, request, view, obj):

        user = request.user

        if user.is_superuser or user.role == "ADMIN":
            return request.method in SAFE_METHODS

        if user.role == "DOCTOR":
            return obj.appointment.doctor.user_id == user.id

        if user.role == "PATIENT":
            return (
                request.method in SAFE_METHODS
                and obj.appointment.patient.user_id == user.id
            )

        return False
