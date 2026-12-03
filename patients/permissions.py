from rest_framework.permissions import BasePermission, SAFE_METHODS


class PatientAccessPermission(BasePermission):
    """
    Admin and Receptionist can manage patients.
    Doctors can only read patient profiles.
    Patients can access and update their own profiles.
    """

    def has_permission(self, request, view):
        user = request.user

        if not (
            user
            and user.is_authenticated
            and user.is_active
        ):
            return False

        # Only Admin and Receptionist can create patients.
        if request.method == "POST":
            return (
                user.is_superuser
                or user.role in ["ADMIN", "RECEPTIONIST"]
            )

        # Authenticated hospital roles can perform safe requests.
        if request.method in SAFE_METHODS:
            return user.role in [
                "ADMIN",
                "DOCTOR",
                "RECEPTIONIST",
                "PATIENT",
            ]

        # Admin, Receptionist and Patient may attempt updates.
        if request.method == "PATCH":
            return (
                user.is_superuser
                or user.role in [
                    "ADMIN",
                    "RECEPTIONIST",
                    "PATIENT",
                ]
            )

        return False

    def has_object_permission(self, request, view, obj):
        user = request.user

        if user.is_superuser or user.role == "ADMIN":
            return True

        if user.role == "RECEPTIONIST":
            return True

        if user.role == "DOCTOR":
            return request.method in SAFE_METHODS

        if user.role == "PATIENT":
            return obj.user_id == user.id

        return False
