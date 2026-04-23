from rest_framework import status

from apps.customers import selectors
from apps.customers import services
from apps.customers.serializers import (
    CustomerCreateSerializer,
    CustomerDetailSerializer,
    CustomerListSerializer,
    CustomerUpdateSerializer,
)
from core.permissions import CanAccessCustomers
from core.responses import success_response
from core.views import (
    BaseListAPIView,
    BaseRetrieveAPIView,
    CompanyScopedAPIViewMixin,
    QueryParamParsingMixin,
)


class CustomerListAPIView(
    CompanyScopedAPIViewMixin,
    QueryParamParsingMixin,
    BaseListAPIView,
):
    serializer_class = CustomerListSerializer
    permission_classes = (CanAccessCustomers,)

    def get_queryset(self):
        return selectors.list_customers_by_company(
            company_id=self.get_company_id(),
            is_active=self.get_bool_query_param("ativo"),
            name=self.request.query_params.get("nome"),
        )

    def post(self, request, *args, **kwargs):
        company_id = self.get_company_id()
        serializer = CustomerCreateSerializer(
            data=request.data,
            context={"company_id": company_id},
        )
        serializer.is_valid(raise_exception=True)

        customer = services.create_customer(
            company_id=company_id,
            data=serializer.validated_data,
        )
        return success_response(
            data=CustomerDetailSerializer(customer).data,
            message="Cliente criado com sucesso.",
            status=status.HTTP_201_CREATED,
        )


class CustomerDetailAPIView(CompanyScopedAPIViewMixin, BaseRetrieveAPIView):
    serializer_class = CustomerDetailSerializer
    permission_classes = (CanAccessCustomers,)

    def get_object(self):
        return selectors.get_customer_by_id_and_company(
            company_id=self.get_company_id(),
            customer_id=self.kwargs["pk"],
        )

    def put(self, request, *args, **kwargs):
        return self._update(request, partial=False)

    def patch(self, request, *args, **kwargs):
        return self._update(request, partial=True)

    def _update(self, request, *, partial: bool):
        customer = self.get_object()
        serializer = CustomerUpdateSerializer(
            customer,
            data=request.data,
            partial=partial,
            context={"company_id": customer.company_id},
        )
        serializer.is_valid(raise_exception=True)

        customer = services.update_customer(
            customer=customer,
            data=serializer.validated_data,
        )
        return success_response(
            data=CustomerDetailSerializer(customer).data,
            message="Cliente atualizado com sucesso.",
        )


class CustomerInactivateAPIView(CompanyScopedAPIViewMixin, BaseRetrieveAPIView):
    serializer_class = CustomerDetailSerializer
    permission_classes = (CanAccessCustomers,)

    def get_object(self):
        return selectors.get_customer_by_id_and_company(
            company_id=self.get_company_id(),
            customer_id=self.kwargs["pk"],
        )

    def post(self, request, *args, **kwargs):
        customer = services.inactivate_customer(customer=self.get_object())
        return success_response(
            data=CustomerDetailSerializer(customer).data,
            message="Cliente inativado com sucesso.",
        )

    def patch(self, request, *args, **kwargs):
        return self.post(request, *args, **kwargs)


class CustomerActivateAPIView(CompanyScopedAPIViewMixin, BaseRetrieveAPIView):
    serializer_class = CustomerDetailSerializer
    permission_classes = (CanAccessCustomers,)

    def get_object(self):
        return selectors.get_customer_by_id_and_company(
            company_id=self.get_company_id(),
            customer_id=self.kwargs["pk"],
        )

    def post(self, request, *args, **kwargs):
        customer = services.activate_customer(customer=self.get_object())
        return success_response(
            data=CustomerDetailSerializer(customer).data,
            message="Cliente ativado com sucesso.",
        )

    def patch(self, request, *args, **kwargs):
        return self.post(request, *args, **kwargs)
