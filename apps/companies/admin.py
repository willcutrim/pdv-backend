from django.contrib import admin

from apps.companies.models import Company


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "document", "phone", "email", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("name", "document", "email", "phone")
    list_editable = ("is_active",)
    readonly_fields = ("id", "created_at", "updated_at")
    ordering = ("name",)

    fieldsets = (
        ("Dados da empresa", {"fields": ("name", "document", "phone", "email")}),
        ("Status", {"fields": ("is_active",)}),
        ("Controle", {"fields": ("id", "created_at", "updated_at")}),
    )
