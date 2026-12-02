
from repositories import issues_repository


ISSUE_TYPES = {
    'Bug',
    'Task'
}

ISSUE_STATUSES = {
    'Open',
    'Pending',
    'Solved',
    'Closed',
    'On Hold'
}

ISSUE_PRIORITIES = {
    'Низкий',
    'Средний',
    'Высокий',
    'Критический'
}


def get_issues_page(**kwargs):
    return issues_repository.get_issues_page(**kwargs)


def get_issue(issue_id):
    return issues_repository.get_issue_by_id(issue_id)


def get_form_data():
    return {
        'projects': issues_repository.get_projects(),
        'categories': issues_repository.get_categories(),
        'users': issues_repository.get_users()
    }


def validate_issue(
    title,
    description,
    issue_type,
    status,
    priority,
    project_id,
    category_id,
    assigned_to
):
    title = (title or '').strip()
    description = (description or '').strip()

    if not title:
        raise ValueError('Введите название ошибки или задачи.')

    if len(title) > 200:
        raise ValueError('Название не должно превышать 200 символов.')

    if issue_type not in ISSUE_TYPES:
        raise ValueError('Выберите корректный тип записи.')

    if status not in ISSUE_STATUSES:
        raise ValueError('Выберите корректный статус.')

    if priority not in ISSUE_PRIORITIES:
        raise ValueError('Выберите корректный приоритет.')

    try:
        project_id = int(project_id)
    except (TypeError, ValueError):
        raise ValueError('Выберите проект.')

    project = issues_repository.get_projects()

    if not any(item.id == project_id for item in project):
        raise ValueError('Выбранный проект не найден.')

    if category_id:
        try:
            category_id = int(category_id)
        except (TypeError, ValueError):
            raise ValueError('Выберите корректную категорию.')

        if not any(
            item.id == category_id
            for item in issues_repository.get_categories()
        ):
            raise ValueError('Выбранная категория не найдена.')
    else:
        category_id = None

    if assigned_to:
        try:
            assigned_to = int(assigned_to)
        except (TypeError, ValueError):
            raise ValueError('Выберите корректного исполнителя.')

        if not any(
            item.id == assigned_to
            for item in issues_repository.get_users()
        ):
            raise ValueError('Выбранный исполнитель не найден.')
    else:
        assigned_to = None

    return (
        title,
        description,
        issue_type,
        status,
        priority,
        project_id,
        category_id,
        assigned_to
    )


def create_issue(
    title,
    description,
    issue_type,
    status,
    priority,
    project_id,
    category_id,
    assigned_to,
    created_by
):
    data = validate_issue(
        title,
        description,
        issue_type,
        status,
        priority,
        project_id,
        category_id,
        assigned_to
    )

    return issues_repository.create_issue(
        *data,
        created_by=created_by
    )


def update_issue(
    issue_id,
    title,
    description,
    issue_type,
    status,
    priority,
    project_id,
    category_id,
    assigned_to
):
    issue = issues_repository.get_issue_by_id(issue_id)

    if issue is None:
        return None

    data = validate_issue(
        title,
        description,
        issue_type,
        status,
        priority,
        project_id,
        category_id,
        assigned_to
    )

    return issues_repository.update_issue(
        issue,
        *data
    )


def delete_issue(issue_id):
    issue = issues_repository.get_issue_by_id(issue_id)

    if issue is None:
        return False

    issues_repository.delete_issue(issue)

    return True
