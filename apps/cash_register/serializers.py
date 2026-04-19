from rest_framework import serializers

from apps.accounts.models import UserCompany
from apps.cash_register.models import CashRegister


class CashRegisterListSerializer(serializers.ModelSerializer):
    company_id = serializers.UUIDField(read_only=True)
    company_name = serializers.CharField(source="company.name", read_only=True)
    operator_id = serializers.UUIDField(read_only=True)
    operator_name = serializers.CharField(source="operator.name", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = CashRegister
        fields = [
            "id",
            "company_id",
            "company_name",
            "operator_id",
            "operator_name",
            "status",
            "status_display",
            "initial_amount",
            "opened_at",
            "closed_at",
        ]


class CashRegisterDetailSerializer(CashRegisterListSerializer):
    class Meta(CashRegisterListSerializer.Meta):
        fields = CashRegisterListSerializer.Meta.fields + [
            "checked_amount",
            "difference",
            "closing_notes",
            "created_at",
            "updated_at",
        ]


class CashRegisterOpenSerializer(serializers.Serializer):
    operator_id = serializers.UUIDField(required=False)
    initial_amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=0,
        required=True,
    )

    def validate_initial_amount(self, value):
        if value < 0:
            raise serializers.ValidationError("Valor inicial nao pode ser negativo.")
        return value

    def validate(self, attrs):
        company_id = self.context.get("company_id")
        current_user = self.context.get("user")
        if not company_id:
            raise serializers.ValidationError({"company_id": "Empresa e obrigatoria."})

        operator_id = attrs.get("operator_id") or getattr(current_user, "id", None)
        if not operator_id:
            raise serializers.ValidationError({"operator_id": "Operador e obrigatorio."})

        if not UserCompany.objects.filter(
            user_id=operator_id,
            company_id=company_id,
            is_active=True,
            user__is_active=True,
        ).exists():
            raise serializers.ValidationError(
                {"operator_id": "Operador nao possui vinculo ativo com esta empresa."}
            )

        if CashRegister.objects.filter(
            company_id=company_id,
            status=CashRegister.Status.OPEN,
        ).exists():
            raise serializers.ValidationError(
                {"company_id": "Ja existe um caixa aberto para esta empresa."}
            )

        attrs["operator_id"] = operator_id
        return attrs


class CashRegisterCloseSerializer(serializers.Serializer):
    cash_register_id = serializers.UUIDField(required=True)
    checked_amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=0,
        required=True,
    )
    closing_notes = serializers.CharField(required=False, allow_blank=True)

    def validate_checked_amount(self, value):
        if value < 0:
            raise serializers.ValidationError("Valor conferido nao pode ser negativo.")
        return value

    def validate(self, attrs):
        company_id = self.context.get("company_id")
        if not company_id:
            raise serializers.ValidationError({"company_id": "Empresa e obrigatoria."})

        exists = CashRegister.objects.filter(
            id=attrs["cash_register_id"],
            company_id=company_id,
        ).exists()
        if not exists:
            raise serializers.ValidationError(
                {"cash_register_id": "Caixa nao encontrado para esta empresa."}
            )

        return attrs
