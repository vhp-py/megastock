from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse

from core.models import TimeStampedModel
from inventory.models import Product
from organization.models import Department, Manager


class Requisition(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pendente'
        APPROVED = 'approved', 'Aprovada'
        REJECTED = 'rejected', 'Recusada'

    manager = models.ForeignKey(
        Manager,
        on_delete=models.PROTECT,
        related_name='requisitions',
        verbose_name='gestor',
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name='requisitions',
        verbose_name='setor',
    )
    employee_name = models.CharField('colaborador', max_length=120)
    status = models.CharField(
        'status',
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_requisitions',
        verbose_name='registrada por',
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_requisitions',
        verbose_name='analisada por',
    )
    reviewed_at = models.DateTimeField('analisada em', null=True, blank=True)
    rejection_reason = models.TextField('motivo da recusa', blank=True)

    class Meta:
        verbose_name = 'requisição'
        verbose_name_plural = 'requisições'
        ordering = ['-created_at', '-pk']
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f'Requisição #{self.pk} — {self.employee_name}'

    def get_absolute_url(self):
        return reverse('requisitions:detail', args=[self.pk])

    @property
    def is_pending(self):
        return self.status == self.Status.PENDING

    def clean(self):
        super().clean()
        if self.manager_id and self.department_id:
            if self.manager.department_id != self.department_id:
                raise ValidationError({
                    'department': 'O setor deve ser o setor do gestor '
                                  'selecionado.',
                })


class RequisitionItem(TimeStampedModel):
    requisition = models.ForeignKey(
        Requisition,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='requisição',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='requisition_items',
        verbose_name='produto',
    )
    quantity = models.PositiveIntegerField(
        'quantidade',
        validators=[MinValueValidator(1)],
    )

    class Meta:
        verbose_name = 'item da requisição'
        verbose_name_plural = 'itens da requisição'
        ordering = ['pk']
        constraints = [
            models.UniqueConstraint(
                fields=['requisition', 'product'],
                name='unique_product_per_requisition',
                violation_error_message='Este produto já está na requisição.',
            ),
        ]

    def __str__(self):
        return f'{self.product.name} × {self.quantity}'
