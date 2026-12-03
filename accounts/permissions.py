
from rest_framework.permissions import BasePermission


class IsRole(BasePermission):
    """
    Base permission class for hospital role-based access.
    """

    allowed_roles = ()

    def has_permission(self, request, view):

        user = request.user

        if not user or not user.is_authenticated:
            return False

        if not user.is_active:
            return False

        if user.is_superuser:
            return True

        return user.role in self.allowed_roles


class IsAdmin(IsRole):
    allowed_roles = ("ADMIN",)


class IsDoctor(IsRole):
    allowed_roles = ("DOCTOR",)


class IsReceptionist(IsRole):
    allowed_roles = ("RECEPTIONIST",)


class IsPatient(IsRole):
    allowed_roles = ("PATIENT",)


class IsAdminOrDoctor(IsRole):
    allowed_roles = ("ADMIN", "DOCTOR")


class IsAdminOrReceptionist(IsRole):
    allowed_roles = ("ADMIN", "RECEPTIONIST")


class IsMedicalStaff(IsRole):
    allowed_roles = ("ADMIN", "DOCTOR", "RECEPTIONIST")
