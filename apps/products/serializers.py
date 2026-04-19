from rest_framework import serializers

from apps.products.models import Product


class ProductListSerializer(serializers.ModelSerializer):
    company_id = serializers.UUIDField(read_only=True)
    company_name = serializers.CharField(source="company.name", read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "company_id",
            "company_name",
            "name",
            "short_description",
            "sku",
            "category",
            "sale_price",
            "stock",
            "unit",
            "is_active",
        ]


class ProductDetailSerializer(ProductListSerializer):
    class Meta(ProductListSerializer.Meta):
        fields = ProductListSerializer.Meta.fields + [
            "cost_price",
            "created_at",
            "updated_at",
        ]


class ProductWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            "name",
            "short_description",
            "sku",
            "category",
            "sale_price",
            "cost_price",
            "stock",
            "unit",
        ]
        extra_kwargs = {
            "short_description": {"required": False},
            "category": {"required": False},
            "cost_price": {"required": False},
            "stock": {"required": False},
            "unit": {"required": False},
        }

    def validate_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Nome do produto e obrigatorio.")
        return value.strip()

    def validate_sku(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("SKU e obrigatorio.")
        return value.strip()

    def validate_sale_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Preco de venda deve ser maior que zero.")
        return value

    def validate_cost_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Preco de custo nao pode ser negativo.")
        return value

    def validate_stock(self, value):
        if value < 0:
            raise serializers.ValidationError("Estoque nao pode ser negativo.")
        return value

    def validate(self, attrs):
        company_id = self.context.get("company_id")
        if not company_id:
            raise serializers.ValidationError({"company_id": "Empresa e obrigatoria."})

        sku = attrs.get("sku")
        if sku:
            queryset = Product.objects.filter(company_id=company_id, sku__iexact=sku)
            if self.instance is not None:
                queryset = queryset.exclude(id=self.instance.id)
            if queryset.exists():
                raise serializers.ValidationError(
                    {"sku": "Ja existe um produto com este SKU para esta empresa."}
                )

        return attrs


class ProductCreateSerializer(ProductWriteSerializer):
    class Meta(ProductWriteSerializer.Meta):
        extra_kwargs = {
            **ProductWriteSerializer.Meta.extra_kwargs,
            "name": {"required": True},
            "sku": {"required": True},
            "sale_price": {"required": True},
        }


class ProductUpdateSerializer(ProductWriteSerializer):
    class Meta(ProductWriteSerializer.Meta):
        extra_kwargs = {
            **ProductWriteSerializer.Meta.extra_kwargs,
            "name": {"required": False},
            "sku": {"required": False},
            "sale_price": {"required": False},
        }
