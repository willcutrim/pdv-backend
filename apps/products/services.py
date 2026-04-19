"""
Business operations for products.
"""

from django.db import transaction

from apps.products import repositories
from apps.products.models import Product
from core.exceptions import ConflictError


def _ensure_unique_sku(*, company_id, sku: str, product: Product | None = None) -> None:
    queryset = Product.objects.filter(company_id=company_id, sku__iexact=sku)
    if product is not None:
        queryset = queryset.exclude(id=product.id)

    if queryset.exists():
        raise ConflictError(
            message="Ja existe um produto com este SKU para esta empresa.",
            details={"sku": "SKU deve ser unico por empresa."},
        )


@transaction.atomic
def create_product(*, company_id, data: dict) -> Product:
    _ensure_unique_sku(company_id=company_id, sku=data["sku"])
    return repositories.create_product(company_id=company_id, data=data)


@transaction.atomic
def update_product(*, product: Product, data: dict) -> Product:
    if "sku" in data:
        _ensure_unique_sku(company_id=product.company_id, sku=data["sku"], product=product)

    return repositories.update_product(product=product, data=data)


@transaction.atomic
def inactivate_product(*, product: Product) -> Product:
    return repositories.inactivate_product(product=product)
