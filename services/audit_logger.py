"""Единое журналирование действий администратора."""
from flask import current_app
from flask_login import current_user


def log_admin_action(action, entity, entity_id=None, details=None):
    """Записывает успешное действие администратора в лог приложения."""
    if current_user.is_authenticated:
        admin = getattr(current_user, 'full_name', None) or f"user_id={current_user.get_id()}"
    else:
        admin = 'неизвестный пользователь'

    current_app.logger.info(
        'AUDIT | admin=%s | action=%s | entity=%s | id=%s | details=%s',
        admin,
        action,
        entity,
        entity_id if entity_id is not None else '-',
        details or '-'
    )
