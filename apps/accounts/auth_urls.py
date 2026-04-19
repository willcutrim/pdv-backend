from django.urls import path

from apps.accounts.auth_views import LoginAPIView, MeAPIView, RefreshTokenAPIView


app_name = "auth"

urlpatterns = [
    path("login/", LoginAPIView.as_view(), name="login"),
    path("refresh/", RefreshTokenAPIView.as_view(), name="refresh"),
    path("me/", MeAPIView.as_view(), name="me"),
]
