"""
Business operations for cash register.
"""

from decimal import Decimal

from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from apps.accounts.models import UserCompany
from apps.cash_register import repositories
from apps.cash_register.models import CashRegister
from apps.sales.models import Sale
from core.exceptions import BusinessRuleError, ConflictError, NotFoundError


def _ensure_operator_belongs_to_company(*, operator_id, company_id) -> None:
    if not UserCompany.objects.filter(
        user_id=operator_id,
        company_id=company_id,
        is_active=True,
        user__is_active=True,
    ).exists():
        raise BusinessRuleError(
            message="Operador nao possui vinculo ativo com esta empresa.",
            details={"operator_id": "Operador invalido para a empresa."},
        )


def _get_open_company_cash_register(*, company_id):
    return CashRegister.objects.filter(
        company_id=company_id,
        status=CashRegister.Status.OPEN,
    ).first()


@transaction.atomic
def open_cash_register(*, company_id, operator_id, data: dict) -> CashRegister:
    data = data.copy()
    _ensure_operator_belongs_to_company(operator_id=operator_id, company_id=company_id)

    if _get_open_company_cash_register(company_id=company_id) is not None:
        raise ConflictError(
            message="Ja existe um caixa aberto para esta empresa.",
            details={"company_id": "Feche o caixa aberto antes de abrir outro."},
        )

    return repositories.open_cash_register(
        company_id=company_id,
        operator_id=operator_id,
        data=data,
    )


@transaction.atomic
def close_cash_register(*, company_id, data: dict) -> CashRegister:
    cash_register_id = data["cash_register_id"]
    checked_amount = data["checked_amount"]
    closing_notes = data.get("closing_notes", "")

    cash_register = (
        CashRegister.objects.select_for_update()
        .filter(id=cash_register_id, company_id=company_id)
        .first()
    )
    if cash_register is None:
        raise NotFoundError(message="Caixa nao encontrado.")

    if cash_register.status != CashRegister.Status.OPEN:
        raise BusinessRuleError(
            message="Caixa ja esta fechado.",
            details={"cash_register_id": "Informe um caixa aberto."},
        )

    completed_sales_total = (
        Sale.objects.filter(
            cash_register=cash_register,
            status=Sale.Status.COMPLETED,
        ).aggregate(total=Sum("total"))["total"]
        or Decimal("0.00")
    )
    expected_amount = cash_register.initial_amount + completed_sales_total
    difference = checked_amount - expected_amount

    return repositories.close_cash_register(
        cash_register=cash_register,
        data={
            "status": CashRegister.Status.CLOSED,
            "closed_at": timezone.now(),
            "checked_amount": checked_amount,
            "difference": difference,
            "closing_notes": closing_notes,
        },
    )
