from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include("apps.accounts.auth_urls")),
    path("api/v1/accounts/", include("apps.accounts.urls")),
    path("api/v1/companies/", include("apps.companies.urls")),
    path("api/v1/products/", include("apps.products.urls")),
    path("api/v1/customers/", include("apps.customers.urls")),
    path("api/v1/sales/", include("apps.sales.urls")),
    path(
        "api/v1/dashboard/",
        include("apps.dashboard.urls", namespace="dashboard_v1"),
    ),
    path("api/dashboard/", include("apps.dashboard.urls", namespace="dashboard")),
    path("api/v1/cash-register/", include("apps.cash_register.urls")),
    path("api/v1/permissions/", include("apps.permissions.urls")),
]
