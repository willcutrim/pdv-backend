from django.contrib import admin

from apps.sales.models import Sale, SaleItem


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0
    autocomplete_fields = ("product",)
    fields = ("product", "product_name", "quantity", "unit_price", "subtotal")


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "company",
        "cash_register",
        "customer",
        "operator",
        "payment_method",
        "status",
        "total",
        "performed_at",
    )
    list_filter = ("status", "payment_method", "company", "performed_at")
    search_fields = (
        "code",
        "company__name",
        "customer__name",
        "operator__name",
        "operator__email",
    )
    autocomplete_fields = (
        "company",
        "cash_register",
        "operator",
        "customer",
        "canceled_by",
        "authorized_by",
    )
    list_select_related = (
        "company",
        "cash_register",
        "operator",
        "customer",
        "canceled_by",
        "authorized_by",
    )
    readonly_fields = ("id", "created_at", "updated_at")
    ordering = ("-performed_at",)
    date_hierarchy = "performed_at"
    inlines = (SaleItemInline,)

    fieldsets = (
        ("Identificacao", {"fields": ("company", "code", "cash_register")}),
        ("Participantes", {"fields": ("operator", "customer")}),
        ("Pagamento", {"fields": ("payment_method", "status", "subtotal", "total")}),
        ("Data", {"fields": ("performed_at",)}),
        (
            "Cancelamento",
            {
                "fields": (
                    "canceled_by",
                    "authorized_by",
                    "canceled_at",
                    "cancellation_reason",
                )
            },
        ),
        ("Controle", {"fields": ("id", "created_at", "updated_at")}),
    )


@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = ("sale", "product_name", "product", "quantity", "unit_price", "subtotal")
    list_filter = ("sale__company", "created_at")
    search_fields = ("sale__code", "product_name", "product__name", "product__sku")
    autocomplete_fields = ("sale", "product")
    list_select_related = ("sale", "product")
    readonly_fields = ("id", "created_at", "updated_at")
    ordering = ("sale__performed_at", "created_at")

    fieldsets = (
        ("Venda", {"fields": ("sale",)}),
        ("Produto", {"fields": ("product", "product_name")}),
        ("Valores", {"fields": ("quantity", "unit_price", "subtotal")}),
        ("Controle", {"fields": ("id", "created_at", "updated_at")}),
    )
