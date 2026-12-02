
from werkzeug.security import generate_password_hash

from repositories import users_repository


def get_users():
    return users_repository.get_all_users()


def get_users_page(search=None, status=None, page=1, per_page=10):
    return users_repository.get_users_page(
        search=search,
        status=status,
        page=page,
        per_page=per_page
    )


def get_user(user_id):
    return users_repository.get_user_by_id(user_id)


def get_roles():
    return users_repository.get_all_roles()


def create_user(full_name, email, password, role_id, is_active=True):
    full_name = full_name.strip()
    email = email.strip().lower()

    if not full_name:
        raise ValueError('Введите ФИО пользователя.')

    if not email:
        raise ValueError('Введите электронную почту.')

    if '@' not in email or '.' not in email.split('@')[-1]:
        raise ValueError('Введите корректный адрес электронной почты.')

    if not password or len(password) < 6:
        raise ValueError('Пароль должен содержать не менее 6 символов.')

    if users_repository.get_user_by_email(email):
        raise ValueError('Пользователь с таким email уже существует.')

    roles = users_repository.get_all_roles()

    try:
        role_id = int(role_id)
    except (TypeError, ValueError):
        raise ValueError('Выберите уровень доступа.')

    role = next((item for item in roles if item.id == role_id), None)

    if role is None:
        raise ValueError('Выбранная роль не существует.')

    password_hash = generate_password_hash(password)

    return users_repository.create_user(
        full_name,
        email,
        password_hash,
        role_id,
        is_active
    )


def update_user(user_id, full_name, email, role_id, is_active):
    user = users_repository.get_user_by_id(user_id)

    if user is None:
        return None

    full_name = full_name.strip()
    email = email.strip().lower()

    if not full_name:
        raise ValueError('Введите ФИО пользователя.')

    if not email:
        raise ValueError('Введите электронную почту.')

    if '@' not in email or '.' not in email.split('@')[-1]:
        raise ValueError('Введите корректный адрес электронной почты.')

    existing_user = users_repository.get_user_by_email(email)

    if existing_user and existing_user.id != user_id:
        raise ValueError('Пользователь с таким email уже существует.')

    roles = users_repository.get_all_roles()

    try:
        role_id = int(role_id)
    except (TypeError, ValueError):
        raise ValueError('Выберите уровень доступа.')

    role = next((item for item in roles if item.id == role_id), None)

    if role is None:
        raise ValueError('Выбранная роль не существует.')

    return users_repository.update_user(
        user_id,
        full_name,
        email,
        role_id,
        is_active
    )


def delete_user(user_id):
    user = users_repository.get_user_by_id(user_id)

    if user is None:
        return False

    return users_repository.delete_user(user_id)
