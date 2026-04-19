from decimal import Decimal

from django.db import models

from core.models import ActiveModel, BaseModel


class Product(BaseModel, ActiveModel):
    company = models.ForeignKey(
        "companies.Company",
        on_delete=models.CASCADE,
        related_name="products",
    )
    name = models.CharField(max_length=150)
    short_description = models.CharField(max_length=255, blank=True)
    sku = models.CharField(max_length=64)
    category = models.CharField(max_length=100, blank=True)
    sale_price = models.DecimalField(max_digits=12, decimal_places=2)
    cost_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    stock = models.DecimalField(max_digits=12, decimal_places=3, default=Decimal("0.000"))
    unit = models.CharField(max_length=16, default="un")

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["company", "sku"],
                name="unique_product_sku_per_company",
            ),
        ]
        indexes = [
            models.Index(fields=["company", "name"]),
            models.Index(fields=["company", "sku"]),
            models.Index(fields=["company", "category"]),
        ]
        verbose_name = "produto"
        verbose_name_plural = "produtos"

    def __str__(self) -> str:
        return self.name
