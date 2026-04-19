from rest_framework import status

from apps.products import selectors
from apps.products import services
from apps.products.serializers import (
    ProductCreateSerializer,
    ProductDetailSerializer,
    ProductListSerializer,
    ProductUpdateSerializer,
)
from core.permissions import CanAccessProducts
from core.responses import success_response
from core.views import (
    BaseListAPIView,
    BaseRetrieveAPIView,
    CompanyScopedAPIViewMixin,
    QueryParamParsingMixin,
)


class ProductListAPIView(
    CompanyScopedAPIViewMixin,
    QueryParamParsingMixin,
    BaseListAPIView,
):
    serializer_class = ProductListSerializer
    permission_classes = (CanAccessProducts,)

    def get_queryset(self):
        return selectors.list_products_by_company(
            company_id=self.get_company_id(),
            is_active=self.get_bool_query_param("ativo"),
            in_stock=self.get_bool_query_param("em_estoque"),
            sku=self.request.query_params.get("sku"),
            name=self.request.query_params.get("nome"),
        )

    def post(self, request, *args, **kwargs):
        company_id = self.get_company_id()
        serializer = ProductCreateSerializer(
            data=request.data,
            context={"company_id": company_id},
        )
        serializer.is_valid(raise_exception=True)

        product = services.create_product(
            company_id=company_id,
            data=serializer.validated_data,
        )
        return success_response(
            data=ProductDetailSerializer(product).data,
            message="Produto criado com sucesso.",
            status=status.HTTP_201_CREATED,
        )


class ProductDetailAPIView(CompanyScopedAPIViewMixin, BaseRetrieveAPIView):
    serializer_class = ProductDetailSerializer
    permission_classes = (CanAccessProducts,)

    def get_object(self):
        return selectors.get_product_by_id_and_company(
            company_id=self.get_company_id(),
            product_id=self.kwargs["pk"],
        )

    def put(self, request, *args, **kwargs):
        return self._update(request, partial=False)

    def patch(self, request, *args, **kwargs):
        return self._update(request, partial=True)

    def _update(self, request, *, partial: bool):
        product = self.get_object()
        serializer = ProductUpdateSerializer(
            product,
            data=request.data,
            partial=partial,
            context={"company_id": product.company_id},
        )
        serializer.is_valid(raise_exception=True)

        product = services.update_product(
            product=product,
            data=serializer.validated_data,
        )
        return success_response(
            data=ProductDetailSerializer(product).data,
            message="Produto atualizado com sucesso.",
        )


class ProductInactivateAPIView(CompanyScopedAPIViewMixin, BaseRetrieveAPIView):
    serializer_class = ProductDetailSerializer
    permission_classes = (CanAccessProducts,)

    def get_object(self):
        return selectors.get_product_by_id_and_company(
            company_id=self.get_company_id(),
            product_id=self.kwargs["pk"],
        )

    def post(self, request, *args, **kwargs):
        product = services.inactivate_product(product=self.get_object())
        return success_response(
            data=ProductDetailSerializer(product).data,
            message="Produto inativado com sucesso.",
        )

    def patch(self, request, *args, **kwargs):
        return self.post(request, *args, **kwargs)
