from datetime import datetime, time, timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from patients.models import Patient
from doctors.models import Doctor

from .models import Appointment, DoctorAvailability

User = get_user_model()


class AppointmentAPITests(APITestCase):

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

        self.patient = Patient.objects.create(
            user=self.patient_user,
            date_of_birth="1998-05-10",
            gender=Patient.Gender.MALE,
            address="Dhaka, Bangladesh",
            emergency_contact_name="Emergency Contact",
            emergency_contact_phone="+8801712345678",
        )

        self.doctor = Doctor.objects.create(
            user=self.doctor_user,
            specialization="Cardiology",
            license_number="DOC-APPT-10001",
            qualification="MBBS, MD",
            experience_years=10,
            consultation_fee="800.00",
            is_available=True,
        )

        self.appointment_date = timezone.localdate() + timedelta(days=7)

        DoctorAvailability.objects.create(
            doctor=self.doctor,
            weekday=self.appointment_date.weekday(),
            start_time=time(9, 0),
            end_time=time(17, 0),
            is_active=True,
        )

        self.start_at = timezone.make_aware(
            datetime.combine(
                self.appointment_date,
                time(10, 0),
            )
        )

        self.end_at = timezone.make_aware(
            datetime.combine(
                self.appointment_date,
                time(10, 30),
            )
        )

        self.list_url = reverse(
            "appointments:appointment-list-create"
        )

        self.payload = {
            "patient_id": self.patient.id,
            "doctor_id": self.doctor.id,
            "start_at": self.start_at.isoformat(),
            "end_at": self.end_at.isoformat(),
            "reason": "Regular heart checkup",
        }

    def test_patient_can_book_own_appointment(self):

        self.client.force_authenticate(
            user=self.patient_user
        )

        response = self.client.post(
            self.list_url,
            self.payload,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertEqual(
            Appointment.objects.count(),
            1,
        )

    def test_patient_cannot_book_for_another_patient(self):

        another_user = User.objects.create_user(
            email="another@hospital.com",
            username="another",
            password="StrongPassword@2026",
            role=User.Role.PATIENT,
        )

        another_patient = Patient.objects.create(
            user=another_user,
            date_of_birth="1997-01-01",
            gender=Patient.Gender.FEMALE,
            address="Dhaka, Bangladesh",
            emergency_contact_name="Emergency Contact",
            emergency_contact_phone="+8801712345679",
        )

        self.client.force_authenticate(
            user=self.patient_user
        )

        payload = {
            **self.payload,
            "patient_id": another_patient.id,
        }

        response = self.client.post(
            self.list_url,
            payload,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_doctor_cannot_have_overlapping_appointments(self):

        self.client.force_authenticate(
            user=self.patient_user
        )

        first_response = self.client.post(
            self.list_url,
            self.payload,
            format="json",
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_201_CREATED,
        )

        overlapping_payload = {
            **self.payload,
            "start_at": (
                self.start_at + timedelta(minutes=15)
            ).isoformat(),
            "end_at": (
                self.end_at + timedelta(minutes=15)
            ).isoformat(),
        }

        second_response = self.client.post(
            self.list_url,
            overlapping_payload,
            format="json",
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_patient_can_only_see_own_appointments(self):

        self.client.force_authenticate(
            user=self.patient_user
        )

        self.client.post(
            self.list_url,
            self.payload,
            format="json",
        )

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["count"],
            1,
        )

    def test_patient_can_cancel_own_appointment(self):

        self.client.force_authenticate(
            user=self.patient_user
        )

        create_response = self.client.post(
            self.list_url,
            self.payload,
            format="json",
        )

        appointment_id = create_response.data["id"]

        detail_url = reverse(
            "appointments:appointment-detail",
            kwargs={"pk": appointment_id},
        )

        response = self.client.patch(
            detail_url,
            {
                "status": Appointment.Status.CANCELLED,
                "cancellation_reason": "Personal reason",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["status"],
            Appointment.Status.CANCELLED,
        )

    def test_patient_cannot_cancel_without_reason(self):

        self.client.force_authenticate(
            user=self.patient_user
        )

        create_response = self.client.post(
            self.list_url,
            self.payload,
            format="json",
        )

        appointment_id = create_response.data["id"]

        detail_url = reverse(
            "appointments:appointment-detail",
            kwargs={"pk": appointment_id},
        )

        response = self.client.patch(
            detail_url,
            {
                "status": Appointment.Status.CANCELLED,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_unauthenticated_user_cannot_book(self):

        response = self.client.post(
            self.list_url,
            self.payload,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_admin_can_list_appointments(self):

        self.client.force_authenticate(
            user=self.admin
        )

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )
