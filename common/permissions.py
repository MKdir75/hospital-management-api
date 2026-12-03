from rest_framework.permissions import BasePermission


class IsAuthenticatedAndActive(BasePermission):

    def has_permission(self, request, view):
        user = request.user

        return (
            user
            and user.is_authenticated
            and user.is_active
        )


class HasRole(BasePermission):

    allowed_roles = ()

    def has_permission(self, request, view):
        user = request.user

        return (
            user
            and user.is_authenticated
            and user.is_active
            and (
                user.is_superuser
                or user.role in self.allowed_roles
            )
        )


class IsAdmin(HasRole):
    allowed_roles = ("ADMIN",)


class IsDoctor(HasRole):
    allowed_roles = ("DOCTOR",)


class IsPatient(HasRole):
    allowed_roles = ("PATIENT",)


class IsReceptionist(HasRole):
    allowed_roles = ("RECEPTIONIST",)


class IsAdminOrReceptionist(HasRole):
    allowed_roles = ("ADMIN", "RECEPTIONIST")


class IsDoctorOrAdmin(HasRole):
    allowed_roles = ("DOCTOR", "ADMIN")