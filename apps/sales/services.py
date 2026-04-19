"""
Business operations for sales.
"""

from decimal import Decimal, ROUND_HALF_UP
from uuid import uuid4

from django.db import transaction
from django.utils import timezone

from apps.accounts.models import UserCompany
from apps.cash_register.models import CashRegister
from apps.customers.models import Customer
from apps.products.models import Product
from apps.sales import repositories
from apps.sales.models import Sale
from core.exceptions import BusinessRuleError, ConflictError, NotFoundError


MONEY_QUANTIZER = Decimal("0.01")


def _money(value: Decimal) -> Decimal:
    return value.quantize(MONEY_QUANTIZER, rounding=ROUND_HALF_UP)


def _generate_sale_code(*, company_id) -> str:
    for _ in range(10):
        code = f"V{timezone.now():%Y%m%d%H%M%S}{uuid4().hex[:6].upper()}"
        if not Sale.objects.filter(company_id=company_id, code=code).exists():
            return code
    raise ConflictError(message="Nao foi possivel gerar um codigo unico para a venda.")


def _ensure_unique_sale_code(*, company_id, code: str) -> None:
    if Sale.objects.filter(company_id=company_id, code=code).exists():
        raise ConflictError(
            message="Ja existe uma venda com este codigo para esta empresa.",
            details={"code": "Codigo deve ser unico por empresa."},
        )


def _get_membership(*, user_id, company_id) -> UserCompany:
    membership = UserCompany.objects.select_related("user").filter(
        user_id=user_id,
        company_id=company_id,
        is_active=True,
        user__is_active=True,
    ).first()
    if membership is None:
        raise BusinessRuleError(
            message="Usuario nao possui vinculo ativo com esta empresa.",
            details={"user_id": "Usuario invalido para a empresa."},
        )
    return membership


def _is_admin_or_manager(profile: str) -> bool:
    return profile in {
        UserCompany.Profile.ADMIN,
        UserCompany.Profile.MANAGER,
    }


def _get_open_cash_register(*, cash_register_id, company_id) -> CashRegister:
    cash_register = CashRegister.objects.select_for_update().filter(
        id=cash_register_id,
        company_id=company_id,
    ).first()
    if cash_register is None:
        raise NotFoundError(message="Caixa nao encontrado.")
    if cash_register.status != CashRegister.Status.OPEN:
        raise BusinessRuleError(
            message="Venda exige um caixa aberto.",
            details={"cash_register_id": "Informe um caixa aberto."},
        )
    return cash_register


def _get_customer(*, customer_id, company_id) -> Customer | None:
    if not customer_id:
        return None

    customer = Customer.objects.filter(
        id=customer_id,
        company_id=company_id,
        is_active=True,
    ).first()
    if customer is None:
        raise BusinessRuleError(
            message="Cliente invalido para esta empresa.",
            details={"customer_id": "Cliente nao encontrado ou inativo."},
        )
    return customer


@transaction.atomic
def create_sale(*, company_id, data: dict) -> Sale:
    data = data.copy()
    items_data = data.pop("items")
    provided_total = data.pop("total", None)

    operator_id = data["operator_id"]
    _get_membership(user_id=operator_id, company_id=company_id)
    cash_register = _get_open_cash_register(
        cash_register_id=data["cash_register_id"],
        company_id=company_id,
    )
    customer = _get_customer(customer_id=data.get("customer_id"), company_id=company_id)

    product_ids = [item["product_id"] for item in items_data]
    products_by_id = {
        product.id: product
        for product in Product.objects.select_for_update().filter(
            id__in=product_ids,
            company_id=company_id,
            is_active=True,
        )
    }

    if len(products_by_id) != len(set(product_ids)):
        raise BusinessRuleError(
            message="Um ou mais produtos sao invalidos para esta empresa.",
            details={"items": "Informe apenas produtos ativos da empresa."},
        )

    sale_items = []
    subtotal = Decimal("0.00")
    for item_data in items_data:
        product = products_by_id[item_data["product_id"]]
        quantity = item_data["quantity"]

        if product.stock < quantity:
            raise BusinessRuleError(
                message=f"Estoque insuficiente para o produto {product.name}.",
                details={
                    "product_id": str(product.id),
                    "stock": str(product.stock),
                    "quantity": str(quantity),
                },
            )

        item_subtotal = _money(product.sale_price * quantity)
        subtotal += item_subtotal
        sale_items.append(
            {
                "product": product,
                "product_name": product.name,
                "quantity": quantity,
                "unit_price": product.sale_price,
                "subtotal": item_subtotal,
            }
        )

        product.stock -= quantity
        product.save(update_fields=["stock", "updated_at"])

    subtotal = _money(subtotal)
    total = subtotal
    if provided_total is not None and _money(provided_total) != total:
        raise BusinessRuleError(
            message="Total da venda nao confere com os itens informados.",
            details={"total": "Total deve ser igual a soma dos itens."},
        )

    code = data.get("code") or _generate_sale_code(company_id=company_id)
    _ensure_unique_sale_code(company_id=company_id, code=code)

    sale = repositories.create_sale(
        data={
            "company_id": company_id,
            "cash_register": cash_register,
            "operator_id": operator_id,
            "customer": customer,
            "code": code,
            "payment_method": data["payment_method"],
            "status": Sale.Status.COMPLETED,
            "subtotal": subtotal,
            "total": total,
        }
    )

    for sale_item in sale_items:
        repositories.create_sale_item(sale=sale, data=sale_item)

    return sale


@transaction.atomic
def cancel_sale(*, sale_id, company_id, canceled_by_id, data: dict) -> Sale:
    sale = (
        Sale.objects.select_for_update()
        .prefetch_related("items")
        .filter(id=sale_id, company_id=company_id)
        .first()
    )
    if sale is None:
        raise NotFoundError(message="Venda nao encontrada.")

    if sale.status == Sale.Status.CANCELED:
        raise BusinessRuleError(
            message="Venda ja esta cancelada.",
            details={"sale_id": "Informe uma venda ativa."},
        )

    canceled_by_membership = _get_membership(
        user_id=canceled_by_id,
        company_id=company_id,
    )
    authorized_by_id = data.get("authorized_by_id")

    if _is_admin_or_manager(canceled_by_membership.profile):
        authorized_by_id = authorized_by_id or canceled_by_id
    else:
        if not authorized_by_id:
            raise BusinessRuleError(
                message="Cancelamento por vendedor exige autorizacao.",
                details={"authorized_by_id": "Informe um admin ou gerente."},
            )
        authorized_membership = _get_membership(
            user_id=authorized_by_id,
            company_id=company_id,
        )
        if not _is_admin_or_manager(authorized_membership.profile):
            raise BusinessRuleError(
                message="Autorizador deve ser admin ou gerente.",
                details={"authorized_by_id": "Perfil sem permissao para autorizar."},
            )

    if authorized_by_id != canceled_by_id:
        authorized_membership = _get_membership(
            user_id=authorized_by_id,
            company_id=company_id,
        )
        if not _is_admin_or_manager(authorized_membership.profile):
            raise BusinessRuleError(
                message="Autorizador deve ser admin ou gerente.",
                details={"authorized_by_id": "Perfil sem permissao para autorizar."},
            )

    products_by_id = {
        product.id: product
        for product in Product.objects.select_for_update().filter(
            id__in=[item.product_id for item in sale.items.all()]
        )
    }
    for item in sale.items.all():
        product = products_by_id.get(item.product_id)
        if product is not None:
            product.stock += item.quantity
            product.save(update_fields=["stock", "updated_at"])

    return repositories.cancel_sale(
        sale=sale,
        data={
            "status": Sale.Status.CANCELED,
            "canceled_by_id": canceled_by_id,
            "authorized_by_id": authorized_by_id,
            "canceled_at": timezone.now(),
            "cancellation_reason": data["cancellation_reason"],
        },
    )
