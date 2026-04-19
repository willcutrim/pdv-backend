"""
Write-side persistence operations for sales.
"""

from apps.sales.models import Sale, SaleItem


def create_sale(*, data: dict) -> Sale:
    return Sale.objects.create(**data)


def create_sale_item(*, sale: Sale, data: dict) -> SaleItem:
    return SaleItem.objects.create(sale=sale, **data)


def cancel_sale(*, sale: Sale, data: dict) -> Sale:
    for field, value in data.items():
        setattr(sale, field, value)
    sale.save(update_fields=[*data.keys(), "updated_at"])
    return sale
