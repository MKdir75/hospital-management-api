from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from rest_framework.exceptions import ValidationError

from doctors.models import Doctor
from patients.models import Patient

from .models import Appointment, DoctorAvailability


class AppointmentService:

    ACTIVE_STATUSES = [
        Appointment.Status.SCHEDULED,
        Appointment.Status.CONFIRMED,
    ]

    TERMINAL_STATUSES = [
        Appointment.Status.COMPLETED,
        Appointment.Status.CANCELLED,
        Appointment.Status.NO_SHOW,
    ]

    @staticmethod
    @transaction.atomic
    def create_appointment(
        *,
        patient,
        doctor,
        start_at,
        end_at,
        reason,
        created_by,
    ):

        if timezone.is_naive(start_at) or timezone.is_naive(end_at):
            raise ValidationError(
                "Appointment datetimes must include timezone information."
            )

        if start_at <= timezone.now():
            raise ValidationError({
                "start_at": "Appointment must be scheduled in the future."
            })

        if end_at <= start_at:
            raise ValidationError({
                "end_at": "End time must be later than start time."
            })

        doctor = (
            Doctor.objects
            .select_for_update()
            .select_related("user")
            .get(pk=doctor.pk)
        )

        patient = (
            Patient.objects
            .select_for_update()
            .select_related("user")
            .get(pk=patient.pk)
        )

        if not doctor.user.is_active or not doctor.is_available:
            raise ValidationError(
                "This doctor is currently unavailable."
            )

        if not patient.user.is_active:
            raise ValidationError(
                "This patient account is inactive."
            )

        local_start = timezone.localtime(start_at)
        local_end = timezone.localtime(end_at)

        if local_start.date() != local_end.date():
            raise ValidationError(
                "An appointment cannot extend into another calendar day."
            )

        weekday = local_start.weekday()

        available = DoctorAvailability.objects.filter(
            doctor=doctor,
            weekday=weekday,
            is_active=True,
            start_time__lte=local_start.time(),
            end_time__gte=local_end.time(),
        ).exists()

        if not available:
            raise ValidationError(
                "The doctor is not available during this time."
            )

        doctor_conflict = Appointment.objects.filter(
            doctor=doctor,
            status__in=AppointmentService.ACTIVE_STATUSES,
            start_at__lt=end_at,
            end_at__gt=start_at,
        ).exists()

        if doctor_conflict:
            raise ValidationError(
                "The doctor already has an appointment during this time."
            )

        patient_conflict = Appointment.objects.filter(
            patient=patient,
            status__in=AppointmentService.ACTIVE_STATUSES,
            start_at__lt=end_at,
            end_at__gt=start_at,
        ).exists()

        if patient_conflict:
            raise ValidationError(
                "The patient already has an appointment during this time."
            )

        return Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            start_at=start_at,
            end_at=end_at,
            reason=reason,
            created_by=created_by,
        )

    @staticmethod
    @transaction.atomic
    def update_appointment(*, appointment, validated_data, user):

        appointment = (
            Appointment.objects
            .select_for_update()
            .get(pk=appointment.pk)
        )

        new_status = validated_data["status"]
        cancellation_reason = validated_data.get(
            "cancellation_reason",
            "",
        )

        if appointment.status in AppointmentService.TERMINAL_STATUSES:
            raise ValidationError(
                "This appointment can no longer be modified."
            )

        if user.is_superuser or user.role in ["ADMIN", "RECEPTIONIST"]:
            allowed_statuses = [
                Appointment.Status.CONFIRMED,
                Appointment.Status.CANCELLED,
                Appointment.Status.COMPLETED,
                Appointment.Status.NO_SHOW,
            ]

        elif user.role == "DOCTOR":
            if appointment.doctor.user_id != user.id:
                raise ValidationError(
                    "You cannot update another doctor's appointment."
                )

            allowed_statuses = [
                Appointment.Status.COMPLETED,
                Appointment.Status.NO_SHOW,
            ]

        elif user.role == "PATIENT":
            if appointment.patient.user_id != user.id:
                raise ValidationError(
                    "You cannot update another patient's appointment."
                )

            allowed_statuses = [
                Appointment.Status.CANCELLED,
            ]

        else:
            raise ValidationError("You are not allowed to update appointments.")

        if new_status not in allowed_statuses:
            raise ValidationError({
                "status": "You are not allowed to set this appointment status."
            })

        if (
            new_status == Appointment.Status.CANCELLED
            and not cancellation_reason.strip()
        ):
            raise ValidationError({
                "cancellation_reason": "A cancellation reason is required."
            })

        appointment.status = new_status
        appointment.cancellation_reason = cancellation_reason
        appointment.save(
            update_fields=[
                "status",
                "cancellation_reason",
                "updated_at",
            ]
        )

        return appointment
