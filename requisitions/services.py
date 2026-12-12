"""Business rules for reviewing requisitions (RN04 to RN08).

Both functions run inside a single atomic transaction. The status change
is a conditional UPDATE (``status='pending'``), so two clicks or two open
tabs can never review the same requisition twice.
"""
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from inventory.models import Product

from .models import Requisition


class ReviewError(Exception):
    """Base class for errors shown to the warehouse user."""


class RequisitionAlreadyReviewedError(ReviewError):
    def __init__(self):
        super().__init__('Esta requisição já foi analisada.')


class InsufficientStockError(ReviewError):
    def __init__(self, shortages):
        self.shortages = shortages
        details = '; '.join(
            f'{product.name} (pedido: {requested}, saldo: {product.quantity})'
            for product, requested in shortages
        )
        super().__init__(
            f'Estoque insuficiente. Nada foi descontado. {details}.'
        )


class MissingRejectionReasonError(ReviewError):
    def __init__(self):
        super().__init__('Informe o motivo da recusa.')


def _claim(requisition, user, new_status, **extra_fields):
    """Move a pending requisition to new_status or raise an error."""
    now = timezone.now()
    updated = Requisition.objects.filter(
        pk=requisition.pk,
        status=Requisition.Status.PENDING,
    ).update(
        status=new_status,
        reviewed_by=user,
        reviewed_at=now,
        updated_at=now,
        **extra_fields,
    )
    if not updated:
        raise RequisitionAlreadyReviewedError()
    return now


@transaction.atomic
def approve_requisition(requisition, user):
    """Approve the requisition and deduct every item from stock.

    All or nothing: if any item exceeds the current stock, the whole
    transaction is rolled back and nothing is deducted.
    """
    now = _claim(requisition, user, Requisition.Status.APPROVED)

    items = list(requisition.items.all())
    products = Product.objects.in_bulk([item.product_id for item in items])

    shortages = [
        (products[item.product_id], item.quantity)
        for item in items
        if products[item.product_id].quantity < item.quantity
    ]
    if shortages:
        raise InsufficientStockError(shortages)

    for item in items:
        updated = Product.objects.filter(
            pk=item.product_id,
            quantity__gte=item.quantity,
        ).update(
            quantity=F('quantity') - item.quantity,
            updated_at=now,
        )
        if not updated:
            product = Product.objects.get(pk=item.product_id)
            raise InsufficientStockError([(product, item.quantity)])

    requisition.refresh_from_db()
    return requisition


@transaction.atomic
def reject_requisition(requisition, user, reason):
    """Reject the requisition. Stock is not touched."""
    reason = (reason or '').strip()
    if not reason:
        raise MissingRejectionReasonError()

    _claim(
        requisition,
        user,
        Requisition.Status.REJECTED,
        rejection_reason=reason,
    )
    requisition.refresh_from_db()
    return requisition
