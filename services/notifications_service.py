from repositories.notifications_repository import (
    get_notifications, count_unread_notifications, get_notification,
    get_users, create_notification, set_read, delete_notification,
)


def list_notifications(search='', status=''):
    return get_notifications(search, status)


def unread_notifications_count():
    return count_unread_notifications()


def notification_form_data():
    return get_users()


def add_notification(user_id, message):
    message = (message or '').strip()
    if not user_id:
        raise ValueError('Выберите пользователя.')
    if not message:
        raise ValueError('Введите текст уведомления.')
    if len(message) > 2000:
        raise ValueError('Текст уведомления не должен превышать 2000 символов.')

    users = {user.id for user in get_users()}
    if user_id not in users:
        raise ValueError('Выбранный пользователь не найден.')

    return create_notification(user_id, message)


def mark_notification(notification_id, is_read):
    item = get_notification(notification_id)
    if item is None:
        raise LookupError('Уведомление не найдено.')
    return set_read(item, is_read)


def remove_notification(notification_id):
    item = get_notification(notification_id)
    if item is None:
        raise LookupError('Уведомление не найдено.')
    delete_notification(item)
