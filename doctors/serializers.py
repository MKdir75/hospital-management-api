from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Doctor
from .services import DoctorService

User = get_user_model()


class DoctorUserSerializer(serializers.ModelSerializer):

    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "full_name",
        ]

    def get_full_name(self, obj):
        return obj.get_full_name()


class DoctorSerializer(serializers.ModelSerializer):

    user = DoctorUserSerializer(read_only=True)

    class Meta:
        model = Doctor
        fields = [
            "id",
            "user",
            "specialization",
            "license_number",
            "qualification",
            "experience_years",
            "consultation_fee",
            "bio",
            "is_available",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "user",
            "created_at",
            "updated_at",
        ]


class DoctorCreateSerializer(serializers.ModelSerializer):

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
        model = Doctor
        fields = [
            "email",
            "username",
            "password",
            "first_name",
            "last_name",
            "specialization",
            "license_number",
            "qualification",
            "experience_years",
            "consultation_fee",
            "bio",
            "is_available",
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

    def create(self, validated_data):

        user_data = {
            "email": validated_data.pop("email"),
            "username": validated_data.pop("username"),
            "password": validated_data.pop("password"),
            "first_name": validated_data.pop("first_name"),
            "last_name": validated_data.pop("last_name", ""),
        }

        return DoctorService.create_doctor({
            "user": user_data,
            **validated_data,
        })
