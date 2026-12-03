from rest_framework.permissions import BasePermission, SAFE_METHODS


class PrescriptionPermission(BasePermission):

    def has_permission(self, request, view):
        user = request.user

        return (
            user
            and user.is_authenticated
            and user.is_active
            and user.role in ["ADMIN", "DOCTOR", "PATIENT"]
        )

    def has_object_permission(self, request, view, obj):
        user = request.user

        if request.method in SAFE_METHODS:
            if user.is_superuser or user.role == "ADMIN":
                return True

            if user.role == "DOCTOR":
                return obj.prescribed_by_id == user.id

            if user.role == "PATIENT":
                return (
                    obj.medical_record.appointment.patient.user_id
                    == user.id
                )

            return False

        # Only the prescribing doctor can cancel their prescription.
        return (
            user.role == "DOCTOR"
            and obj.prescribed_by_id == user.id
        )