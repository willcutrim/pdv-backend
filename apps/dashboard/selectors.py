from datetime import timedelta
from decimal import Decimal

from django.db.models import Avg, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from apps.customers.models import Customer
from apps.products.models import Product
from apps.sales.models import Sale


ZERO = Decimal("0.00")
WEEKDAY_LABELS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sab", "Dom"]


def _completed_sales_queryset(*, company_id):
    return Sale.objects.filter(
        company_id=company_id,
        status=Sale.Status.COMPLETED,
    )


def _date_range(days: int = 7):
    end_date = timezone.localdate()
    start_date = end_date - timedelta(days=days - 1)
    return start_date, end_date


def _weekday_label(date):
    return WEEKDAY_LABELS[date.weekday()]


def count_products(*, company_id) -> int:
    return Product.objects.filter(company_id=company_id, is_active=True).count()


def count_customers(*, company_id) -> int:
    return Customer.objects.filter(company_id=company_id, is_active=True).count()


def get_sales_today_total(*, company_id) -> Decimal:
    today = timezone.localdate()
    result = _completed_sales_queryset(company_id=company_id).filter(
        performed_at__date=today,
    ).aggregate(total=Sum("total"))
    return result["total"] or ZERO


def get_average_ticket_today(*, company_id) -> Decimal:
    today = timezone.localdate()
    result = _completed_sales_queryset(company_id=company_id).filter(
        performed_at__date=today,
    ).aggregate(average=Avg("total"))
    return result["average"] or ZERO


def count_canceled_sales_today(*, company_id) -> int:
    today = timezone.localdate()
    return Sale.objects.filter(
        company_id=company_id,
        status=Sale.Status.CANCELED,
        performed_at__date=today,
    ).count()


def get_kpis(*, company_id) -> dict:
    return {
        "sales_today": get_sales_today_total(company_id=company_id),
        "products_count": count_products(company_id=company_id),
        "customers_count": count_customers(company_id=company_id),
        "average_ticket": get_average_ticket_today(company_id=company_id),
        "canceled_sales_count": count_canceled_sales_today(company_id=company_id),
    }


def list_sales_by_day(*, company_id, days: int = 7) -> list[dict]:
    start_date, end_date = _date_range(days=days)
    rows = (
        _completed_sales_queryset(company_id=company_id)
        .filter(performed_at__date__gte=start_date, performed_at__date__lte=end_date)
        .annotate(
            day=TruncDate("performed_at", tzinfo=timezone.get_current_timezone()),
        )
        .values("day")
        .annotate(value=Sum("total"))
        .order_by("day")
    )
    values_by_day = {row["day"]: row["value"] or ZERO for row in rows}

    return [
        {
            "label": _weekday_label(start_date + timedelta(days=index)),
            "value": values_by_day.get(start_date + timedelta(days=index), ZERO),
        }
        for index in range(days)
    ]


def list_sales_trend(*, company_id, days: int = 7) -> list[dict]:
    return list_sales_by_day(company_id=company_id, days=days)


def list_sales_by_payment_method(*, company_id, days: int = 7) -> list[dict]:
    start_date, end_date = _date_range(days=days)
    rows = (
        _completed_sales_queryset(company_id=company_id)
        .filter(performed_at__date__gte=start_date, performed_at__date__lte=end_date)
        .values("payment_method")
        .annotate(value=Sum("total"))
        .order_by("payment_method")
    )
    payment_labels = dict(Sale.PaymentMethod.choices)

    return [
        {
            "label": payment_labels.get(row["payment_method"], row["payment_method"]),
            "value": row["value"] or ZERO,
        }
        for row in rows
    ]


def list_recent_sales(*, company_id, limit: int = 5):
    return (
        Sale.objects.select_related("customer", "operator")
        .filter(company_id=company_id)
        .order_by("-performed_at")[:limit]
    )


def list_low_stock_products(*, company_id, limit: int = 10):
    return (
        Product.objects.filter(
            company_id=company_id,
            is_active=True,
            stock__gte=0,
            stock__lte=5,
        )
        .only("id", "name", "sku", "stock", "category")
        .order_by("stock", "name")[:limit]
    )


def get_dashboard_summary(*, company_id) -> dict:
    sales_by_day = list_sales_by_day(company_id=company_id)

    return {
        "kpis": get_kpis(company_id=company_id),
        "sales_by_day": sales_by_day,
        "sales_trend": list(sales_by_day),
        "sales_by_payment_method": list_sales_by_payment_method(company_id=company_id),
        "recent_sales": list_recent_sales(company_id=company_id),
        "low_stock_products": list_low_stock_products(company_id=company_id),
    }
