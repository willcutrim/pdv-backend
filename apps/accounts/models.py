from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.conf import settings
from django.db import models

from apps.accounts.managers import UserManager
from core.models import ActiveModel, BaseModel


class User(BaseModel, AbstractBaseUser, PermissionsMixin):
    name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=32, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)
    is_staff = models.BooleanField(default=False)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]

    class Meta:
        ordering = ["name"]
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"

    def __str__(self) -> str:
        return self.name or self.email


class UserCompany(BaseModel, ActiveModel):
    class Profile(models.TextChoices):
        ADMIN = "admin", "Admin"
        MANAGER = "gerente", "Gerente"
        SELLER = "vendedor", "Vendedor"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="company_memberships",
    )
    company = models.ForeignKey(
        "companies.Company",
        on_delete=models.CASCADE,
        related_name="user_memberships",
    )
    profile = models.CharField(max_length=20, choices=Profile.choices)

    class Meta:
        ordering = ["company__name", "user__name"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "company"],
                name="unique_user_company_membership",
            ),
        ]
        verbose_name = "vinculo de usuario com empresa"
        verbose_name_plural = "vinculos de usuarios com empresas"

    def __str__(self) -> str:
        return f"{self.user} - {self.company} ({self.get_profile_display()})"
