import re
from decimal import Decimal, InvalidOperation

from django.utils import timezone
from rest_framework import serializers


def validate_future_date(value):
    """
    Date must be today or a future date.
    """
    if value < timezone.localdate():
        raise serializers.ValidationError(
            "Date cannot be in the past."
        )

    return value


def validate_non_negative_decimal(value):
    """
    Decimal amount cannot be negative.
    """
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise serializers.ValidationError(
            "Enter a valid decimal amount."
        )

    if not amount.is_finite() or amount < 0:
        raise serializers.ValidationError(
            "Amount must be a valid non-negative number."
        )

    return value


def validate_international_phone(value):
    """
    Validate international phone format, e.g. +8801XXXXXXXXX.
    """
    if not re.fullmatch(r"\+[1-9]\d{1,14}", value):
        raise serializers.ValidationError(
            "Enter a valid international phone number."
        )

    return value