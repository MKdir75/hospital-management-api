from rest_framework import serializers

from doctors.models import Doctor
from patients.models import Patient

from .models import Appointment, DoctorAvailability
from .services import AppointmentService


class AppointmentSerializer(serializers.ModelSerializer):

    patient_name = serializers.SerializerMethodField()
    doctor_name = serializers.SerializerMethodField()

    class Meta:
        model = Appointment
        fields = [
            "id",
            "patient",
            "patient_name",
            "doctor",
            "doctor_name",
            "start_at",
            "end_at",
            "reason",
            "status",
            "cancellation_reason",
            "created_by",
            "created_at",
            "updated_at",
        ]

        read_only_fields = fields

    def get_patient_name(self, obj):
        return (
            obj.patient.user.get_full_name()
            or obj.patient.user.email
        )

    def get_doctor_name(self, obj):
        return (
            obj.doctor.user.get_full_name()
            or obj.doctor.user.email
        )



class AppointmentCreateSerializer(serializers.ModelSerializer):

    id = serializers.IntegerField(read_only=True)

    patient_id = serializers.PrimaryKeyRelatedField(
        source="patient",
        queryset=Patient.objects.select_related("user").all(),
    )

    doctor_id = serializers.PrimaryKeyRelatedField(
        source="doctor",
        queryset=Doctor.objects.select_related("user").all(),
    )

    class Meta:
        model = Appointment
        fields = [
            "id",
            "patient_id",
            "doctor_id",
            "start_at",
            "end_at",
            "reason",
        ]

    def validate(self, attrs):

        request_user = self.context["request"].user
        patient = attrs["patient"]

        if request_user.role == "PATIENT":
            if patient.user_id != request_user.id:
                raise serializers.ValidationError({
                    "patient_id": "You can only book your own appointment."
                })

        if attrs["end_at"] <= attrs["start_at"]:
            raise serializers.ValidationError({
                "end_at": "End time must be later than start time."
            })

        return attrs

    def create(self, validated_data):

        return AppointmentService.create_appointment(
            patient=validated_data["patient"],
            doctor=validated_data["doctor"],
            start_at=validated_data["start_at"],
            end_at=validated_data["end_at"],
            reason=validated_data["reason"],
            created_by=self.context["request"].user,
        )


class AppointmentUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Appointment
        fields = [
            "status",
            "cancellation_reason",
        ]

    def update(self, instance, validated_data):

        return AppointmentService.update_appointment(
            appointment=instance,
            validated_data=validated_data,
            user=self.context["request"].user,
        )


class DoctorAvailabilitySerializer(serializers.ModelSerializer):

    doctor_id = serializers.IntegerField(
        source="doctor.id",
        read_only=True,
    )

    doctor_name = serializers.SerializerMethodField()

    class Meta:
        model = DoctorAvailability
        fields = [
            "id",
            "doctor_id",
            "doctor_name",
            "weekday",
            "start_time",
            "end_time",
            "is_active",
        ]

        read_only_fields = ["id"]

    def get_doctor_name(self, obj):
        return (
            obj.doctor.user.get_full_name()
            or obj.doctor.user.email
        )


class DoctorAvailabilityCreateSerializer(serializers.ModelSerializer):

    doctor_id = serializers.PrimaryKeyRelatedField(
        source="doctor",
        queryset=Doctor.objects.select_related("user").all(),
    )

    class Meta:
        model = DoctorAvailability
        fields = [
            "doctor_id",
            "weekday",
            "start_time",
            "end_time",
            "is_active",
        ]

    def validate(self, attrs):

        doctor = attrs["doctor"]

        if not doctor.user.is_active:
            raise serializers.ValidationError({
                "doctor_id": "Cannot create a schedule for an inactive doctor."
            })

        if attrs["end_time"] <= attrs["start_time"]:
            raise serializers.ValidationError({
                "end_time": "End time must be later than start time."
            })

        return attrs

    def validate_doctor(self, doctor):

        if not doctor.is_available:
            raise serializers.ValidationError(
                "This doctor is currently unavailable."
            )

        return doctor
