from django.shortcuts import get_object_or_404

from apps.accounts.models import UserCompany
from apps.companies.models import Company


def list_companies(*, is_active=None, name: str | None = None, document: str | None = None):
    queryset = Company.objects.all()

    if is_active is not None:
        queryset = queryset.filter(is_active=is_active)
    if name:
        queryset = queryset.filter(name__icontains=name)
    if document:
        queryset = queryset.filter(document__icontains=document)

    return queryset


def get_company_by_id(*, company_id):
    return get_object_or_404(Company.objects.all(), id=company_id)


def list_companies_for_user(
    *,
    user,
    is_active=None,
    name: str | None = None,
    document: str | None = None,
):
    company_ids = UserCompany.objects.filter(
        user=user,
        user__is_active=True,
        is_active=True,
        company__is_active=True,
    ).values("company_id")
    queryset = Company.objects.filter(id__in=company_ids)

    if is_active is not None:
        queryset = queryset.filter(is_active=is_active)
    if name:
        queryset = queryset.filter(name__icontains=name)
    if document:
        queryset = queryset.filter(document__icontains=document)

    return queryset


def get_company_by_id_for_user(*, user, company_id):
    return get_object_or_404(list_companies_for_user(user=user), id=company_id)
