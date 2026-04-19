from django.shortcuts import get_object_or_404

from apps.cash_register.models import CashRegister


def list_cash_registers_by_company(
    *,
    company_id,
    status: str | None = None,
    operator_id=None,
):
    queryset = CashRegister.objects.select_related("company", "operator").filter(
        company_id=company_id
    )

    if status:
        queryset = queryset.filter(status=status)
    if operator_id:
        queryset = queryset.filter(operator_id=operator_id)

    return queryset


def get_cash_register_by_id_and_company(*, cash_register_id, company_id):
    return get_object_or_404(
        list_cash_registers_by_company(company_id=company_id),
        id=cash_register_id,
    )
