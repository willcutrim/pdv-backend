from rest_framework import serializers

from apps.customers.models import Customer


class CustomerListSerializer(serializers.ModelSerializer):
    company_id = serializers.UUIDField(read_only=True)
    company_name = serializers.CharField(source="company.name", read_only=True)

    class Meta:
        model = Customer
        fields = [
            "id",
            "company_id",
            "company_name",
            "name",
            "phone",
            "email",
            "document",
            "birth_date",
            "is_active",
        ]


class CustomerDetailSerializer(CustomerListSerializer):
    class Meta(CustomerListSerializer.Meta):
        fields = CustomerListSerializer.Meta.fields + [
            "notes",
            "created_at",
            "updated_at",
        ]


class CustomerWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = [
            "name",
            "phone",
            "email",
            "document",
            "birth_date",
            "notes",
        ]
        extra_kwargs = {
            "email": {"required": False, "allow_blank": True},
            "document": {"required": False, "allow_blank": True},
            "birth_date": {"required": False},
            "notes": {"required": False, "allow_blank": True},
        }

    def validate_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Nome do cliente e obrigatorio.")
        return value.strip()

    def validate_phone(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Telefone do cliente e obrigatorio.")
        return value.strip()

    def validate_email(self, value):
        return value.strip().lower() if value else value

    def validate(self, attrs):
        company_id = self.context.get("company_id")
        if not company_id:
            raise serializers.ValidationError({"company_id": "Empresa e obrigatoria."})
        return attrs


class CustomerCreateSerializer(CustomerWriteSerializer):
    class Meta(CustomerWriteSerializer.Meta):
        extra_kwargs = {
            **CustomerWriteSerializer.Meta.extra_kwargs,
            "name": {"required": True},
            "phone": {"required": True},
        }


class CustomerUpdateSerializer(CustomerWriteSerializer):
    class Meta(CustomerWriteSerializer.Meta):
        extra_kwargs = {
            **CustomerWriteSerializer.Meta.extra_kwargs,
            "name": {"required": False},
            "phone": {"required": False},
        }
