from datetime import date

from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework.test import APITestCase
from rest_framework import status

from .models import Patient

User = get_user_model()


class PatientAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_superuser(
            email="admin@hospital.com",
            username="admin",
            password="StrongPassword@2026",
        )

        self.patient_user = User.objects.create_user(
            email="patient@hospital.com",
            username="patient",
            password="StrongPassword@2026",
            role=User.Role.PATIENT,
        )

        self.patient = Patient.objects.create(
            user=self.patient_user,
            date_of_birth=date(1998, 5, 10),
            gender=Patient.Gender.MALE,
            blood_group=Patient.BloodGroup.B_POSITIVE,
            address="Dhaka, Bangladesh",
            emergency_contact_name="Emergency Contact",
            emergency_contact_phone="+8801712345678",
        )

        self.list_url = reverse("patients:patient-list-create")
        self.detail_url = reverse(
            "patients:patient-detail",
            kwargs={"pk": self.patient.pk},
        )

    def test_admin_can_list_patients(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_patient_can_view_own_profile(self):
        self.client.force_authenticate(user=self.patient_user)

        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_patient_cannot_view_another_patient(self):
        another_user = User.objects.create_user(
            email="another@hospital.com",
            username="another",
            password="StrongPassword@2026",
            role=User.Role.PATIENT,
        )

        self.client.force_authenticate(user=another_user)

        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_unauthenticated_user_cannot_list_patients(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
