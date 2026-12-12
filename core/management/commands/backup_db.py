"""Daily SQLite backup (PRD 13.3).

Usage:
    python manage.py backup_db
    python manage.py backup_db --dest "\\\\servidor\\backups\\megastock"

Uses SQLite's online backup API, which is safe while the system is in
use. Backups older than BACKUP_KEEP_DAYS (default 30) are removed.
"""
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection
from django.utils import timezone

PREFIX = 'megastock_'
SUFFIX = '.sqlite3'


class Command(BaseCommand):
    help = 'Cria uma cópia de segurança do banco SQLite.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dest',
            help='Pasta de destino (padrão: BACKUP_DIR das configurações).',
        )
        parser.add_argument(
            '--keep-days',
            type=int,
            default=settings.BACKUP_KEEP_DAYS,
            help='Quantos dias de backups manter (padrão: %(default)s).',
        )

    def handle(self, *args, **options):
        if connection.vendor != 'sqlite':
            raise CommandError('Este comando só funciona com SQLite.')

        source_path = Path(settings.DATABASES['default']['NAME'])
        if not source_path.exists():
            raise CommandError(f'Banco não encontrado: {source_path}')

        dest_dir = Path(options['dest'] or settings.BACKUP_DIR)
        dest_dir.mkdir(parents=True, exist_ok=True)

        stamp = timezone.localtime().strftime('%Y%m%d_%H%M')
        target = dest_dir / f'{PREFIX}{stamp}{SUFFIX}'

        source = sqlite3.connect(source_path)
        destination = sqlite3.connect(target)
        try:
            with destination:
                source.backup(destination)
        finally:
            destination.close()
            source.close()

        self._check(target)
        self.stdout.write(self.style.SUCCESS(f'Backup criado: {target}'))

        removed = self._cleanup(dest_dir, options['keep_days'])
        if removed:
            self.stdout.write(f'{removed} backup(s) antigo(s) removido(s).')

    def _check(self, target):
        check = sqlite3.connect(target)
        try:
            result = check.execute('PRAGMA integrity_check').fetchone()[0]
        finally:
            check.close()
        if result != 'ok':
            raise CommandError(f'Backup com problema de integridade: {result}')

    def _cleanup(self, dest_dir, keep_days):
        if keep_days <= 0:
            return 0
        limit = timezone.now() - timedelta(days=keep_days)
        removed = 0
        for path in dest_dir.glob(f'{PREFIX}*{SUFFIX}'):
            modified = datetime.fromtimestamp(
                path.stat().st_mtime,
                tz=timezone.get_current_timezone(),
            )
            if modified < limit:
                path.unlink()
                removed += 1
        return removed
