from rest_framework.permissions import BasePermission

from core.tenancy import (
    ADMIN_OR_MANAGER,
    ALL_PROFILES,
    PROFILE_ADMIN,
    PROFILE_MANAGER,
    PROFILE_SELLER,
    resolve_request_membership,
)


def get_user_profile(user):
    return getattr(user, "profile", None) or getattr(user, "role", None)


class IsAuthenticatedAndActive(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and getattr(request.user, "is_active", False)
        )


class HasAnyProfile(BasePermission):
    allowed_profiles: set[str] = set()

    def has_permission(self, request, view):
        if not IsAuthenticatedAndActive().has_permission(request, view):
            return False
        membership = resolve_request_membership(request)
        return membership.profile in self.allowed_profiles


class IsAdmin(HasAnyProfile):
    allowed_profiles = {PROFILE_ADMIN}


class IsManager(HasAnyProfile):
    allowed_profiles = {PROFILE_MANAGER}


class IsSeller(HasAnyProfile):
    allowed_profiles = {PROFILE_SELLER}


class HasCompanyMembership(BasePermission):
    def has_permission(self, request, view):
        if not IsAuthenticatedAndActive().has_permission(request, view):
            return False
        resolve_request_membership(request)
        return True


class IsAdminOrManager(HasAnyProfile):
    allowed_profiles = ADMIN_OR_MANAGER


class IsAdminOrManagerOrSeller(HasAnyProfile):
    allowed_profiles = ALL_PROFILES


class CanAccessProducts(BasePermission):
    def has_permission(self, request, view):
        if not IsAuthenticatedAndActive().has_permission(request, view):
            return False
        membership = resolve_request_membership(request)
        if request.method in {"GET", "HEAD", "OPTIONS"}:
            return membership.profile in ALL_PROFILES
        return membership.profile in ADMIN_OR_MANAGER


class CanAccessCustomers(BasePermission):
    def has_permission(self, request, view):
        if not IsAuthenticatedAndActive().has_permission(request, view):
            return False
        membership = resolve_request_membership(request)
        if request.method in {"GET", "HEAD", "OPTIONS"}:
            return membership.profile in ALL_PROFILES
        return membership.profile in ADMIN_OR_MANAGER


class CanManageAccounts(IsAdmin):
    pass


class CanAccessCashRegister(IsAdminOrManager):
    pass


class CanAccessSales(BasePermission):
    def has_permission(self, request, view):
        if not IsAuthenticatedAndActive().has_permission(request, view):
            return False
        membership = resolve_request_membership(request)
        return membership.profile in ALL_PROFILES


class CanCancelSales(BasePermission):
    def has_permission(self, request, view):
        if not IsAuthenticatedAndActive().has_permission(request, view):
            return False
        membership = resolve_request_membership(request)
        return membership.profile in ALL_PROFILES
