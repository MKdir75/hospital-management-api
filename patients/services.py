
from django.db import transaction

from .models import Patient


class PatientService:

    @staticmethod
    @transaction.atomic
    def update_patient(patient, validated_data):
        for field, value in validated_data.items():
            setattr(patient, field, value)

        patient.save()
        return patient
