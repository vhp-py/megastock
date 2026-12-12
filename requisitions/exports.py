"""Excel export of the requisition history (RF06)."""
from io import BytesIO

from django.utils import timezone
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HEADERS = [
    ('ID', 8),
    ('Data', 12),
    ('Hora', 8),
    ('Gestor', 28),
    ('Setor', 22),
    ('Colaborador', 28),
    ('Produto', 36),
    ('Quantidade', 12),
    ('Status', 12),
]


def export_filename():
    now = timezone.localtime()
    return f'megastock_historico_{now:%Y%m%d_%H%M}.xlsx'


def build_workbook(requisitions, product=None):
    """Return the .xlsx bytes, one row per requisition item.

    When ``product`` is given (history filtered by product), only the
    lines of that product are exported, so quantities can be summed.
    """
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = 'Histórico'

    header_font = Font(bold=True, color='FFFFFF')
    header_fill = PatternFill('solid', fgColor='262626')
    for column, (title, width) in enumerate(HEADERS, start=1):
        cell = sheet.cell(row=1, column=column, value=title)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
        sheet.column_dimensions[get_column_letter(column)].width = width

    row = 2
    for requisition in requisitions:
        created = timezone.localtime(requisition.created_at)
        for item in requisition.items.all():
            if product is not None and item.product_id != product.pk:
                continue
            values = [
                requisition.pk,
                created.date(),
                created.time().replace(microsecond=0),
                requisition.manager.name,
                requisition.department.name,
                requisition.employee_name,
                item.product.name,
                item.quantity,
                requisition.get_status_display(),
            ]
            for column, value in enumerate(values, start=1):
                sheet.cell(row=row, column=column, value=value)
            sheet.cell(row=row, column=2).number_format = 'DD/MM/YYYY'
            sheet.cell(row=row, column=3).number_format = 'HH:MM'
            row += 1

    sheet.freeze_panes = 'A2'
    if row > 2:
        last_column = get_column_letter(len(HEADERS))
        sheet.auto_filter.ref = f'A1:{last_column}{row - 1}'

    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()
