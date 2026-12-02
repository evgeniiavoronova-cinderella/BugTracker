
from repositories import projects_repository


def get_projects_page(search='', page=1, per_page=10):
    return projects_repository.get_projects_page(
        search=search,
        page=page,
        per_page=per_page
    )


def get_project(project_id):
    return projects_repository.get_project_by_id(project_id)


def validate_project(name, description, repository_url):
    name = (name or '').strip()
    description = (description or '').strip()
    repository_url = (repository_url or '').strip()

    if not name:
        raise ValueError('Введите название проекта.')

    if len(name) > 150:
        raise ValueError('Название проекта не должно превышать 150 символов.')

    if len(repository_url) > 500:
        raise ValueError('Ссылка на репозиторий слишком длинная.')

    if repository_url and not (
        repository_url.startswith('http://')
        or repository_url.startswith('https://')
    ):
        raise ValueError('Ссылка на репозиторий должна начинаться с http:// или https://.')

    return name, description, repository_url


def create_project(name, description, repository_url):
    name, description, repository_url = validate_project(
        name,
        description,
        repository_url
    )

    return projects_repository.create_project(
        name,
        description,
        repository_url
    )


def update_project(project_id, name, description, repository_url):
    project = get_project(project_id)

    if project is None:
        return None

    name, description, repository_url = validate_project(
        name,
        description,
        repository_url
    )

    return projects_repository.update_project(
        project,
        name,
        description,
        repository_url
    )


def delete_project(project_id):
    project = get_project(project_id)

    if project is None:
        return False

    projects_repository.delete_project(project)

    return True
