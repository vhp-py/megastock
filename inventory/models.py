from django.db import models
from django.db.models import F
from django.urls import reverse

from core.models import TimeStampedModel


class Unit(models.TextChoices):
    UNIT = 'un', 'Unidade (un)'
    BOX = 'cx', 'Caixa (cx)'
    PACK = 'pct', 'Pacote (pct)'
    PAIR = 'par', 'Par (par)'
    ROLL = 'rl', 'Rolo (rl)'
    BUNDLE = 'fd', 'Fardo (fd)'
    KILOGRAM = 'kg', 'Quilograma (kg)'
    GRAM = 'g', 'Grama (g)'
    METER = 'm', 'Metro (m)'
    LITER = 'l', 'Litro (l)'
    GALLON = 'gl', 'Galão (gl)'


class ProductQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def low_stock(self):
        return self.filter(quantity__lte=F('min_quantity'))


class Product(TimeStampedModel):
    code = models.CharField(
        'código',
        max_length=30,
        unique=True,
        null=True,
        blank=True,
    )
    name = models.CharField('nome', max_length=150)
    unit = models.CharField(
        'unidade de medida',
        max_length=10,
        choices=Unit.choices,
        default=Unit.UNIT,
    )
    quantity = models.PositiveIntegerField('quantidade em estoque', default=0)
    min_quantity = models.PositiveIntegerField('estoque mínimo', default=0)
    is_active = models.BooleanField('ativo', default=True)

    objects = ProductQuerySet.as_manager()

    class Meta:
        verbose_name = 'produto'
        verbose_name_plural = 'produtos'
        ordering = ['name']
        indexes = [models.Index(fields=['name'])]

    def __str__(self):
        if self.code:
            return f'{self.name} ({self.code})'
        return self.name

    def get_absolute_url(self):
        return reverse('inventory:update', args=[self.pk])

    @property
    def is_low_stock(self):
        return self.quantity <= self.min_quantity

    def save(self, *args, **kwargs):
        # Empty codes are stored as NULL so the unique constraint allows
        # many products without a code.
        self.code = (self.code or '').strip() or None
        super().save(*args, **kwargs)
