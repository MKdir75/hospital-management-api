from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Prescription
from .permissions import PrescriptionPermission
from .serializers import (
    PrescriptionSerializer,
    PrescriptionCreateSerializer,
    PrescriptionCancelSerializer,
)
from .services import PrescriptionService


def get_prescription_queryset(user):

    queryset = Prescription.objects.select_related(
        "medical_record__appointment__patient__user",
        "medical_record__appointment__doctor__user",
        "prescribed_by",
    ).prefetch_related("items")

    if user.is_superuser or user.role == "ADMIN":
        return queryset

    if user.role == "DOCTOR":
        return queryset.filter(prescribed_by=user)

    if user.role == "PATIENT":
        return queryset.filter(
            medical_record__appointment__patient__user=user
        )

    return queryset.none()


class PrescriptionListCreateView(generics.ListCreateAPIView):

    permission_classes = [
        IsAuthenticated,
        PrescriptionPermission,
    ]

    def get_queryset(self):
        return get_prescription_queryset(self.request.user)

    def get_serializer_class(self):
        if self.request.method == "POST":
            return PrescriptionCreateSerializer

        return PrescriptionSerializer


class PrescriptionDetailView(generics.RetrieveAPIView):

    serializer_class = PrescriptionSerializer

    permission_classes = [
        IsAuthenticated,
        PrescriptionPermission,
    ]

    def get_queryset(self):
        return get_prescription_queryset(self.request.user)


class PrescriptionCancelView(APIView):

    permission_classes = [
        IsAuthenticated,
        PrescriptionPermission,
    ]

    def post(self, request, pk):

        prescription = get_object_or_404(
            get_prescription_queryset(request.user),
            pk=pk,
        )

        self.check_object_permissions(request, prescription)

        serializer = PrescriptionCancelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        prescription = PrescriptionService.cancel_prescription(
            prescription=prescription,
            user=request.user,
            reason=serializer.validated_data["cancellation_reason"],
        )

        return Response(
            PrescriptionSerializer(prescription).data,
            status=status.HTTP_200_OK,
        )