from rest_framework import serializers


class DashboardKPISerializer(serializers.Serializer):
    sales_today = serializers.FloatField()
    products_count = serializers.IntegerField()
    customers_count = serializers.IntegerField()
    average_ticket = serializers.FloatField()
    canceled_sales_count = serializers.IntegerField()


class DashboardChartPointSerializer(serializers.Serializer):
    label = serializers.CharField()
    value = serializers.FloatField()


class DashboardRecentSaleSerializer(serializers.Serializer):
    code = serializers.CharField()
    customer = serializers.SerializerMethodField()
    operator = serializers.CharField(source="operator.name")
    total = serializers.FloatField()
    status = serializers.CharField()
    payment_method = serializers.CharField()
    created_at = serializers.DateTimeField(source="performed_at")

    def get_customer(self, obj):
        return obj.customer.name if obj.customer else None


class DashboardLowStockProductSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    name = serializers.CharField()
    sku = serializers.CharField()
    stock = serializers.FloatField()
    category = serializers.CharField(allow_blank=True)


class DashboardSummarySerializer(serializers.Serializer):
    kpis = DashboardKPISerializer()
    sales_by_day = DashboardChartPointSerializer(many=True)
    sales_trend = DashboardChartPointSerializer(many=True)
    sales_by_payment_method = DashboardChartPointSerializer(many=True)
    recent_sales = DashboardRecentSaleSerializer(many=True)
    low_stock_products = DashboardLowStockProductSerializer(many=True)
