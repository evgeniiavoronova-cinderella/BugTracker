from models import db, Notification, User


def get_notifications(search='', status=''):
    """Возвращает запрос уведомлений вместе с именем и email получателя."""
    query = db.session.query(Notification, User.full_name, User.email).join(
        User, Notification.user_id == User.id
    )

    if search:
        pattern = f'%{search}%'
        query = query.filter(
            db.or_(
                Notification.message.ilike(pattern),
                User.full_name.ilike(pattern),
                User.email.ilike(pattern),
            )
        )

    if status == 'read':
        query = query.filter(Notification.is_read.is_(True))
    elif status == 'unread':
        query = query.filter(Notification.is_read.is_(False))

    return query.order_by(Notification.created_at.desc(), Notification.id.desc())


def count_unread_notifications():
    """Считает непрочитанные записи именно в таблице notifications."""
    return Notification.query.filter(Notification.is_read.is_(False)).count()


def get_notification(notification_id):
    return db.session.get(Notification, notification_id)


def get_users():
    return User.query.order_by(User.full_name).all()


def create_notification(user_id, message):
    item = Notification(user_id=user_id, message=message, is_read=False)
    db.session.add(item)
    db.session.commit()
    return item


def set_read(item, is_read):
    item.is_read = bool(is_read)
    db.session.commit()
    return item


def delete_notification(item):
    db.session.delete(item)
    db.session.commit()
