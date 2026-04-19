"""
Write-side persistence operations for cash register.
"""

from apps.cash_register.models import CashRegister


def open_cash_register(*, company_id, operator_id, data: dict) -> CashRegister:
    return CashRegister.objects.create(
        company_id=company_id,
        operator_id=operator_id,
        **data,
    )


def close_cash_register(*, cash_register: CashRegister, data: dict) -> CashRegister:
    for field, value in data.items():
        setattr(cash_register, field, value)
    cash_register.save(update_fields=[*data.keys(), "updated_at"])
    return cash_register
