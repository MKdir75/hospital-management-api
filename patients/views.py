from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Patient
from .serializers import PatientSerializer, PatientCreateSerializer
from .permissions import PatientAccessPermission
from .services import PatientService


class PatientListCreateView(generics.ListCreateAPIView):

    permission_classes = [IsAuthenticated, PatientAccessPermission]

    def get_queryset(self):
        user = self.request.user

        queryset = Patient.objects.select_related("user")

        if user.is_superuser or user.role == "ADMIN":
            return queryset

        if user.role == "RECEPTIONIST":
            return queryset

        if user.role == "DOCTOR":
            return queryset

        return queryset.filter(user=user)

    def get_serializer_class(self):
        if self.request.method == "POST":
            return PatientCreateSerializer

        return PatientSerializer


class PatientDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated, PatientAccessPermission]
    http_method_names = ["get", "patch", "head", "options"]

    def get_queryset(self):
        user = self.request.user

        queryset = Patient.objects.select_related("user")

        if user.is_superuser or user.role in ["ADMIN", "RECEPTIONIST", "DOCTOR"]:
            return queryset

        return queryset.filter(user=user)

    def perform_update(self, serializer):
        PatientService.update_patient(
            serializer.instance,
            serializer.validated_data,
        )
