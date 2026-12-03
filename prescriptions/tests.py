from datetime import date, timedelta

from django.utils import timezone
from rest_framework.test import APITestCase
from rest_framework import status

from accounts.models import User
from patients.models import Patient
from doctors.models import Doctor
from appointments.models import Appointment
from medical_records.models import MedicalRecord
from prescriptions.models import Prescription


class PrescriptionAPITests(APITestCase):

    def setUp(self):

        self.doctor_user = User.objects.create_user(
            username="prescription_doctor",
            email="prescription_doctor@example.com",
            password="StrongPassword@123",
            role="DOCTOR",
        )

        self.patient_user = User.objects.create_user(
            username="prescription_patient",
            email="prescription_patient@example.com",
            password="StrongPassword@123",
            role="PATIENT",
        )

        self.other_doctor_user = User.objects.create_user(
            username="other_prescription_doctor",
            email="other_prescription_doctor@example.com",
            password="StrongPassword@123",
            role="DOCTOR",
        )

        self.patient = Patient.objects.create(
            user=self.patient_user,
            date_of_birth=date(1990, 1, 1),
            gender="OTHER",
            blood_group="O+",
        )

        self.doctor = Doctor.objects.create(
            user=self.doctor_user,
            specialization="Medicine",
            license_number="PRESC-DOC-001",
            qualification="MBBS",
            experience_years=5,
            consultation_fee=500,
        )

        self.other_doctor = Doctor.objects.create(
            user=self.other_doctor_user,
            specialization="Cardiology",
            license_number="PRESC-DOC-002",
            qualification="MBBS",
            experience_years=7,
            consultation_fee=700,
        )

        appointment = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            start_at=timezone.now() + timedelta(days=1),
            end_at=timezone.now() + timedelta(days=1, minutes=30),
            reason="General checkup",
            created_by=self.doctor_user,
            status="CONFIRMED",
        )

        self.medical_record = MedicalRecord.objects.create(
            appointment=appointment,
            created_by=self.doctor_user,
            chief_complaint="Fever",
            symptoms="Fever and headache",
            diagnosis="General diagnosis",
            examination="General examination",
            treatment_plan="Treatment plan",
            medications="Medication details",
            notes="Test medical record",
        )

        self.create_url = "/api/prescriptions/"

        self.payload = {
            "medical_record_id": self.medical_record.id,
            "instructions": "Follow the doctor's instructions.",
            "valid_until": (timezone.localdate() + timedelta(days=7)).isoformat(),
            "items": [
                {
                    "medicine_name": "Example Medicine",
                    "dosage": "500 mg",
                    "route": "Oral",
                    "frequency": "As prescribed",
                    "duration": "5 days",
                    "quantity": 10,
                    "instructions": "Example instructions",
                }
            ],
        }

    def test_doctor_can_create_prescription_for_own_record(self):

        self.client.force_authenticate(user=self.doctor_user)

        response = self.client.post(
            self.create_url,
            self.payload,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Prescription.objects.count(), 1)

    def test_patient_cannot_create_prescription(self):

        self.client.force_authenticate(user=self.patient_user)

        response = self.client.post(
            self.create_url,
            self.payload,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_patient_can_view_own_prescription(self):

        self.client.force_authenticate(user=self.doctor_user)

        create_response = self.client.post(
            self.create_url,
            self.payload,
            format="json",
        )

        prescription_id = create_response.data["id"]

        self.client.force_authenticate(user=self.patient_user)

        response = self.client.get(
            f"/api/prescriptions/{prescription_id}/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_other_doctor_cannot_create_prescription_for_record(self):

        self.client.force_authenticate(user=self.other_doctor_user)

        response = self.client.post(
            self.create_url,
            self.payload,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_user_cannot_view_prescriptions(self):

        response = self.client.get(self.create_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_doctor_can_cancel_own_prescription(self):

        self.client.force_authenticate(user=self.doctor_user)

        create_response = self.client.post(
            self.create_url,
            self.payload,
            format="json",
        )

        prescription_id = create_response.data["id"]

        response = self.client.post(
            f"/api/prescriptions/{prescription_id}/cancel/",
            {"cancellation_reason": "Prescription cancelled after review."},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        prescription = Prescription.objects.get(pk=prescription_id)

        self.assertEqual(
            prescription.status,
            Prescription.Status.CANCELLED,
        )

    def test_patient_cannot_cancel_prescription(self):

        self.client.force_authenticate(user=self.doctor_user)

        create_response = self.client.post(
            self.create_url,
            self.payload,
            format="json",
        )

        prescription_id = create_response.data["id"]

        self.client.force_authenticate(user=self.patient_user)

        response = self.client.post(
            f"/api/prescriptions/{prescription_id}/cancel/",
            {"cancellation_reason": "Patient cancellation attempt."},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)