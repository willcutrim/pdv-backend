from django.db.models import Prefetch
from django.shortcuts import get_object_or_404

from apps.sales.models import Sale, SaleItem


def _base_sales_queryset():
    return Sale.objects.select_related(
        "company",
        "cash_register",
        "operator",
        "customer",
        "canceled_by",
        "authorized_by",
    )


def list_sales_by_company(
    *,
    company_id,
    status: str | None = None,
    operator_id=None,
    start_date=None,
    end_date=None,
):
    queryset = _base_sales_queryset().filter(company_id=company_id)

    if status:
        queryset = queryset.filter(status=status)
    if operator_id:
        queryset = queryset.filter(operator_id=operator_id)
    if start_date:
        queryset = queryset.filter(performed_at__date__gte=start_date)
    if end_date:
        queryset = queryset.filter(performed_at__date__lte=end_date)

    return queryset


def get_sale_with_items_by_company(*, sale_id, company_id):
    items_queryset = SaleItem.objects.select_related("product")
    queryset = list_sales_by_company(company_id=company_id).prefetch_related(
        Prefetch("items", queryset=items_queryset)
    )
    return get_object_or_404(queryset, id=sale_id)
