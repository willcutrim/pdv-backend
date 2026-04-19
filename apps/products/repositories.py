"""
Write-side persistence operations for products.
"""

from apps.products.models import Product


def create_product(*, company_id, data: dict) -> Product:
    return Product.objects.create(company_id=company_id, **data)


def update_product(*, product: Product, data: dict) -> Product:
    for field, value in data.items():
        setattr(product, field, value)
    product.save(update_fields=[*data.keys(), "updated_at"])
    return product


def inactivate_product(*, product: Product) -> Product:
    if not product.is_active:
        return product

    product.is_active = False
    product.save(update_fields=["is_active", "updated_at"])
    return product
