from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.auth.forms import ReadOnlyPasswordHashField

from apps.accounts.models import User, UserCompany


class UserCreationForm(forms.ModelForm):
    password1 = forms.CharField(label="Senha", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Confirmacao da senha", widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ("name", "email", "phone", "is_active", "is_staff", "is_superuser")

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("As senhas nao conferem.")

        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])

        if commit:
            user.save()
            self.save_m2m()

        return user


class UserChangeForm(forms.ModelForm):
    password = ReadOnlyPasswordHashField(label="Senha")

    class Meta:
        model = User
        fields = "__all__"


class UserCompanyInline(admin.TabularInline):
    model = UserCompany
    extra = 0
    autocomplete_fields = ("company",)
    fields = ("company", "profile", "is_active")


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    inlines = (UserCompanyInline,)

    list_display = ("name", "email", "phone", "is_active", "is_staff", "is_superuser")
    list_filter = ("is_active", "is_staff", "is_superuser", "groups")
    search_fields = ("name", "email", "phone")
    ordering = ("name",)
    readonly_fields = ("id", "last_login", "created_at", "updated_at")
    filter_horizontal = ("groups", "user_permissions")

    fieldsets = (
        ("Dados de acesso", {"fields": ("email", "password")}),
        ("Dados pessoais", {"fields": ("name", "phone")}),
        (
            "Permissoes",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Datas", {"fields": ("last_login", "created_at", "updated_at")}),
        ("Controle", {"fields": ("id",)}),
    )
    add_fieldsets = (
        (
            "Novo usuario",
            {
                "classes": ("wide",),
                "fields": (
                    "name",
                    "email",
                    "phone",
                    "password1",
                    "password2",
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                ),
            },
        ),
    )


@admin.register(UserCompany)
class UserCompanyAdmin(admin.ModelAdmin):
    list_display = ("user", "company", "profile", "is_active", "created_at")
    list_filter = ("profile", "is_active", "company")
    search_fields = ("user__name", "user__email", "company__name")
    autocomplete_fields = ("user", "company")
    list_select_related = ("user", "company")
    readonly_fields = ("id", "created_at", "updated_at")
    ordering = ("company__name", "user__name")

    fieldsets = (
        ("Vinculo", {"fields": ("user", "company", "profile", "is_active")}),
        ("Controle", {"fields": ("id", "created_at", "updated_at")}),
    )
