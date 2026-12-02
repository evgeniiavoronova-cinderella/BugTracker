from repositories import categories_repository


def get_categories_page(search='', page=1, per_page=10):
    return categories_repository.get_categories_page(search=search, page=page, per_page=per_page)


def get_category(category_id):
    return categories_repository.get_category_by_id(category_id)


def validate_category(name, description, current_category_id=None):
    name = (name or '').strip()
    description = (description or '').strip()
    if not name:
        raise ValueError('Введите название категории.')
    if len(name) > 100:
        raise ValueError('Название категории не должно превышать 100 символов.')
    if len(description) > 255:
        raise ValueError('Описание не должно превышать 255 символов.')
    existing = categories_repository.get_category_by_name(name)
    if existing is not None and existing.id != current_category_id:
        raise ValueError('Категория с таким названием уже существует.')
    return name, description


def create_category(name, description):
    name, description = validate_category(name, description)
    return categories_repository.create_category(name=name, description=description)


def update_category(category_id, name, description):
    category = categories_repository.get_category_by_id(category_id)
    if category is None:
        raise ValueError('Категория не найдена.')
    name, description = validate_category(name, description, current_category_id=category_id)
    return categories_repository.update_category(category, name=name, description=description)


def delete_category(category_id):
    category = categories_repository.get_category_by_id(category_id)
    if category is None:
        raise ValueError('Категория не найдена.')
    linked_count = categories_repository.count_issues_for_category(category_id)
    if linked_count:
        raise ValueError(
            f'Нельзя удалить категорию: она назначена для {linked_count} ошибок или задач. '
            'Сначала измените категорию в этих записях.'
        )
    categories_repository.delete_category(category)
    return True
