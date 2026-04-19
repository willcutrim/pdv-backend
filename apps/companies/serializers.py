from rest_framework import serializers

from apps.companies.models import Company


class CompanyListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ["id", "name", "document", "phone", "email", "is_active"]


class CompanyDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = [
            "id",
            "name",
            "document",
            "phone",
            "email",
            "is_active",
            "created_at",
            "updated_at",
        ]
