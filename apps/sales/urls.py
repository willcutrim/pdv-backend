from django.urls import path

from apps.sales.views import SaleCancelAPIView, SaleDetailAPIView, SaleListAPIView


app_name = "sales"

urlpatterns = [
    path("", SaleListAPIView.as_view(), name="sale-list"),
    path("<uuid:pk>/", SaleDetailAPIView.as_view(), name="sale-detail"),
    path("<uuid:pk>/cancel/", SaleCancelAPIView.as_view(), name="sale-cancel"),
]
