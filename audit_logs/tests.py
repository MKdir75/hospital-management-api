from django.core.exceptions import ValidationError
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from .models import AuditLog
from .services import AuditLogService


class AuditLogTests(APITestCase):

    def setUp(self):
        self.admin_user = User.objects.create_user(
            username="audit_admin",
            email="audit_admin@example.com",
            password="StrongPassword@123",
            role="ADMIN",
        )

        self.doctor_user = User.objects.create_user(
            username="audit_doctor",
            email="audit_doctor@example.com",
            password="StrongPassword@123",
            role="DOCTOR",
        )

        self.audit_log = AuditLogService.record(
            actor=self.doctor_user,
            action=AuditLog.Action.CREATE,
            target_model="Appointment",
            object_id=101,
            description="Appointment created.",
            metadata={"source": "test"},
        )

    def test_audit_log_is_created(self):
        self.assertEqual(AuditLog.objects.count(), 1)
        self.assertEqual(
            self.audit_log.target_model,
            "Appointment",
        )

    def test_audit_log_cannot_be_updated(self):
        self.audit_log.description = "Modified description."

        with self.assertRaises(ValidationError):
            self.audit_log.save()

    def test_audit_log_cannot_be_deleted(self):
        with self.assertRaises(ValidationError):
            self.audit_log.delete()

    def test_admin_can_list_audit_logs(self):
        self.client.force_authenticate(user=self.admin_user)

        response = self.client.get("/api/audit-logs/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_doctor_cannot_list_audit_logs(self):
        self.client.force_authenticate(user=self.doctor_user)

        response = self.client.get("/api/audit-logs/")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_user_cannot_list_audit_logs(self):
        response = self.client.get("/api/audit-logs/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)