from rest_framework import serializers

from apps.accounts.models import UserCompany
from apps.cash_register.models import CashRegister
from apps.customers.models import Customer
from apps.products.models import Product
from apps.sales.models import Sale, SaleItem
from core.tenancy import ADMIN_OR_MANAGER


class SaleItemSerializer(serializers.ModelSerializer):
    product_id = serializers.UUIDField(read_only=True)

    class Meta:
        model = SaleItem
        fields = [
            "id",
            "product_id",
            "product_name",
            "quantity",
            "unit_price",
            "subtotal",
        ]


class SaleListSerializer(serializers.ModelSerializer):
    company_id = serializers.UUIDField(read_only=True)
    company_name = serializers.CharField(source="company.name", read_only=True)
    cash_register_id = serializers.UUIDField(read_only=True)
    operator_id = serializers.UUIDField(read_only=True)
    operator_name = serializers.CharField(source="operator.name", read_only=True)
    customer_id = serializers.SerializerMethodField()
    customer_name = serializers.SerializerMethodField()
    payment_method_display = serializers.CharField(
        source="get_payment_method_display",
        read_only=True,
    )
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Sale
        fields = [
            "id",
            "company_id",
            "company_name",
            "cash_register_id",
            "operator_id",
            "operator_name",
            "customer_id",
            "customer_name",
            "code",
            "payment_method",
            "payment_method_display",
            "status",
            "status_display",
            "subtotal",
            "total",
            "performed_at",
        ]

    def get_customer_id(self, obj):
        return obj.customer_id

    def get_customer_name(self, obj):
        return obj.customer.name if obj.customer else None


class SaleDetailSerializer(SaleListSerializer):
    items = SaleItemSerializer(many=True, read_only=True)
    canceled_by_id = serializers.SerializerMethodField()
    canceled_by_name = serializers.SerializerMethodField()
    authorized_by_id = serializers.SerializerMethodField()
    authorized_by_name = serializers.SerializerMethodField()

    class Meta(SaleListSerializer.Meta):
        fields = SaleListSerializer.Meta.fields + [
            "items",
            "canceled_by_id",
            "canceled_by_name",
            "authorized_by_id",
            "authorized_by_name",
            "canceled_at",
            "cancellation_reason",
            "created_at",
            "updated_at",
        ]

    def get_canceled_by_id(self, obj):
        return obj.canceled_by_id

    def get_canceled_by_name(self, obj):
        return obj.canceled_by.name if obj.canceled_by else None

    def get_authorized_by_id(self, obj):
        return obj.authorized_by_id

    def get_authorized_by_name(self, obj):
        return obj.authorized_by.name if obj.authorized_by else None


class SaleItemCreateSerializer(serializers.Serializer):
    product_id = serializers.UUIDField(required=True)
    quantity = serializers.DecimalField(
        max_digits=12,
        decimal_places=3,
        min_value=0,
        required=True,
    )

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Quantidade deve ser maior que zero.")
        return value


class SaleCreateSerializer(serializers.Serializer):
    cash_register_id = serializers.UUIDField(required=True)
    operator_id = serializers.UUIDField(required=False)
    customer_id = serializers.UUIDField(required=False, allow_null=True)
    code = serializers.CharField(max_length=32, required=False, allow_blank=False)
    payment_method = serializers.ChoiceField(choices=Sale.PaymentMethod.choices)
    items = SaleItemCreateSerializer(many=True, required=True)
    total = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,
        min_value=0,
    )

    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError("Informe ao menos um item.")
        return value

    def validate(self, attrs):
        company_id = self.context.get("company_id")
        current_user = self.context.get("user")
        if not company_id:
            raise serializers.ValidationError({"company_id": "Empresa e obrigatoria."})

        operator_id = attrs.get("operator_id") or getattr(current_user, "id", None)
        if not operator_id:
            raise serializers.ValidationError({"operator_id": "Operador e obrigatorio."})

        current_membership = UserCompany.objects.filter(
            user=current_user,
            company_id=company_id,
            is_active=True,
            user__is_active=True,
        ).first()
        if current_membership is None:
            raise serializers.ValidationError(
                {
                    "operator_id": (
                        "Usuario autenticado nao possui vinculo ativo com esta empresa."
                    )
                }
            )

        operator_is_different_user = str(operator_id) != str(current_user.id)
        if operator_is_different_user and current_membership.profile not in ADMIN_OR_MANAGER:
            raise serializers.ValidationError(
                {"operator_id": "Apenas admin ou gerente pode informar outro operador."}
            )

        if not UserCompany.objects.filter(
            user_id=operator_id,
            company_id=company_id,
            is_active=True,
            user__is_active=True,
        ).exists():
            raise serializers.ValidationError(
                {"operator_id": "Operador nao possui vinculo ativo com esta empresa."}
            )

        if not CashRegister.objects.filter(
            id=attrs["cash_register_id"],
            company_id=company_id,
            status=CashRegister.Status.OPEN,
        ).exists():
            raise serializers.ValidationError(
                {"cash_register_id": "Venda exige um caixa aberto."}
            )

        customer_id = attrs.get("customer_id")
        if customer_id and not Customer.objects.filter(
            id=customer_id,
            company_id=company_id,
            is_active=True,
        ).exists():
            raise serializers.ValidationError(
                {"customer_id": "Cliente nao encontrado ou inativo para esta empresa."}
            )

        code = attrs.get("code")
        if code and Sale.objects.filter(company_id=company_id, code=code).exists():
            raise serializers.ValidationError(
                {"code": "Ja existe uma venda com este codigo para esta empresa."}
            )

        product_ids = [item["product_id"] for item in attrs["items"]]
        products = Product.objects.filter(
            id__in=product_ids,
            company_id=company_id,
            is_active=True,
        )
        if products.count() != len(set(product_ids)):
            raise serializers.ValidationError(
                {"items": "Informe apenas produtos ativos da empresa."}
            )

        attrs["operator_id"] = operator_id
        return attrs


class SaleCancelSerializer(serializers.Serializer):
    cancellation_reason = serializers.CharField(required=True, allow_blank=False)
    authorized_by_id = serializers.UUIDField(required=False)

    def validate_cancellation_reason(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Motivo do cancelamento e obrigatorio.")
        return value.strip()
