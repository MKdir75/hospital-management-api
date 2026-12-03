from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from .models import Patient

User = get_user_model()


class PatientSerializer(serializers.ModelSerializer):

    email = serializers.EmailField(source="user.email", read_only=True)
    full_name = serializers.CharField(
        source="user.get_full_name",
        read_only=True,
    )

    class Meta:
        model = Patient
        fields = [
            "id",
            "email",
            "full_name",
            "date_of_birth",
            "gender",
            "blood_group",
            "address",
            "emergency_contact_name",
            "emergency_contact_phone",
            "height_cm",
            "weight_kg",
            "allergies",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class PatientCreateSerializer(serializers.ModelSerializer):

    email = serializers.EmailField(write_only=True)
    username = serializers.CharField(write_only=True)
    password = serializers.CharField(
        write_only=True,
        min_length=10,
        style={"input_type": "password"},
    )

    first_name = serializers.CharField(write_only=True)
    last_name = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True,
    )

    class Meta:
        model = Patient
        fields = [
            "email",
            "username",
            "password",
            "first_name",
            "last_name",
            "date_of_birth",
            "gender",
            "blood_group",
            "address",
            "emergency_contact_name",
            "emergency_contact_phone",
            "height_cm",
            "weight_kg",
            "allergies",
        ]

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "A user with this email already exists."
            )
        return value

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError(
                "This username is already taken."
            )
        return value

    @transaction.atomic
    def create(self, validated_data):
        email = validated_data.pop("email")
        username = validated_data.pop("username")
        password = validated_data.pop("password")
        first_name = validated_data.pop("first_name")
        last_name = validated_data.pop("last_name", "")

        user = User.objects.create_user(
            email=email,
            username=username,
            password=password,
            first_name=first_name,
            last_name=last_name,
            role=User.Role.PATIENT,
        )

        patient = Patient.objects.create(
            user=user,
            **validated_data,
        )

        return patient
