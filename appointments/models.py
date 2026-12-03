from django.conf import settings
from django.db import models
from django.db.models import Q, F


class DoctorAvailability(models.Model):

    class Weekday(models.IntegerChoices):
        MONDAY = 0, "Monday"
        TUESDAY = 1, "Tuesday"
        WEDNESDAY = 2, "Wednesday"
        THURSDAY = 3, "Thursday"
        FRIDAY = 4, "Friday"
        SATURDAY = 5, "Saturday"
        SUNDAY = 6, "Sunday"

    doctor = models.ForeignKey(
        "doctors.Doctor",
        on_delete=models.CASCADE,
        related_name="availability_slots",
    )

    weekday = models.PositiveSmallIntegerField(
        choices=Weekday.choices,
    )

    start_time = models.TimeField()
    end_time = models.TimeField()

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "appointments_doctor_availability"
        ordering = ["doctor", "weekday", "start_time"]
        constraints = [
            models.CheckConstraint(
                condition=Q(end_time__gt=F("start_time")),
                name="doctor_availability_valid_time",
            ),
            models.UniqueConstraint(
                fields=[
                    "doctor",
                    "weekday",
                    "start_time",
                    "end_time",
                ],
                name="doctor_weekday_slot_unique",
            ),
        ]
        indexes = [
            models.Index(
                fields=["doctor", "weekday", "is_active"],
                name="doctor_weekday_active_idx",
            ),
        ]

    def __str__(self):
        return (
            f"{self.doctor} - "
            f"{self.get_weekday_display()} "
            f"{self.start_time}-{self.end_time}"
        )


class Appointment(models.Model):

    class Status(models.TextChoices):
        SCHEDULED = "SCHEDULED", "Scheduled"
        CONFIRMED = "CONFIRMED", "Confirmed"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"
        NO_SHOW = "NO_SHOW", "No Show"

    patient = models.ForeignKey(
        "patients.Patient",
        on_delete=models.PROTECT,
        related_name="appointments",
    )

    doctor = models.ForeignKey(
        "doctors.Doctor",
        on_delete=models.PROTECT,
        related_name="appointments",
    )

    start_at = models.DateTimeField()
    end_at = models.DateTimeField()

    reason = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SCHEDULED,
        db_index=True,
    )

    cancellation_reason = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_appointments",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "appointments_appointment"
        ordering = ["start_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(end_at__gt=F("start_at")),
                name="appointment_valid_time_range",
            ),
        ]
        indexes = [
            models.Index(
                fields=["doctor", "start_at"],
                name="appointment_doctor_start_idx",
            ),
            models.Index(
                fields=["patient", "start_at"],
                name="appointment_patient_start_idx",
            ),
            models.Index(
                fields=["status", "start_at"],
                name="appointment_status_start_idx",
            ),
        ]

    def __str__(self):
        return (
            f"Appointment #{self.pk} - "
            f"{self.patient} - {self.doctor}"
        )
