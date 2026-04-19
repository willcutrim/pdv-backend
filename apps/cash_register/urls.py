from django.urls import path

from apps.cash_register.views import (
    CashRegisterCloseAPIView,
    CashRegisterDetailAPIView,
    CashRegisterListAPIView,
    CashRegisterOpenAPIView,
)


app_name = "cash_register"

urlpatterns = [
    path("", CashRegisterListAPIView.as_view(), name="cash-register-list"),
    path("open/", CashRegisterOpenAPIView.as_view(), name="cash-register-open"),
    path("close/", CashRegisterCloseAPIView.as_view(), name="cash-register-close"),
    path("<uuid:pk>/", CashRegisterDetailAPIView.as_view(), name="cash-register-detail"),
]
