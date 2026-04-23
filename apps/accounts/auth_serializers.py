from django.contrib.auth import get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from core.tenancy import (
    get_profile_permissions,
    list_active_memberships,
    resolve_request_membership,
    resolve_user_membership,
    serialize_membership,
)


def build_user_session_payload(*, user, membership, refresh=None, access=None) -> dict:
    data = {
        "user": {
            "id": str(user.id),
            "name": user.name,
            "email": user.email,
        },
        "current_company": {
            "id": str(membership.company_id),
            "name": membership.company.name,
        },
        "profile": membership.profile,
        "permissions": get_profile_permissions(membership.profile),
        "companies": [
            serialize_membership(item)
            for item in list_active_memberships(user).order_by("company__name")
        ],
    }

    if refresh is not None and access is not None:
        data["tokens"] = {
            "access": str(access),
            "refresh": str(refresh),
        }

    return data


class LoginSerializer(TokenObtainPairSerializer):
    company_id = serializers.UUIDField(required=False)

    def validate(self, attrs):
        attrs = attrs.copy()
        email = attrs.get(self.username_field)
        if isinstance(email, str):
            attrs[self.username_field] = get_user_model().objects.normalize_email(email).lower()

        super().validate(attrs)

        membership = resolve_user_membership(
            user=self.user,
            company_id=attrs.get("company_id"),
            allow_default=True,
        )

        refresh = RefreshToken.for_user(self.user)
        refresh["company_id"] = str(membership.company_id)
        refresh["profile"] = membership.profile

        access = refresh.access_token
        access["company_id"] = str(membership.company_id)
        access["profile"] = membership.profile

        return build_user_session_payload(
            user=self.user,
            membership=membership,
            refresh=refresh,
            access=access,
        )


class AuthenticatedUserSerializer(serializers.Serializer):
    def to_representation(self, user):
        request = self.context.get("request")
        if request is not None:
            membership = resolve_request_membership(request, allow_default=True)
        else:
            membership = resolve_user_membership(user=user, allow_default=True)

        return build_user_session_payload(user=user, membership=membership)
