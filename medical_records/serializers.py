from rest_framework import serializers

from appointments.models import Appointment

from .models import MedicalRecord
from .services import MedicalRecordService


class MedicalRecordSerializer(serializers.ModelSerializer):

    patient_id = serializers.IntegerField(
        source="appointment.patient_id",
        read_only=True,
    )

    patient_name = serializers.SerializerMethodField()

    doctor_id = serializers.IntegerField(
        source="appointment.doctor_id",
        read_only=True,
    )

    doctor_name = serializers.SerializerMethodField()

    appointment_id = serializers.IntegerField(read_only=True)

    class Meta:
        model = MedicalRecord
        fields = [
            "id",
            "appointment_id",
            "patient_id",
            "patient_name",
            "doctor_id",
            "doctor_name",
            "created_by",
            "chief_complaint",
            "symptoms",
            "diagnosis",
            "examination",
            "treatment_plan",
            "medications",
            "notes",
            "follow_up_date",
            "created_at",
            "updated_at",
        ]

        read_only_fields = fields

    def get_patient_name(self, obj):
        user = obj.appointment.patient.user
        return user.get_full_name() or user.email

    def get_doctor_name(self, obj):
        user = obj.appointment.doctor.user
        return user.get_full_name() or user.email



class MedicalRecordCreateSerializer(serializers.ModelSerializer):

    id = serializers.IntegerField(read_only=True)

    appointment_id = serializers.PrimaryKeyRelatedField(
        source="appointment",
        queryset=Appointment.objects.select_related(
            "doctor__user",
            "patient__user",
        ).all(),
    )

    class Meta:
        model = MedicalRecord
        fields = [
            "id",
            "appointment_id",
            "chief_complaint",
            "symptoms",
            "diagnosis",
            "examination",
            "treatment_plan",
            "medications",
            "notes",
            "follow_up_date",
        ]

    def create(self, validated_data):

        appointment = validated_data.pop("appointment")

        return MedicalRecordService.create_record(
            appointment=appointment,
            validated_data=validated_data,
            user=self.context["request"].user,
        )


class MedicalRecordUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = MedicalRecord
        fields = [
            "chief_complaint",
            "symptoms",
            "diagnosis",
            "examination",
            "treatment_plan",
            "medications",
            "notes",
            "follow_up_date",
        ]

    def update(self, instance, validated_data):

        return MedicalRecordService.update_record(
            record=instance,
            validated_data=validated_data,
            user=self.context["request"].user,
        )
