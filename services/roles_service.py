from repositories import roles_repository


def get_roles_page(search='', page=1, per_page=10):
    return roles_repository.get_roles_page(search, page, per_page)


def get_role(role_id):
    return roles_repository.get_role_by_id(role_id)


def _validate_role(name, description, current_role_id=None):
    name = (name or '').strip()
    description = (description or '').strip()

    if not name:
        raise ValueError('Введите название уровня доступа.')
    if len(name) > 50:
        raise ValueError('Название не должно превышать 50 символов.')
    if len(description) > 255:
        raise ValueError('Описание не должно превышать 255 символов.')

    existing = roles_repository.get_role_by_name(name)
    if existing is not None and existing.id != current_role_id:
        raise ValueError('Уровень доступа с таким названием уже существует.')

    return name, description


def create_role(name, description):
    name, description = _validate_role(name, description)
    return roles_repository.create_role(name, description)


def update_role(role_id, name, description):
    role = roles_repository.get_role_by_id(role_id)
    if role is None:
        raise ValueError('Уровень доступа не найден.')

    name, description = _validate_role(name, description, role_id)

    if role.name == 'Администратор' and name != 'Администратор':
        raise ValueError('Нельзя переименовать роль «Администратор»: она используется для проверки доступа к панели.')

    return roles_repository.update_role(role, name, description)


def delete_role(role_id):
    role = roles_repository.get_role_by_id(role_id)
    if role is None:
        raise ValueError('Уровень доступа не найден.')

    if role.name == 'Администратор':
        raise ValueError('Нельзя удалить роль «Администратор».')

    users_count = roles_repository.count_users_for_role(role_id)
    if users_count:
        raise ValueError(
            f'Нельзя удалить этот уровень доступа: он назначен пользователям ({users_count}). '
            'Сначала назначьте этим пользователям другую роль.'
        )

    role_name = role.name
    roles_repository.delete_role(role)
    return role_name
