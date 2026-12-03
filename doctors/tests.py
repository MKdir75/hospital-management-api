from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Doctor

User = get_user_model()


class DoctorAPITests(APITestCase):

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

        self.doctor_user = User.objects.create_user(
            email="doctor@hospital.com",
            username="doctor",
            password="StrongPassword@2026",
            role=User.Role.DOCTOR,
        )

        self.doctor = Doctor.objects.create(
            user=self.doctor_user,
            specialization="Cardiology",
            license_number="DOC-10001",
            qualification="MBBS, MD",
            experience_years=10,
            consultation_fee=Decimal("800.00"),
            bio="Experienced cardiologist.",
        )

        self.list_url = reverse("doctors:doctor-list-create")

        self.detail_url = reverse(
            "doctors:doctor-detail",
            kwargs={"pk": self.doctor.pk},
        )

    def test_authenticated_patient_can_list_doctors(self):

        self.client.force_authenticate(user=self.patient_user)

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_authenticated_patient_can_view_doctor(self):

        self.client.force_authenticate(user=self.patient_user)

        response = self.client.get(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_admin_can_create_doctor(self):

        self.client.force_authenticate(user=self.admin)

        payload = {
            "email": "newdoctor@hospital.com",
            "username": "newdoctor",
            "password": "StrongPassword@2026",
            "first_name": "John",
            "last_name": "Doe",
            "specialization": "Neurology",
            "license_number": "DOC-10002",
            "qualification": "MBBS, FCPS",
            "experience_years": 8,
            "consultation_fee": "1000.00",
            "bio": "Neurology specialist.",
            "is_available": True,
        }

        response = self.client.post(
            self.list_url,
            payload,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertTrue(
            User.objects.filter(
                email="newdoctor@hospital.com",
                role=User.Role.DOCTOR,
            ).exists()
        )

    def test_patient_cannot_create_doctor(self):

        self.client.force_authenticate(user=self.patient_user)

        response = self.client.post(
            self.list_url,
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_patient_cannot_update_doctor(self):

        self.client.force_authenticate(user=self.patient_user)

        response = self.client.patch(
            self.detail_url,
            {"consultation_fee": "500.00"},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_unauthenticated_user_cannot_list_doctors(self):

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
