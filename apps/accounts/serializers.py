from rest_framework import serializers

from apps.accounts.models import User, UserCompany


class AccountUserListSerializer(serializers.ModelSerializer):
    membership_id = serializers.UUIDField(source="id", read_only=True)
    user_id = serializers.UUIDField(source="user.id", read_only=True)
    name = serializers.CharField(source="user.name", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    phone = serializers.CharField(source="user.phone", read_only=True)
    user_is_active = serializers.BooleanField(source="user.is_active", read_only=True)
    membership_is_active = serializers.BooleanField(source="is_active", read_only=True)
    profile_display = serializers.CharField(source="get_profile_display", read_only=True)

    class Meta:
        model = UserCompany
        fields = [
            "membership_id",
            "user_id",
            "name",
            "email",
            "phone",
            "profile",
            "profile_display",
            "user_is_active",
            "membership_is_active",
        ]


class AccountUserDetailSerializer(AccountUserListSerializer):
    company_id = serializers.UUIDField(source="company.id", read_only=True)
    company_name = serializers.CharField(source="company.name", read_only=True)
    is_staff = serializers.BooleanField(source="user.is_staff", read_only=True)

    class Meta(AccountUserListSerializer.Meta):
        fields = AccountUserListSerializer.Meta.fields + [
            "company_id",
            "company_name",
            "is_staff",
            "created_at",
            "updated_at",
        ]


class AccountUserWriteSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150, required=True)
    email = serializers.EmailField(required=True)
    phone = serializers.CharField(max_length=32, required=False, allow_blank=True)
    profile = serializers.ChoiceField(choices=UserCompany.Profile.choices, required=True)
    password = serializers.CharField(
        required=False,
        allow_blank=False,
        write_only=True,
        style={"input_type": "password"},
    )

    def validate_name(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Nome do usuario e obrigatorio.")
        return value.strip()

    def validate_email(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Email do usuario e obrigatorio.")
        return User.objects.normalize_email(value).lower()

    def validate(self, attrs):
        company_id = self.context.get("company_id")
        if not company_id:
            raise serializers.ValidationError({"company_id": "Empresa e obrigatoria."})
        return attrs


class AccountUserCreateSerializer(AccountUserWriteSerializer):
    pass


class AccountUserUpdateSerializer(AccountUserWriteSerializer):
    name = serializers.CharField(max_length=150, required=False)
    email = serializers.EmailField(required=False)
    profile = serializers.ChoiceField(choices=UserCompany.Profile.choices, required=False)
    membership_is_active = serializers.BooleanField(required=False)


class AccountUserInactivateSerializer(serializers.Serializer):
    inactivate_user = serializers.BooleanField(required=False, default=False)
