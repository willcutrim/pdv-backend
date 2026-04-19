from django.urls import path

from apps.accounts.views import (
    AccountUserDetailAPIView,
    AccountUserInactivateAPIView,
    AccountUserListAPIView,
)


app_name = "accounts"

urlpatterns = [
    path("", AccountUserListAPIView.as_view(), name="account-user-list"),
    path("<uuid:user_id>/", AccountUserDetailAPIView.as_view(), name="account-user-detail"),
    path(
        "<uuid:user_id>/inactivate/",
        AccountUserInactivateAPIView.as_view(),
        name="account-user-inactivate",
    ),
]
