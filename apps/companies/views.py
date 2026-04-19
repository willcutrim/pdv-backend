from apps.companies import selectors
from apps.companies.serializers import CompanyDetailSerializer, CompanyListSerializer
from core.permissions import IsAuthenticatedAndActive
from core.views import BaseListAPIView, BaseRetrieveAPIView, QueryParamParsingMixin


class CompanyListAPIView(QueryParamParsingMixin, BaseListAPIView):
    serializer_class = CompanyListSerializer
    permission_classes = (IsAuthenticatedAndActive,)

    def get_queryset(self):
        return selectors.list_companies_for_user(
            user=self.request.user,
            is_active=self.get_bool_query_param("ativo"),
            name=self.request.query_params.get("nome"),
            document=self.request.query_params.get("documento"),
        )


class CompanyDetailAPIView(BaseRetrieveAPIView):
    serializer_class = CompanyDetailSerializer
    permission_classes = (IsAuthenticatedAndActive,)

    def get_object(self):
        return selectors.get_company_by_id_for_user(
            user=self.request.user,
            company_id=self.kwargs["pk"],
        )
