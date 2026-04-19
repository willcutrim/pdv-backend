from django.db import models

from core.models import ActiveModel, BaseModel


class Company(BaseModel, ActiveModel):
    name = models.CharField(max_length=150)
    document = models.CharField(max_length=32, blank=True)
    phone = models.CharField(max_length=32, blank=True)
    email = models.EmailField(blank=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["document"]),
        ]
        verbose_name = "empresa"
        verbose_name_plural = "empresas"

    def __str__(self) -> str:
        return self.name
