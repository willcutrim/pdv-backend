from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models import BaseModel


class CashRegister(BaseModel):
    class Status(models.TextChoices):
        OPEN = "aberto", "Aberto"
        CLOSED = "fechado", "Fechado"

    company = models.ForeignKey(
        "companies.Company",
        on_delete=models.PROTECT,
        related_name="cash_registers",
    )
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="cash_registers",
    )
    initial_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    opened_at = models.DateTimeField(default=timezone.now)
    closed_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    checked_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    difference = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    closing_notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-opened_at"]
        indexes = [
            models.Index(fields=["company", "status"]),
            models.Index(fields=["company", "opened_at"]),
        ]
        verbose_name = "caixa"
        verbose_name_plural = "caixas"

    def __str__(self) -> str:
        return f"Caixa {self.company} - {self.opened_at:%d/%m/%Y %H:%M}"
