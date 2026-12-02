
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from services import projects_service
from services.audit_logger import log_admin_action


projects_bp = Blueprint(
    'projects',
    __name__,
    url_prefix='/projects'
)


@projects_bp.route('/')
def projects_list():
    search = request.args.get('q', '').strip()

    try:
        page = max(1, int(request.args.get('page', 1)))
    except (TypeError, ValueError):
        page = 1

    pagination = projects_service.get_projects_page(
        search=search,
        page=page,
        per_page=10
    )

    return render_template(
        'projects.html',
        projects=pagination.items,
        pagination=pagination,
        search=search
    )


@projects_bp.route('/new', methods=['GET', 'POST'])
def create_project():
    error = None

    if request.method == 'POST':
        try:
            project = projects_service.create_project(
                request.form.get('name', ''),
                request.form.get('description', ''),
                request.form.get('repository_url', '')
            )

            log_admin_action('CREATE', 'Проект', project.id, project.name)
            flash('Проект успешно добавлен.', 'success')

            return redirect(url_for('projects.projects_list'))

        except ValueError as exception:
            error = str(exception)

    return render_template(
        'project_form.html',
        project=None,
        error=error,
        page_title='Добавление проекта'
    )


@projects_bp.route('/edit/<int:project_id>', methods=['GET', 'POST'])
def edit_project(project_id):
    project = projects_service.get_project(project_id)

    if project is None:
        return 'Проект не найден.', 404

    error = None

    if request.method == 'POST':
        try:
            projects_service.update_project(
                project_id,
                request.form.get('name', ''),
                request.form.get('description', ''),
                request.form.get('repository_url', '')
            )

            log_admin_action('UPDATE', 'Проект', project_id, request.form.get('name', ''))
            flash('Изменения проекта сохранены.', 'success')

            return redirect(url_for('projects.projects_list'))

        except ValueError as exception:
            error = str(exception)

    return render_template(
        'project_form.html',
        project=project,
        error=error,
        page_title='Редактирование проекта'
    )


@projects_bp.route('/delete/<int:project_id>', methods=['POST'])
def delete_project(project_id):
    deleted = projects_service.delete_project(project_id)

    if not deleted:
        return 'Проект не найден.', 404

    log_admin_action('DELETE', 'Проект', project_id)
    flash('Проект удалён.', 'success')

    return redirect(url_for('projects.projects_list'))
