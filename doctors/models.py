from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Doctor(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="doctor_profile",
    )

    specialization = models.CharField(
        max_length=150,
        db_index=True,
    )

    license_number = models.CharField(
        max_length=100,
        unique=True,
    )

    qualification = models.TextField()

    experience_years = models.PositiveSmallIntegerField(
        validators=[
            MaxValueValidator(70),
        ],
    )

    consultation_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[
            MinValueValidator(0),
        ],
    )

    bio = models.TextField(blank=True)

    is_available = models.BooleanField(
        default=True,
        db_index=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "doctors_doctor"
        ordering = ["user__first_name", "user__last_name"]
        indexes = [
            models.Index(
                fields=["specialization", "is_available"],
                name="doctor_spec_avail_idx",
            ),
        ]

    def __str__(self):
        return (
            f"Dr. {self.user.get_full_name()} "
            f"({self.specialization})"
        )
