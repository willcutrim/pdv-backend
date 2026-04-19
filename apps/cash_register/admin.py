from django.contrib import admin

from apps.cash_register.models import CashRegister


@admin.register(CashRegister)
class CashRegisterAdmin(admin.ModelAdmin):
    list_display = (
        "company",
        "operator",
        "status",
        "initial_amount",
        "opened_at",
        "closed_at",
        "checked_amount",
        "difference",
    )
    list_filter = ("status", "company", "opened_at", "closed_at")
    search_fields = ("company__name", "operator__name", "operator__email", "closing_notes")
    autocomplete_fields = ("company", "operator")
    list_select_related = ("company", "operator")
    readonly_fields = ("id", "created_at", "updated_at")
    ordering = ("-opened_at",)
    date_hierarchy = "opened_at"

    fieldsets = (
        ("Empresa e operador", {"fields": ("company", "operator")}),
        ("Abertura", {"fields": ("status", "initial_amount", "opened_at")}),
        (
            "Fechamento",
            {"fields": ("closed_at", "checked_amount", "difference", "closing_notes")},
        ),
        ("Controle", {"fields": ("id", "created_at", "updated_at")}),
    )
