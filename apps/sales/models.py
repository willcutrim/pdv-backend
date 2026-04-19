from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models import BaseModel


class Sale(BaseModel):
    class PaymentMethod(models.TextChoices):
        PIX = "pix", "Pix"
        CASH = "dinheiro", "Dinheiro"
        CARD = "cartao", "Cartao"
        BANK_SLIP = "boleto", "Boleto"

    class Status(models.TextChoices):
        COMPLETED = "concluida", "Concluida"
        CANCELED = "cancelada", "Cancelada"
        PENDING = "pendente", "Pendente"

    company = models.ForeignKey(
        "companies.Company",
        on_delete=models.PROTECT,
        related_name="sales",
    )
    cash_register = models.ForeignKey(
        "cash_register.CashRegister",
        on_delete=models.PROTECT,
        related_name="sales",
    )
    operator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="sales",
    )
    customer = models.ForeignKey(
        "customers.Customer",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sales",
    )
    code = models.CharField(max_length=32)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    performed_at = models.DateTimeField(default=timezone.now)
    canceled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="canceled_sales",
    )
    authorized_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="authorized_sale_cancellations",
    )
    canceled_at = models.DateTimeField(null=True, blank=True)
    cancellation_reason = models.TextField(blank=True)

    class Meta:
        ordering = ["-performed_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["company", "code"],
                name="unique_sale_code_per_company",
            ),
        ]
        indexes = [
            models.Index(fields=["company", "code"]),
            models.Index(fields=["company", "status"]),
            models.Index(fields=["company", "performed_at"]),
        ]
        verbose_name = "venda"
        verbose_name_plural = "vendas"

    def __str__(self) -> str:
        return self.code


class SaleItem(BaseModel):
    sale = models.ForeignKey(
        "sales.Sale",
        on_delete=models.CASCADE,
        related_name="items",
    )
    product = models.ForeignKey(
        "products.Product",
        on_delete=models.PROTECT,
        related_name="sale_items",
    )
    product_name = models.CharField(max_length=150)
    quantity = models.DecimalField(max_digits=12, decimal_places=3)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        ordering = ["created_at"]
        indexes = [models.Index(fields=["sale", "product"])]
        verbose_name = "item da venda"
        verbose_name_plural = "itens da venda"

    def __str__(self) -> str:
        return f"{self.product_name} x {self.quantity}"
