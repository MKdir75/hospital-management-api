from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from patients.models import Patient
from doctors.models import Doctor
from appointments.models import Appointment

from .models import MedicalRecord


User = get_user_model()


class MedicalRecordAPITests(APITestCase):

    def setUp(self):

        self.doctor_user = User.objects.create_user(
            email="doctor@hospital.com",
            username="doctor",
            password="StrongPassword@2026",
            role="DOCTOR",
        )

        self.patient_user = User.objects.create_user(
            email="patient@hospital.com",
            username="patient",
            password="StrongPassword@2026",
            role="PATIENT",
        )

        self.other_patient_user = User.objects.create_user(
            email="otherpatient@hospital.com",
            username="otherpatient",
            password="StrongPassword@2026",
            role="PATIENT",
        )

        self.receptionist_user = User.objects.create_user(
            email="receptionist@hospital.com",
            username="receptionist",
            password="StrongPassword@2026",
            role="RECEPTIONIST",
        )

        self.other_doctor_user = User.objects.create_user(
            email="otherdoctor@hospital.com",
            username="otherdoctor",
            password="StrongPassword@2026",
            role="DOCTOR",
        )

        self.patient = Patient.objects.create(
            user=self.patient_user,
            date_of_birth="1998-05-10",
            gender=Patient.Gender.MALE,
            address="Dhaka, Bangladesh",
            emergency_contact_name="Emergency Contact",
            emergency_contact_phone="+8801712345678",
        )

        self.other_patient = Patient.objects.create(
            user=self.other_patient_user,
            date_of_birth="1997-01-01",
            gender=Patient.Gender.FEMALE,
            address="Dhaka, Bangladesh",
            emergency_contact_name="Emergency Contact",
            emergency_contact_phone="+8801712345679",
        )

        self.doctor = Doctor.objects.create(
            user=self.doctor_user,
            specialization="Cardiology",
            license_number="DOC-MR-10001",
            qualification="MBBS, MD",
            experience_years=10,
            consultation_fee="800.00",
            is_available=True,
        )

        self.other_doctor = Doctor.objects.create(
            user=self.other_doctor_user,
            specialization="Neurology",
            license_number="DOC-MR-10002",
            qualification="MBBS, MD",
            experience_years=8,
            consultation_fee="900.00",
            is_available=True,
        )

        start_at = timezone.now() + timedelta(days=2)

        self.appointment = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            start_at=start_at,
            end_at=start_at + timedelta(minutes=30),
            reason="Regular checkup",
            created_by=self.patient_user,
            status=Appointment.Status.CONFIRMED,
        )

        other_start_at = start_at + timedelta(hours=2)

        self.other_appointment = Appointment.objects.create(
            patient=self.other_patient,
            doctor=self.other_doctor,
            start_at=other_start_at,
            end_at=other_start_at + timedelta(minutes=30),
            reason="Neurology checkup",
            created_by=self.other_patient_user,
            status=Appointment.Status.CONFIRMED,
        )

        self.list_url = reverse(
            "medical_records:medical-record-list-create"
        )

        self.payload = {
            "appointment_id": self.appointment.id,
            "chief_complaint": "Chest discomfort",
            "symptoms": "Mild chest pain",
            "diagnosis": "Requires clinical evaluation",
            "examination": "Initial examination completed",
            "treatment_plan": "Follow prescribed treatment",
            "medications": "As prescribed",
            "notes": "Follow-up recommended",
            "follow_up_date": (
                timezone.localdate() + timedelta(days=14)
            ).isoformat(),
        }

    def create_medical_record(self):

        self.client.force_authenticate(
            user=self.doctor_user
        )

        return self.client.post(
            self.list_url,
            self.payload,
            format="json",
        )

    def test_doctor_can_create_own_medical_record(self):

        response = self.create_medical_record()

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertEqual(
            MedicalRecord.objects.count(),
            1,
        )

    def test_doctor_cannot_create_record_for_another_doctor(self):

        self.client.force_authenticate(
            user=self.doctor_user
        )

        payload = {
            **self.payload,
            "appointment_id": self.other_appointment.id,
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

    def test_patient_cannot_create_medical_record(self):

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
            status.HTTP_403_FORBIDDEN,
        )

    def test_patient_can_view_own_medical_record(self):

        self.create_medical_record()

        self.client.force_authenticate(
            user=self.patient_user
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

    def test_patient_cannot_view_another_patient_record(self):

        create_response = self.create_medical_record()

        record_id = create_response.data["id"]

        detail_url = reverse(
            "medical_records:medical-record-detail",
            kwargs={"pk": record_id},
        )

        self.client.force_authenticate(
            user=self.other_patient_user
        )

        response = self.client.get(detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_receptionist_cannot_view_medical_records(self):

        self.create_medical_record()

        self.client.force_authenticate(
            user=self.receptionist_user
        )

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_doctor_can_update_own_medical_record(self):

        create_response = self.create_medical_record()

        record_id = create_response.data["id"]

        detail_url = reverse(
            "medical_records:medical-record-detail",
            kwargs={"pk": record_id},
        )

        self.client.force_authenticate(
            user=self.doctor_user
        )

        response = self.client.patch(
            detail_url,
            {
                "diagnosis": "Updated clinical diagnosis",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["diagnosis"],
            "Updated clinical diagnosis",
        )

    def test_patient_cannot_update_medical_record(self):

        create_response = self.create_medical_record()

        record_id = create_response.data["id"]

        detail_url = reverse(
            "medical_records:medical-record-detail",
            kwargs={"pk": record_id},
        )

        self.client.force_authenticate(
            user=self.patient_user
        )

        response = self.client.patch(
            detail_url,
            {
                "diagnosis": "Unauthorized change",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_duplicate_record_for_same_appointment_is_rejected(self):

        first_response = self.create_medical_record()

        self.assertEqual(
            first_response.status_code,
            status.HTTP_201_CREATED,
        )

        second_response = self.client.post(
            self.list_url,
            self.payload,
            format="json",
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_unauthenticated_user_cannot_view_records(self):

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )
