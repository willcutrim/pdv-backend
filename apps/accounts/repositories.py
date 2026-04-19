"""
Write-side persistence operations for accounts.
"""

from apps.accounts.models import User, UserCompany


def create_user(*, data: dict) -> User:
    password = data.pop("password", None)
    user = User.objects.create_user(password=password, **data)
    return user


def update_user(*, user: User, data: dict) -> User:
    password = data.pop("password", None)

    for field, value in data.items():
        setattr(user, field, value)
    if password:
        user.set_password(password)

    update_fields = [*data.keys(), "updated_at"]
    if password:
        update_fields.append("password")
    user.save(update_fields=update_fields)
    return user


def create_membership(*, user: User, company_id, profile: str) -> UserCompany:
    return UserCompany.objects.create(
        user=user,
        company_id=company_id,
        profile=profile,
    )


def update_membership(*, membership: UserCompany, data: dict) -> UserCompany:
    for field, value in data.items():
        setattr(membership, field, value)
    membership.save(update_fields=[*data.keys(), "updated_at"])
    return membership


def inactivate_membership(*, membership: UserCompany) -> UserCompany:
    if not membership.is_active:
        return membership

    membership.is_active = False
    membership.save(update_fields=["is_active", "updated_at"])
    return membership


def inactivate_user(*, user: User) -> User:
    if not user.is_active:
        return user

    user.is_active = False
    user.save(update_fields=["is_active", "updated_at"])
    return user
