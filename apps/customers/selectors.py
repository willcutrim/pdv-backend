from django.shortcuts import get_object_or_404

from apps.customers.models import Customer


def list_customers_by_company(
    *,
    company_id,
    is_active=None,
    name: str | None = None,
):
    queryset = Customer.objects.select_related("company").filter(company_id=company_id)

    if is_active is not None:
        queryset = queryset.filter(is_active=is_active)
    if name:
        queryset = queryset.filter(name__icontains=name)

    return queryset


def get_customer_by_id_and_company(*, customer_id, company_id):
    return get_object_or_404(
        list_customers_by_company(company_id=company_id),
        id=customer_id,
    )
