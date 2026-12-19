"""Initial load of products from an Excel sheet (PRD 14, Fase 6).

Usage:
    python manage.py import_products produtos.xlsx
    python manage.py import_products produtos.xlsx --update --dry-run

The first row must have headers. Recognised columns (case and accents
are ignored): codigo, nome, unidade, quantidade, estoque_minimo.
Only "nome" is required. With --update, products with the same code
(or the same name, when there is no code) are updated; missing columns
and empty cells keep the current value.
"""
import unicodedata

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from openpyxl import load_workbook

from inventory.models import Product, Unit

COLUMNS = {
    'codigo': 'code',
    'nome': 'name',
    'produto': 'name',
    'unidade': 'unit',
    'quantidade': 'quantity',
    'saldo': 'quantity',
    'estoque': 'quantity',
    'estoque_minimo': 'min_quantity',
    'minimo': 'min_quantity',
}
VALID_UNITS = {value for value, label in Unit.choices}


def normalize(text):
    text = unicodedata.normalize('NFKD', str(text or ''))
    text = ''.join(char for char in text if not unicodedata.combining(char))
    return text.strip().lower().replace(' ', '_')


def to_int(value, row_number, column):
    try:
        number = int(float(value))
    except (TypeError, ValueError):
        raise CommandError(
            f'Linha {row_number}: "{column}" não é um número ({value}).'
        )
    if number < 0:
        raise CommandError(f'Linha {row_number}: "{column}" negativo.')
    return number


class DryRunRollback(Exception):
    pass


class Command(BaseCommand):
    help = 'Importa produtos de uma planilha Excel (.xlsx).'

    def add_arguments(self, parser):
        parser.add_argument('path', help='Caminho do arquivo .xlsx')
        parser.add_argument(
            '--update',
            action='store_true',
            help='Atualiza produtos já existentes (mesmo código ou nome).',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Mostra o resultado sem gravar nada.',
        )

    def handle(self, *args, **options):
        try:
            workbook = load_workbook(options['path'], read_only=True)
        except FileNotFoundError:
            raise CommandError(f'Arquivo não encontrado: {options["path"]}')

        rows = workbook.active.iter_rows(values_only=True)
        header = next(rows, None)
        if not header:
            raise CommandError('A planilha está vazia.')
        mapping = self._map_header(header)

        counters = {'created': 0, 'updated': 0, 'skipped': 0}
        try:
            with transaction.atomic():
                for number, row in enumerate(rows, start=2):
                    data = self._read_row(row, mapping, number)
                    if data is None:
                        continue
                    result = self._save(data, options['update'])
                    counters[result] += 1
                if options['dry_run']:
                    raise DryRunRollback()
        except DryRunRollback:
            self.stdout.write(self.style.WARNING(
                'Simulação: nada foi gravado.'
            ))

        self.stdout.write(self.style.SUCCESS(
            f'Criados: {counters["created"]} · '
            f'Atualizados: {counters["updated"]} · '
            f'Ignorados (já existiam): {counters["skipped"]}'
        ))

    def _map_header(self, header):
        mapping = {}
        for index, title in enumerate(header):
            field = COLUMNS.get(normalize(title))
            if field and field not in mapping:
                mapping[field] = index
        if 'name' not in mapping:
            raise CommandError('Coluna obrigatória "nome" não encontrada.')
        return mapping

    def _read_row(self, row, mapping, number):
        def cell(field):
            index = mapping.get(field)
            if index is None or index >= len(row):
                return None
            return row[index]

        name = ' '.join(str(cell('name') or '').split())
        if not name:
            return None
        # Only filled cells go into data: new products get the model
        # defaults and updated ones keep the current value.
        data = {'name': name[:150]}
        code = str(cell('code') or '').strip()
        if code:
            data['code'] = code
        unit = normalize(cell('unit'))
        if unit:
            if unit not in VALID_UNITS:
                raise CommandError(
                    f'Linha {number}: unidade "{unit}" inválida. '
                    f'Use: {", ".join(sorted(VALID_UNITS))}.'
                )
            data['unit'] = unit
        for field, column in (
            ('quantity', 'quantidade'),
            ('min_quantity', 'estoque_minimo'),
        ):
            value = cell(field)
            if value is not None and str(value).strip():
                data[field] = to_int(value, number, column)
        return data

    def _save(self, data, update):
        if data.get('code'):
            product = Product.objects.filter(code=data['code']).first()
        else:
            product = Product.objects.filter(
                name__iexact=data['name'],
            ).first()

        if product is None:
            Product.objects.create(**data)
            return 'created'
        if not update:
            return 'skipped'
        for field, value in data.items():
            setattr(product, field, value)
        product.save()
        return 'updated'
