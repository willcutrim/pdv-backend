from django.shortcuts import get_object_or_404

from apps.products.models import Product


def list_products_by_company(
    *,
    company_id,
    is_active=None,
    in_stock=None,
    sku: str | None = None,
    name: str | None = None,
):
    queryset = Product.objects.select_related("company").filter(company_id=company_id)

    if is_active is not None:
        queryset = queryset.filter(is_active=is_active)
    if in_stock is True:
        queryset = queryset.filter(stock__gt=0)
    if in_stock is False:
        queryset = queryset.filter(stock__lte=0)
    if sku:
        queryset = queryset.filter(sku__iexact=sku)
    if name:
        queryset = queryset.filter(name__icontains=name)

    return queryset


def get_product_by_id_and_company(*, product_id, company_id):
    return get_object_or_404(
        list_products_by_company(company_id=company_id),
        id=product_id,
    )
