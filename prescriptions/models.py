from django.conf import settings
from django.db import models
from django.db.models import Q
from django.core.validators import MinValueValidator


class Prescription(models.Model):

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        CANCELLED = "CANCELLED", "Cancelled"

    medical_record = models.ForeignKey(
        "medical_records.MedicalRecord",
        on_delete=models.PROTECT,
        related_name="prescriptions",
    )

    prescribed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="issued_prescriptions",
    )

    instructions = models.TextField(
        blank=True,
    )

    valid_until = models.DateField(
        null=True,
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
    )

    cancellation_reason = models.TextField(
        blank=True,
    )

    cancelled_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        db_table = "prescriptions_prescription"
        ordering = ["-created_at"]

        indexes = [
            models.Index(
                fields=["medical_record", "created_at"],
                name="presc_record_created_idx",
            ),
            models.Index(
                fields=["prescribed_by", "status"],
                name="presc_doctor_status_idx",
            ),
        ]

        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(status="ACTIVE", cancelled_at__isnull=True)
                    | Q(status="CANCELLED", cancelled_at__isnull=False)
                ),
                name="presc_status_cancelled_check",
            ),
        ]

    def __str__(self):
        return f"Prescription #{self.pk} - {self.status}"


class PrescriptionItem(models.Model):

    prescription = models.ForeignKey(
        Prescription,
        on_delete=models.CASCADE,
        related_name="items",
    )

    medicine_name = models.CharField(
        max_length=255,
    )

    dosage = models.CharField(
        max_length=100,
    )

    route = models.CharField(
        max_length=100,
        blank=True,
    )

    frequency = models.CharField(
        max_length=150,
    )

    duration = models.CharField(
        max_length=100,
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
    )

    instructions = models.TextField(
        blank=True,
    )

    class Meta:
        db_table = "prescriptions_prescription_item"
        ordering = ["id"]

    def __str__(self):
        return f"{self.medicine_name} - {self.dosage}"