from django.db import transaction

from rest_framework.exceptions import ValidationError

from appointments.models import Appointment
from .models import MedicalRecord


class MedicalRecordService:

    @staticmethod
    @transaction.atomic
    def create_record(*, appointment, validated_data, user):

        appointment = (
            Appointment.objects
            .select_for_update()
            .select_related(
                "doctor__user",
                "patient__user",
            )
            .get(pk=appointment.pk)
        )

        if appointment.doctor.user_id != user.id:
            raise ValidationError(
                "You can only create records for your own appointments."
            )

        if appointment.status in [
            Appointment.Status.CANCELLED,
            Appointment.Status.NO_SHOW,
        ]:
            raise ValidationError(
                "Cannot create a medical record for a cancelled or no-show appointment."
            )

        if not appointment.patient.user.is_active:
            raise ValidationError(
                "Cannot create a record for an inactive patient."
            )

        if MedicalRecord.objects.filter(
            appointment=appointment
        ).exists():
            raise ValidationError(
                "A medical record already exists for this appointment."
            )

        return MedicalRecord.objects.create(
            appointment=appointment,
            created_by=user,
            **validated_data,
        )

    @staticmethod
    @transaction.atomic
    def update_record(*, record, validated_data, user):

        record = (
            MedicalRecord.objects
            .select_for_update()
            .select_related("appointment__doctor__user")
            .get(pk=record.pk)
        )

        if record.appointment.doctor.user_id != user.id:
            raise ValidationError(
                "You can only update your own medical records."
            )

        for field, value in validated_data.items():
            setattr(record, field, value)

        record.save()

        return record
