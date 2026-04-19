from django.contrib import admin

from apps.customers.models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("name", "company", "document", "phone", "email", "is_active", "created_at")
    list_filter = ("company", "is_active", "birth_date", "created_at")
    search_fields = ("name", "document", "email", "phone", "company__name")
    autocomplete_fields = ("company",)
    list_select_related = ("company",)
    readonly_fields = ("id", "created_at", "updated_at")
    ordering = ("name",)

    fieldsets = (
        ("Empresa", {"fields": ("company",)}),
        ("Dados pessoais", {"fields": ("name", "document", "birth_date")}),
        ("Contato", {"fields": ("phone", "email")}),
        ("Observacoes", {"fields": ("notes",)}),
        ("Status", {"fields": ("is_active",)}),
        ("Controle", {"fields": ("id", "created_at", "updated_at")}),
    )
