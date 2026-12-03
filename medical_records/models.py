from django.conf import settings
from django.db import models


class MedicalRecord(models.Model):

    appointment = models.OneToOneField(
        "appointments.Appointment",
        on_delete=models.PROTECT,
        related_name="medical_record",
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_medical_records",
    )

    chief_complaint = models.TextField()
    symptoms = models.TextField(blank=True)
    diagnosis = models.TextField()
    examination = models.TextField(blank=True)
    treatment_plan = models.TextField(blank=True)
    medications = models.TextField(blank=True)
    notes = models.TextField(blank=True)

    follow_up_date = models.DateField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "medical_records_medical_record"
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["created_at"],
                name="medical_record_created_idx",
            ),
            models.Index(
                fields=["follow_up_date"],
                name="medical_record_followup_idx",
            ),
        ]

    @property
    def patient(self):
        return self.appointment.patient

    @property
    def doctor(self):
        return self.appointment.doctor

    def __str__(self):
        return (
            f"Medical Record #{self.pk} - "
            f"Appointment #{self.appointment_id}"
        )
