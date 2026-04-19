from django.contrib import admin

from apps.products.models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "sku",
        "company",
        "category",
        "sale_price",
        "cost_price",
        "stock",
        "unit",
        "is_active",
    )
    list_filter = ("company", "category", "unit", "is_active")
    search_fields = ("name", "sku", "category", "short_description", "company__name")
    autocomplete_fields = ("company",)
    list_select_related = ("company",)
    readonly_fields = ("id", "created_at", "updated_at")
    ordering = ("name",)

    fieldsets = (
        ("Empresa", {"fields": ("company",)}),
        ("Identificacao", {"fields": ("name", "short_description", "sku", "category")}),
        ("Preco e estoque", {"fields": ("sale_price", "cost_price", "stock", "unit")}),
        ("Status", {"fields": ("is_active",)}),
        ("Controle", {"fields": ("id", "created_at", "updated_at")}),
    )
