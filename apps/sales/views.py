from rest_framework import status

from apps.sales import selectors
from apps.sales import services
from apps.sales.serializers import (
    SaleCancelSerializer,
    SaleCreateSerializer,
    SaleDetailSerializer,
    SaleListSerializer,
)
from core.permissions import CanAccessSales, CanCancelSales
from core.responses import success_response
from core.views import (
    BaseAPIView,
    BaseListAPIView,
    BaseRetrieveAPIView,
    CompanyScopedAPIViewMixin,
    QueryParamParsingMixin,
)


class SaleListAPIView(
    CompanyScopedAPIViewMixin,
    QueryParamParsingMixin,
    BaseListAPIView,
):
    serializer_class = SaleListSerializer
    permission_classes = (CanAccessSales,)

    def get_queryset(self):
        return selectors.list_sales_by_company(
            company_id=self.get_company_id(),
            status=self.request.query_params.get("status"),
            operator_id=self.request.query_params.get("operador"),
            start_date=self.get_date_query_param("data_inicial"),
            end_date=self.get_date_query_param("data_final"),
        )

    def post(self, request, *args, **kwargs):
        company_id = self.get_company_id()
        serializer = SaleCreateSerializer(
            data=request.data,
            context={"company_id": company_id, "user": request.user},
        )
        serializer.is_valid(raise_exception=True)

        sale = services.create_sale(
            company_id=company_id,
            data=serializer.validated_data,
        )
        sale = selectors.get_sale_with_items_by_company(
            company_id=company_id,
            sale_id=sale.id,
        )
        return success_response(
            data=SaleDetailSerializer(sale).data,
            message="Venda criada com sucesso.",
            status=status.HTTP_201_CREATED,
        )


class SaleDetailAPIView(CompanyScopedAPIViewMixin, BaseRetrieveAPIView):
    serializer_class = SaleDetailSerializer
    permission_classes = (CanAccessSales,)

    def get_object(self):
        return selectors.get_sale_with_items_by_company(
            company_id=self.get_company_id(),
            sale_id=self.kwargs["pk"],
        )


class SaleCancelAPIView(CompanyScopedAPIViewMixin, BaseAPIView):
    permission_classes = (CanCancelSales,)

    def post(self, request, *args, **kwargs):
        company_id = self.get_company_id()
        serializer = SaleCancelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        sale = services.cancel_sale(
            sale_id=self.kwargs["pk"],
            company_id=company_id,
            canceled_by_id=request.user.id,
            data=serializer.validated_data,
        )
        sale = selectors.get_sale_with_items_by_company(
            company_id=company_id,
            sale_id=sale.id,
        )
        return success_response(
            data=SaleDetailSerializer(sale).data,
            message="Venda cancelada com sucesso.",
        )
