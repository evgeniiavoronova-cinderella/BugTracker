from urllib.parse import urlparse
from repositories.integrations_repository import (
    get_integrations, get_integration, get_projects,
    save_integration, delete_integration,
)


def list_integrations(search='', integration_type='', active=''):
    return get_integrations(search, integration_type, active)


def integration_form_data():
    return get_projects()


def save_integration_data(integration_id, form):
    project_id = form.get('project_id', type=int)
    integration_type = (form.get('integration_type') or '').strip()
    service_name = (form.get('service_name') or '').strip()
    repository_url = (form.get('repository_url') or '').strip()
    is_active = form.get('is_active') == 'on'

    if not project_id:
        raise ValueError('Выберите проект.')
    if integration_type not in ('Git', 'CI/CD'):
        raise ValueError('Выберите корректный тип интеграции.')
    if not service_name:
        raise ValueError('Укажите название сервиса.')
    if len(service_name) > 100:
        raise ValueError('Название сервиса не должно превышать 100 символов.')
    if len(repository_url) > 500:
        raise ValueError('Ссылка не должна превышать 500 символов.')

    if repository_url:
        parsed = urlparse(repository_url)
        if parsed.scheme not in ('http', 'https') or not parsed.netloc:
            raise ValueError('Введите корректную ссылку, начинающуюся с http:// или https://.')

    projects = {project.id for project in get_projects()}
    if project_id not in projects:
        raise ValueError('Выбранный проект не найден.')

    item = get_integration(integration_id) if integration_id else None
    if integration_id and item is None:
        raise LookupError('Интеграция не найдена.')
    if item is None:
        from models import Integration
        item = Integration()

    return save_integration(
        item, project_id, integration_type, service_name, repository_url, is_active
    )


def remove_integration(integration_id):
    item = get_integration(integration_id)
    if item is None:
        raise LookupError('Интеграция не найдена.')
    delete_integration(item)
