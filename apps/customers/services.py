"""
Business operations for customers.
"""

from django.db import transaction

from apps.customers import repositories
from apps.customers.models import Customer


@transaction.atomic
def create_customer(*, company_id, data: dict) -> Customer:
    return repositories.create_customer(company_id=company_id, data=data)


@transaction.atomic
def update_customer(*, customer: Customer, data: dict) -> Customer:
    return repositories.update_customer(customer=customer, data=data)


@transaction.atomic
def inactivate_customer(*, customer: Customer) -> Customer:
    return repositories.inactivate_customer(customer=customer)

@transaction.atomic
def activate_customer(*, customer: Customer) -> Customer:
    return repositories.activate_customer(customer=customer)