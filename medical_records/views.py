from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import MedicalRecord
from .serializers import (
    MedicalRecordSerializer,
    MedicalRecordCreateSerializer,
    MedicalRecordUpdateSerializer,
)
from .permissions import MedicalRecordAccessPermission


class MedicalRecordListCreateView(generics.ListCreateAPIView):

    permission_classes = [
        IsAuthenticated,
        MedicalRecordAccessPermission,
    ]

    def get_queryset(self):

        user = self.request.user

        queryset = (
            MedicalRecord.objects
            .select_related(
                "appointment__patient__user",
                "appointment__doctor__user",
                "created_by",
            )
        )

        if user.is_superuser or user.role == "ADMIN":
            return queryset

        if user.role == "DOCTOR":
            return queryset.filter(
                appointment__doctor__user=user
            )

        if user.role == "PATIENT":
            return queryset.filter(
                appointment__patient__user=user
            )

        return queryset.none()

    def get_serializer_class(self):

        if self.request.method == "POST":
            return MedicalRecordCreateSerializer

        return MedicalRecordSerializer


class MedicalRecordDetailView(generics.RetrieveUpdateAPIView):

    permission_classes = [
        IsAuthenticated,
        MedicalRecordAccessPermission,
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
            MedicalRecord.objects
            .select_related(
                "appointment__patient__user",
                "appointment__doctor__user",
                "created_by",
            )
        )

        if user.is_superuser or user.role == "ADMIN":
            return queryset

        if user.role == "DOCTOR":
            return queryset.filter(
                appointment__doctor__user=user
            )

        if user.role == "PATIENT":
            return queryset.filter(
                appointment__patient__user=user
            )

        return queryset.none()

    def get_serializer_class(self):

        if self.request.method == "PATCH":
            return MedicalRecordUpdateSerializer

        return MedicalRecordSerializer
