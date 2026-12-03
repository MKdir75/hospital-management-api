from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Appointment, DoctorAvailability
from .serializers import (
    AppointmentSerializer,
    AppointmentCreateSerializer,
    AppointmentUpdateSerializer,
    DoctorAvailabilitySerializer,
    DoctorAvailabilityCreateSerializer,
)
from .permissions import (
    AppointmentAccessPermission,
    AvailabilityManagementPermission,
)


class AppointmentListCreateView(generics.ListCreateAPIView):

    permission_classes = [
        IsAuthenticated,
        AppointmentAccessPermission,
    ]

    def get_queryset(self):

        user = self.request.user

        queryset = (
            Appointment.objects
            .select_related(
                "patient__user",
                "doctor__user",
                "created_by",
            )
        )

        if user.is_superuser or user.role in ["ADMIN", "RECEPTIONIST"]:
            return queryset

        if user.role == "DOCTOR":
            return queryset.filter(doctor__user=user)

        if user.role == "PATIENT":
            return queryset.filter(patient__user=user)

        return queryset.none()

    def get_serializer_class(self):

        if self.request.method == "POST":
            return AppointmentCreateSerializer

        return AppointmentSerializer


class AppointmentDetailView(generics.RetrieveUpdateAPIView):

    permission_classes = [
        IsAuthenticated,
        AppointmentAccessPermission,
    ]

    http_method_names = [
        "get",
        "patch",
        "head",
        "options",
    ]

    def get_queryset(self):

        user = self.request.user

        queryset = (
            Appointment.objects
            .select_related(
                "patient__user",
                "doctor__user",
                "created_by",
            )
        )

        if user.is_superuser or user.role in ["ADMIN", "RECEPTIONIST"]:
            return queryset

        if user.role == "DOCTOR":
            return queryset.filter(doctor__user=user)

        if user.role == "PATIENT":
            return queryset.filter(patient__user=user)

        return queryset.none()

    def get_serializer_class(self):

        if self.request.method == "PATCH":
            return AppointmentUpdateSerializer

        return AppointmentSerializer


class DoctorAvailabilityListCreateView(
    generics.ListCreateAPIView
):

    permission_classes = [
        IsAuthenticated,
        AvailabilityManagementPermission,
    ]

    def get_queryset(self):

        user = self.request.user

        queryset = (
            DoctorAvailability.objects
            .select_related("doctor__user")
            .filter(
                is_active=True,
                doctor__user__is_active=True,
            )
        )

        if user.role == "DOCTOR":
            return queryset.filter(doctor__user=user)

        return queryset

    def get_serializer_class(self):

        if self.request.method == "POST":
            return DoctorAvailabilityCreateSerializer

        return DoctorAvailabilitySerializer
