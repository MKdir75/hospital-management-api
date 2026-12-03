from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Doctor
from .serializers import DoctorSerializer, DoctorCreateSerializer
from .permissions import DoctorManagementPermission


class DoctorListCreateView(generics.ListCreateAPIView):

    permission_classes = [
        IsAuthenticated,
        DoctorManagementPermission,
    ]

    def get_queryset(self):
        return (
            Doctor.objects
            .select_related("user")
            .filter(user__is_active=True)
        )

    def get_serializer_class(self):

        if self.request.method == "POST":
            return DoctorCreateSerializer

        return DoctorSerializer


class DoctorDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = DoctorSerializer

    permission_classes = [
        IsAuthenticated,
        DoctorManagementPermission,
    ]

    http_method_names = [
        "get",
        "patch",
        "head",
        "options",
    ]

    def get_queryset(self):
        return (
            Doctor.objects
            .select_related("user")
            .filter(user__is_active=True)
        )
