"""Demo data for local development (only runs with DEBUG=True).

Creates departments, managers, products and three users:
    almox / gestor1 / gestor2  (password given by --password)
"""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.roles import MANAGER_GROUP, WAREHOUSE_GROUP
from inventory.models import Product
from organization.models import Department, Manager

DEPARTMENTS = ['Produção', 'Manutenção', 'Expedição', 'Administrativo']

MANAGERS = [
    ('Carlos Souza', 'Produção', 'gestor1'),
    ('Fernanda Lima', 'Manutenção', 'gestor2'),
    ('Roberto Alves', 'Expedição', None),
    ('Juliana Costa', 'Administrativo', None),
]

PRODUCTS = [
    ('EPI-001', 'Luva de vaqueta', 'par', 120, 30),
    ('EPI-002', 'Óculos de proteção incolor', 'un', 45, 20),
    ('EPI-003', 'Protetor auricular plug', 'par', 300, 100),
    ('EPI-004', 'Máscara PFF2', 'un', 18, 50),
    ('EPI-005', 'Bota de segurança nº 42', 'par', 6, 5),
    ('ESC-001', 'Caneta esferográfica azul', 'cx', 25, 5),
    ('ESC-002', 'Papel A4 75 g', 'pct', 40, 10),
    ('LIM-001', 'Pano multiuso', 'rl', 12, 4),
    ('LIM-002', 'Detergente neutro 5 L', 'gl', 3, 4),
    ('MAN-001', 'Fita isolante 19 mm', 'rl', 60, 15),
    ('MAN-002', 'Abraçadeira de nylon 200 mm', 'pct', 22, 10),
    ('EXP-001', 'Fita adesiva transparente 45 mm', 'rl', 200, 50),
    ('EXP-002', 'Filme stretch 500 mm', 'rl', 15, 8),
    ('EXP-003', 'Etiqueta térmica 100x150', 'rl', 9, 10),
]


class Command(BaseCommand):
    help = 'Cria dados de demonstração (somente com DEBUG=True).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--password',
            default='megastock123',
            help='Senha dos usuários de demonstração.',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError('Use apenas em desenvolvimento (DEBUG=True).')

        user_model = get_user_model()
        warehouse_group = Group.objects.get(name=WAREHOUSE_GROUP)
        manager_group = Group.objects.get(name=MANAGER_GROUP)

        departments = {
            name: Department.objects.get_or_create(name=name)[0]
            for name in DEPARTMENTS
        }

        almox, created = user_model.objects.get_or_create(
            username='almox',
            defaults={'first_name': 'Equipe', 'last_name': 'Almoxarifado'},
        )
        if created:
            almox.set_password(options['password'])
            almox.save()
        almox.groups.add(warehouse_group)

        for name, department, username in MANAGERS:
            user = None
            if username:
                first, last = name.split(' ', 1)
                user, created = user_model.objects.get_or_create(
                    username=username,
                    defaults={'first_name': first, 'last_name': last},
                )
                if created:
                    user.set_password(options['password'])
                    user.save()
                user.groups.add(manager_group)
            Manager.objects.update_or_create(
                name=name,
                defaults={
                    'department': departments[department],
                    'user': user,
                },
            )

        for code, name, unit, quantity, minimum in PRODUCTS:
            Product.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'unit': unit,
                    'quantity': quantity,
                    'min_quantity': minimum,
                },
            )

        self.stdout.write(self.style.SUCCESS(
            'Dados de demonstração prontos. Usuários: almox, gestor1, '
            f'gestor2 (senha: {options["password"]}).'
        ))
