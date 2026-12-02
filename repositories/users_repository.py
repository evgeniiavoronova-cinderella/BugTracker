
from models import db, User, Role


def get_all_users():
    return User.query.order_by(User.id.desc()).all()


def get_users_page(search=None, status=None, page=1, per_page=10):
    query = User.query

    # Поиск по ФИО и электронной почте
    if search:
        search_text = f'%{search}%'

        query = query.filter(
            db.or_(
                User.full_name.ilike(search_text),
                User.email.ilike(search_text)
            )
        )

    # Фильтрация по статусу
    if status == 'active':
        query = query.filter(User.is_active.is_(True))

    elif status == 'inactive':
        query = query.filter(User.is_active.is_(False))

    # Пагинация
    pagination = query.order_by(
        User.id.desc()
    ).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    return pagination


def get_user_by_id(user_id):
    return db.session.get(User, user_id)


def get_user_by_email(email):
    return User.query.filter_by(email=email).first()


def get_all_roles():
    return Role.query.order_by(Role.id).all()


def create_user(full_name, email, password_hash, role_id, is_active=True):
    user = User(
        full_name=full_name,
        email=email,
        password_hash=password_hash,
        role_id=role_id,
        is_active=is_active
    )

    db.session.add(user)
    db.session.commit()

    return user


def update_user(user_id, full_name, email, role_id, is_active):
    user = get_user_by_id(user_id)

    if user is None:
        return None

    user.full_name = full_name
    user.email = email
    user.role_id = role_id
    user.is_active = is_active

    db.session.commit()

    return user


def delete_user(user_id):
    user = get_user_by_id(user_id)

    if user is None:
        return False

    db.session.delete(user)
    db.session.commit()

    return True
