from rest_framework import serializers

from .models import Prescription, PrescriptionItem
from .services import PrescriptionService


class PrescriptionItemInputSerializer(serializers.Serializer):

    medicine_name = serializers.CharField(max_length=255)
    dosage = serializers.CharField(max_length=100)
    route = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
    )
    frequency = serializers.CharField(max_length=150)
    duration = serializers.CharField(max_length=100)

    quantity = serializers.IntegerField(min_value=1)

    instructions = serializers.CharField(
        required=False,
        allow_blank=True,
    )


class PrescriptionItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = PrescriptionItem
        fields = [
            "id",
            "medicine_name",
            "dosage",
            "route",
            "frequency",
            "duration",
            "quantity",
            "instructions",
        ]
        read_only_fields = fields


class PrescriptionSerializer(serializers.ModelSerializer):

    items = PrescriptionItemSerializer(many=True, read_only=True)

    patient_name = serializers.CharField(
        source="medical_record.appointment.patient.user.get_full_name",
        read_only=True,
    )

    doctor_name = serializers.CharField(
        source="medical_record.appointment.doctor.user.get_full_name",
        read_only=True,
    )

    class Meta:
        model = Prescription
        fields = [
            "id",
            "medical_record",
            "patient_name",
            "doctor_name",
            "prescribed_by",
            "items",
            "instructions",
            "valid_until",
            "status",
            "cancellation_reason",
            "cancelled_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields



class PrescriptionCreateSerializer(serializers.Serializer):

    id = serializers.IntegerField(read_only=True)

    medical_record_id = serializers.IntegerField()

    items = PrescriptionItemInputSerializer(
        many=True,
        allow_empty=False,
    )

    instructions = serializers.CharField(
        required=False,
        allow_blank=True,
    )

    valid_until = serializers.DateField(
        required=False,
        allow_null=True,
    )

    def validate_medical_record_id(self, value):
        from medical_records.models import MedicalRecord

        if not MedicalRecord.objects.filter(pk=value).exists():
            raise serializers.ValidationError(
                "Medical record does not exist."
            )

        return value

    def create(self, validated_data):
        request = self.context["request"]

        return PrescriptionService.create_prescription(
            user=request.user,
            **validated_data,
        )


class PrescriptionCancelSerializer(serializers.Serializer):

    cancellation_reason = serializers.CharField(
        max_length=2000,
        allow_blank=False,
    )