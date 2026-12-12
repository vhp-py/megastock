"""Helpers that answer "what can this user do?" based on native groups."""

WAREHOUSE_GROUP = 'Warehouse'
MANAGER_GROUP = 'Manager'


def _group_names(user):
    if not hasattr(user, '_megastock_groups'):
        user._megastock_groups = set(
            user.groups.values_list('name', flat=True)
        )
    return user._megastock_groups


def is_warehouse(user):
    if not user.is_authenticated:
        return False
    return user.is_superuser or WAREHOUSE_GROUP in _group_names(user)


def is_manager(user):
    if not user.is_authenticated:
        return False
    return MANAGER_GROUP in _group_names(user)


def can_create_requisition(user):
    return is_warehouse(user) or is_manager(user)


def role_label(user):
    if user.is_superuser:
        return 'Administrador'
    if WAREHOUSE_GROUP in _group_names(user):
        return 'Almoxarifado'
    if MANAGER_GROUP in _group_names(user):
        return 'Gestor'
    return 'Usuário'
