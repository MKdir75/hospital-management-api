from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import AuditLog
from .permissions import AuditLogPermission
from .serializers import AuditLogSerializer


class AuditLogListView(generics.ListAPIView):

    serializer_class = AuditLogSerializer

    permission_classes = [
        IsAuthenticated,
        AuditLogPermission,
    ]

    queryset = AuditLog.objects.select_related("actor").all()


class AuditLogDetailView(generics.RetrieveAPIView):

    serializer_class = AuditLogSerializer

    permission_classes = [
        IsAuthenticated,
        AuditLogPermission,
    ]

    queryset = AuditLog.objects.select_related("actor").all()