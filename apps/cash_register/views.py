from rest_framework import status

from apps.cash_register import selectors
from apps.cash_register import services
from apps.cash_register.serializers import (
    CashRegisterDetailSerializer,
    CashRegisterCloseSerializer,
    CashRegisterListSerializer,
    CashRegisterOpenSerializer,
)
from core.permissions import CanAccessCashRegister
from core.responses import success_response
from core.views import (
    BaseAPIView,
    BaseListAPIView,
    BaseRetrieveAPIView,
    CompanyScopedAPIViewMixin,
)


class CashRegisterListAPIView(CompanyScopedAPIViewMixin, BaseListAPIView):
    serializer_class = CashRegisterListSerializer
    permission_classes = (CanAccessCashRegister,)

    def get_queryset(self):
        return selectors.list_cash_registers_by_company(
            company_id=self.get_company_id(),
            status=self.request.query_params.get("status"),
            operator_id=self.request.query_params.get("operador"),
        )


class CashRegisterDetailAPIView(CompanyScopedAPIViewMixin, BaseRetrieveAPIView):
    serializer_class = CashRegisterDetailSerializer
    permission_classes = (CanAccessCashRegister,)

    def get_object(self):
        return selectors.get_cash_register_by_id_and_company(
            company_id=self.get_company_id(),
            cash_register_id=self.kwargs["pk"],
        )


class CashRegisterOpenAPIView(CompanyScopedAPIViewMixin, BaseAPIView):
    permission_classes = (CanAccessCashRegister,)

    def post(self, request, *args, **kwargs):
        company_id = self.get_company_id()
        serializer = CashRegisterOpenSerializer(
            data=request.data,
            context={"company_id": company_id, "user": request.user},
        )
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data.copy()
        operator_id = data.pop("operator_id")
        cash_register = services.open_cash_register(
            company_id=company_id,
            operator_id=operator_id,
            data=data,
        )
        return success_response(
            data=CashRegisterDetailSerializer(cash_register).data,
            message="Caixa aberto com sucesso.",
            status=status.HTTP_201_CREATED,
        )


class CashRegisterCloseAPIView(CompanyScopedAPIViewMixin, BaseAPIView):
    permission_classes = (CanAccessCashRegister,)

    def post(self, request, *args, **kwargs):
        company_id = self.get_company_id()
        serializer = CashRegisterCloseSerializer(
            data=request.data,
            context={"company_id": company_id},
        )
        serializer.is_valid(raise_exception=True)

        cash_register = services.close_cash_register(
            company_id=company_id,
            data=serializer.validated_data,
        )
        return success_response(
            data=CashRegisterDetailSerializer(cash_register).data,
            message="Caixa fechado com sucesso.",
        )
