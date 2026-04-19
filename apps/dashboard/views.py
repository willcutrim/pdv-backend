from rest_framework.response import Response

from apps.dashboard import selectors
from apps.dashboard.serializers import DashboardSummarySerializer
from core.permissions import HasCompanyMembership
from core.views import BaseAPIView, CompanyScopedAPIViewMixin


class DashboardSummaryAPIView(CompanyScopedAPIViewMixin, BaseAPIView):
    permission_classes = (HasCompanyMembership,)

    def get(self, request, *args, **kwargs):
        summary = selectors.get_dashboard_summary(company_id=self.get_company_id())
        serializer = DashboardSummarySerializer(summary)
        return Response(serializer.data)
