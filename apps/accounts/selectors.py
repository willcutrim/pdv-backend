from django.shortcuts import get_object_or_404

from apps.accounts.models import UserCompany


def list_users_by_company(
    *,
    company_id,
    is_active=None,
    membership_is_active=None,
    profile: str | None = None,
    name: str | None = None,
    email: str | None = None,
):
    queryset = UserCompany.objects.select_related("user", "company").filter(
        company_id=company_id
    )

    if is_active is not None:
        queryset = queryset.filter(user__is_active=is_active)
    if membership_is_active is not None:
        queryset = queryset.filter(is_active=membership_is_active)
    if profile:
        queryset = queryset.filter(profile=profile)
    if name:
        queryset = queryset.filter(user__name__icontains=name)
    if email:
        queryset = queryset.filter(user__email__icontains=email)

    return queryset


def get_user_company_membership(*, user_id, company_id):
    return get_object_or_404(
        list_users_by_company(company_id=company_id),
        user_id=user_id,
    )


def get_user_by_id_for_company(*, user_id, company_id):
    return get_user_company_membership(user_id=user_id, company_id=company_id).user
