from django.utils.dateparse import parse_date
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.views import APIView
from rest_framework.viewsets import GenericViewSet

from common.utils import parse_bool
from core.tenancy import resolve_request_membership


class CurrentContextMixin:
    def get_current_user(self):
        return self.request.user

    def get_current_company(self):
        return resolve_request_membership(self.request).company

    def get_current_membership(self):
        return resolve_request_membership(self.request)

    def get_current_profile(self):
        return self.get_current_membership().profile

    def get_current_store(self):
        return getattr(self.request.user, "store", None)


class BaseAPIView(CurrentContextMixin, APIView):
    pass


class BaseListAPIView(CurrentContextMixin, ListAPIView):
    pass


class BaseRetrieveAPIView(CurrentContextMixin, RetrieveAPIView):
    pass


class BaseGenericViewSet(CurrentContextMixin, GenericViewSet):
    pass


class QueryParamParsingMixin:
    def get_bool_query_param(self, name: str):
        try:
            return parse_bool(self.request.query_params.get(name))
        except ValueError as exc:
            raise ValidationError({name: str(exc)}) from exc

    def get_date_query_param(self, name: str):
        value = self.request.query_params.get(name)
        if not value:
            return None

        parsed = parse_date(value)
        if parsed is None:
            raise ValidationError({name: "Use o formato YYYY-MM-DD."})
        return parsed


class CompanyScopedAPIViewMixin(CurrentContextMixin):
    company_query_param = "company_id"

    def get_company_id(self):
        return self.get_current_membership().company_id
