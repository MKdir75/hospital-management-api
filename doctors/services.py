from django.contrib.auth import get_user_model
from django.db import transaction

from rest_framework.exceptions import ValidationError

from .models import Doctor

User = get_user_model()


class DoctorService:

    @staticmethod
    @transaction.atomic
    def create_doctor(validated_data):

        user_data = validated_data.pop("user")

        if User.objects.filter(
            email__iexact=user_data["email"]
        ).exists():
            raise ValidationError({
                "email": "A user with this email already exists."
            })

        if User.objects.filter(
            username__iexact=user_data["username"]
        ).exists():
            raise ValidationError({
                "username": "This username is already taken."
            })

        user = User.objects.create_user(
            email=user_data["email"],
            username=user_data["username"],
            password=user_data["password"],
            first_name=user_data["first_name"],
            last_name=user_data.get("last_name", ""),
            role=User.Role.DOCTOR,
        )

        doctor = Doctor.objects.create(
            user=user,
            **validated_data,
        )

        return doctor
