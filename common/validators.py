from decimal import Decimal

from django.core.exceptions import ValidationError


def validate_positive_decimal(value):
    if Decimal(value) <= 0:
        raise ValidationError("O valor deve ser positivo.")
