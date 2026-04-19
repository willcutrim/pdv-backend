from rest_framework import status

from apps.accounts import selectors
from apps.accounts import services
from apps.accounts.serializers import (
    AccountUserCreateSerializer,
    AccountUserDetailSerializer,
    AccountUserInactivateSerializer,
    AccountUserListSerializer,
    AccountUserUpdateSerializer,
)
from core.permissions import CanManageAccounts
from core.responses import success_response
from core.views import (
    BaseListAPIView,
    BaseRetrieveAPIView,
    CompanyScopedAPIViewMixin,
    QueryParamParsingMixin,
)


class AccountUserListAPIView(
    CompanyScopedAPIViewMixin,
    QueryParamParsingMixin,
    BaseListAPIView,
):
    serializer_class = AccountUserListSerializer
    permission_classes = (CanManageAccounts,)

    def get_queryset(self):
        return selectors.list_users_by_company(
            company_id=self.get_company_id(),
            is_active=self.get_bool_query_param("ativo"),
            membership_is_active=self.get_bool_query_param("vinculo_ativo"),
            profile=self.request.query_params.get("perfil"),
            name=self.request.query_params.get("nome"),
            email=self.request.query_params.get("email"),
        )

    def post(self, request, *args, **kwargs):
        company_id = self.get_company_id()
        serializer = AccountUserCreateSerializer(
            data=request.data,
            context={"company_id": company_id},
        )
        serializer.is_valid(raise_exception=True)

        membership = services.create_user(
            company_id=company_id,
            data=serializer.validated_data,
        )
        return success_response(
            data=AccountUserDetailSerializer(membership).data,
            message="Usuario criado com sucesso.",
            status=status.HTTP_201_CREATED,
        )


class AccountUserDetailAPIView(CompanyScopedAPIViewMixin, BaseRetrieveAPIView):
    serializer_class = AccountUserDetailSerializer
    permission_classes = (CanManageAccounts,)

    def get_object(self):
        return selectors.get_user_company_membership(
            company_id=self.get_company_id(),
            user_id=self.kwargs["user_id"],
        )

    def put(self, request, *args, **kwargs):
        return self._update(request, partial=False)

    def patch(self, request, *args, **kwargs):
        return self._update(request, partial=True)

    def _update(self, request, *, partial: bool):
        membership = self.get_object()
        serializer = AccountUserUpdateSerializer(
            data=request.data,
            partial=partial,
            context={"company_id": membership.company_id},
        )
        serializer.is_valid(raise_exception=True)

        membership = services.update_user(
            membership=membership,
            data=serializer.validated_data,
        )
        return success_response(
            data=AccountUserDetailSerializer(membership).data,
            message="Usuario atualizado com sucesso.",
        )


class AccountUserInactivateAPIView(CompanyScopedAPIViewMixin, BaseRetrieveAPIView):
    serializer_class = AccountUserDetailSerializer
    permission_classes = (CanManageAccounts,)

    def get_object(self):
        return selectors.get_user_company_membership(
            company_id=self.get_company_id(),
            user_id=self.kwargs["user_id"],
        )

    def post(self, request, *args, **kwargs):
        serializer = AccountUserInactivateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        membership = services.inactivate_user_membership(
            membership=self.get_object(),
            inactivate_user=serializer.validated_data["inactivate_user"],
        )
        return success_response(
            data=AccountUserDetailSerializer(membership).data,
            message="Usuario inativado com sucesso.",
        )

    def patch(self, request, *args, **kwargs):
        return self.post(request, *args, **kwargs)
