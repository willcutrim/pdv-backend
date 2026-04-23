"""
Business operations for accounts.
"""

from django.db import transaction

from apps.accounts import repositories
from apps.accounts.models import User, UserCompany
from core.exceptions import ConflictError


def _normalize_email(email: str) -> str:
    return User.objects.normalize_email(email).lower()


def _get_user_by_email(email: str) -> User | None:
    return User.objects.filter(email__iexact=email).first()


@transaction.atomic
def create_user(*, company_id, data: dict) -> UserCompany:
    data = data.copy()
    profile = data.pop("profile")
    email = _normalize_email(data["email"])
    data["email"] = email

    user = _get_user_by_email(email)
    if user is None:
        user = repositories.create_user(data=data)
    else:
        user_update_data = {
            "name": data["name"],
            "phone": data.get("phone", ""),
            "is_active": True,
        }
        if data.get("password"):
            user_update_data["password"] = data["password"]
        user = repositories.update_user(user=user, data=user_update_data)

    membership = UserCompany.objects.filter(user=user, company_id=company_id).first()
    if membership is None:
        return repositories.create_membership(
            user=user,
            company_id=company_id,
            profile=profile,
        )

    if membership.is_active:
        raise ConflictError(
            message="Usuario ja possui vinculo ativo com esta empresa.",
            details={"email": "Ja existe um vinculo ativo para este email."},
        )

    return repositories.update_membership(
        membership=membership,
        data={"profile": profile, "is_active": True},
    )


@transaction.atomic
def update_user(*, membership: UserCompany, data: dict) -> UserCompany:
    data = data.copy()
    user_data = {}
    membership_data = {}

    for field in ["name", "email", "phone", "password"]:
        if field in data:
            user_data[field] = data[field]
    if "profile" in data:
        membership_data["profile"] = data["profile"]
    if "membership_is_active" in data:
        membership_data["is_active"] = data["membership_is_active"]

    if "email" in user_data:
        email = _normalize_email(user_data["email"])
        existing_user = _get_user_by_email(email)
        if existing_user is not None and existing_user.id != membership.user_id:
            raise ConflictError(
                message="Ja existe outro usuario com este email.",
                details={"email": "Email deve ser unico."},
            )
        user_data["email"] = email

    if membership_data.get("is_active") is True and not membership.user.is_active:
        user_data["is_active"] = True

    if user_data:
        repositories.update_user(user=membership.user, data=user_data)
    if membership_data:
        membership = repositories.update_membership(
            membership=membership,
            data=membership_data,
        )

    return membership


@transaction.atomic
def inactivate_user_membership(
    *,
    membership: UserCompany,
    inactivate_user: bool = False,
) -> UserCompany:
    membership = repositories.inactivate_membership(membership=membership)

    has_other_active_memberships = UserCompany.objects.filter(
        user=membership.user,
        is_active=True,
    ).exclude(id=membership.id).exists()

    if inactivate_user or not has_other_active_memberships:
        repositories.inactivate_user(user=membership.user)

    return membership
