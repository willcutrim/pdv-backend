"""
Write-side persistence operations for customers.
"""

from apps.customers.models import Customer


def create_customer(*, company_id, data: dict) -> Customer:
    return Customer.objects.create(company_id=company_id, **data)


def update_customer(*, customer: Customer, data: dict) -> Customer:
    for field, value in data.items():
        setattr(customer, field, value)
    customer.save(update_fields=[*data.keys(), "updated_at"])
    return customer


def inactivate_customer(*, customer: Customer) -> Customer:
    if not customer.is_active:
        return customer

    customer.is_active = False
    customer.save(update_fields=["is_active", "updated_at"])
    return customer

def activate_customer(*, customer: Customer) -> Customer:
    if customer.is_active:
        return customer

    customer.is_active = True
    customer.save(update_fields=["is_active", "updated_at"])
    return customer