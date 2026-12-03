from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError, PermissionDenied

from medical_records.models import MedicalRecord
from .models import Prescription, PrescriptionItem


class PrescriptionService:

    @staticmethod
    @transaction.atomic
    def create_prescription(*, user, medical_record_id, items,
                            instructions="", valid_until=None):

        if user.role != "DOCTOR":
            raise PermissionDenied(
                "Only doctors can create prescriptions."
            )

        try:
            medical_record = (
                MedicalRecord.objects
                .select_for_update()
                .select_related(
                    "appointment__doctor__user",
                    "appointment__patient__user",
                )
                .get(pk=medical_record_id)
            )
        except MedicalRecord.DoesNotExist:
            raise ValidationError({
                "medical_record_id": "Medical record not found."
            })

        if medical_record.appointment.doctor.user_id != user.id:
            raise PermissionDenied(
                "You can only prescribe for your own medical records."
            )

        if not medical_record.appointment.doctor.user.is_active:
            raise ValidationError("Doctor account is inactive.")

        if not medical_record.appointment.patient.user.is_active:
            raise ValidationError("Patient account is inactive.")

        if not items:
            raise ValidationError({
                "items": "At least one medicine item is required."
            })

        if valid_until and valid_until < timezone.localdate():
            raise ValidationError({
                "valid_until": "Validity date cannot be in the past."
            })

        prescription = Prescription.objects.create(
            medical_record=medical_record,
            prescribed_by=user,
            instructions=instructions,
            valid_until=valid_until,
        )

        PrescriptionItem.objects.bulk_create([
            PrescriptionItem(
                prescription=prescription,
                **item,
            )
            for item in items
        ])

        return prescription

    @staticmethod
    @transaction.atomic
    def cancel_prescription(*, prescription, user, reason):

        if user.role != "DOCTOR":
            raise PermissionDenied(
                "Only the prescribing doctor can cancel a prescription."
            )

        prescription = (
            Prescription.objects
            .select_for_update()
            .select_related("medical_record__appointment__doctor__user")
            .get(pk=prescription.pk)
        )

        if prescription.prescribed_by_id != user.id:
            raise PermissionDenied(
                "You can only cancel prescriptions issued by you."
            )

        if prescription.medical_record.appointment.doctor.user_id != user.id:
            raise PermissionDenied(
                "You are not authorized to cancel this prescription."
            )

        if prescription.status != Prescription.Status.ACTIVE:
            raise ValidationError(
                "Only active prescriptions can be cancelled."
            )

        if not reason or not reason.strip():
            raise ValidationError({
                "cancellation_reason": "A cancellation reason is required."
            })

        prescription.status = Prescription.Status.CANCELLED
        prescription.cancellation_reason = reason.strip()
        prescription.cancelled_at = timezone.now()

        prescription.save(update_fields=[
            "status",
            "cancellation_reason",
            "cancelled_at",
            "updated_at",
        ])

        return prescription