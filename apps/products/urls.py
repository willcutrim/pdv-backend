from django.urls import path

from apps.products.views import (
    ProductDetailAPIView,
    ProductInactivateAPIView,
    ProductListAPIView,
)


app_name = "products"

urlpatterns = [
    path("", ProductListAPIView.as_view(), name="product-list"),
    path("<uuid:pk>/", ProductDetailAPIView.as_view(), name="product-detail"),
    path(
        "<uuid:pk>/inactivate/",
        ProductInactivateAPIView.as_view(),
        name="product-inactivate",
    ),
]
