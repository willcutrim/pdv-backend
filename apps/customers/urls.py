from django.urls import path

from apps.customers.views import (
    CustomerDetailAPIView,
    CustomerInactivateAPIView,
    CustomerListAPIView,
)


app_name = "customers"

urlpatterns = [
    path("", CustomerListAPIView.as_view(), name="customer-list"),
    path("<uuid:pk>/", CustomerDetailAPIView.as_view(), name="customer-detail"),
    path(
        "<uuid:pk>/inactivate/",
        CustomerInactivateAPIView.as_view(),
        name="customer-inactivate",
    ),
]
