from rest_framework.exceptions import ValidationError

from core.exceptions import PermissionDeniedError


PROFILE_ADMIN = "admin"
PROFILE_MANAGER = "gerente"
PROFILE_SELLER = "vendedor"

ALL_PROFILES = {PROFILE_ADMIN, PROFILE_MANAGER, PROFILE_SELLER}
ADMIN_OR_MANAGER = {PROFILE_ADMIN, PROFILE_MANAGER}

PROFILE_PERMISSIONS = {
    PROFILE_ADMIN: {
        "manage_users",
        "manage_products",
        "manage_customers",
        "operate_sales",
        "cancel_sales",
        "manage_cash_register",
        "view_sales",
    },
    PROFILE_MANAGER: {
        "manage_products",
        "manage_customers",
        "operate_sales",
        "cancel_sales",
        "manage_cash_register",
        "view_sales",
    },
    PROFILE_SELLER: {
        "operate_sales",
        "view_sales",
        "view_products",
        "view_customers",
    },
}


def get_profile_permissions(profile: str | None) -> list[str]:
    return sorted(PROFILE_PERMISSIONS.get(profile, set()))


def list_active_memberships(user):
    from apps.accounts.models import UserCompany

    if not user or not getattr(user, "is_authenticated", False):
        return UserCompany.objects.none()

    return UserCompany.objects.select_related("company", "user").filter(
        user=user,
        user__is_active=True,
        is_active=True,
        company__is_active=True,
    )


def get_token_company_id(request):
    token = getattr(request, "auth", None)
    if token is not None and hasattr(token, "get"):
        return token.get("company_id")
    return None


def resolve_user_membership(*, user, company_id=None, allow_default=True):
    memberships = list_active_memberships(user)

    if company_id:
        membership = memberships.filter(company_id=company_id).first()
        if membership is None:
            raise PermissionDeniedError(
                message="Usuario nao possui acesso a esta empresa.",
                details={"company_id": "Empresa fora do escopo do usuario."},
            )
        return membership

    count = memberships.count()
    if count == 0:
        raise PermissionDeniedError(
            message="Usuario nao possui vinculo ativo com empresa.",
            details={"company_id": "Nenhuma empresa disponivel para este usuario."},
        )

    if allow_default:
        return memberships.order_by("company__name").first()

    if count == 1:
        return memberships.first()

    raise ValidationError({"company_id": "Informe a empresa do contexto atual."})


def resolve_request_membership(request, *, allow_default=False):
    cached = getattr(request, "_current_company_membership", None)
    if cached is not None:
        return cached

    token_company_id = get_token_company_id(request)
    query_company_id = request.query_params.get("company_id")
    company_id = token_company_id or query_company_id

    membership = resolve_user_membership(
        user=request.user,
        company_id=company_id,
        allow_default=allow_default,
    )

    request._current_company_membership = membership
    request.current_company_membership = membership
    request.current_company = membership.company
    request.current_profile = membership.profile

    request.user.company_membership = membership
    request.user.company = membership.company
    request.user.profile = membership.profile
    return membership


def serialize_membership(membership) -> dict:
    return {
        "membership_id": str(membership.id),
        "company_id": str(membership.company_id),
        "company_name": membership.company.name,
        "profile": membership.profile,
        "profile_display": membership.get_profile_display(),
        "permissions": get_profile_permissions(membership.profile),
    }
