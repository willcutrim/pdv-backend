from django.urls import path

from apps.companies.views import CompanyDetailAPIView, CompanyListAPIView


app_name = "companies"

urlpatterns = [
    path("", CompanyListAPIView.as_view(), name="company-list"),
    path("<uuid:pk>/", CompanyDetailAPIView.as_view(), name="company-detail"),
]
