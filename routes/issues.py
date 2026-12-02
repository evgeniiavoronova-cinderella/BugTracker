
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app
)

from flask_login import current_user

from services import issues_service
from services.audit_logger import log_admin_action


issues_bp = Blueprint(
    'issues',
    __name__,
    url_prefix='/issues'
)


@issues_bp.route('/')
def issues_list():
    search = request.args.get('q', '').strip()

    project_id = request.args.get('project_id', '')
    issue_type = request.args.get('type', '')
    status = request.args.get('status', '')
    priority = request.args.get('priority', '')

    try:
        page = max(1, int(request.args.get('page', 1)))
    except (TypeError, ValueError):
        page = 1

    if not project_id.isdigit():
        project_id = ''

    if issue_type not in ('Bug', 'Task'):
        issue_type = ''

    if status not in (
        'Open', 'Pending', 'Solved', 'Closed', 'On Hold'
    ):
        status = ''

    if priority not in (
        'Низкий', 'Средний', 'Высокий', 'Критический'
    ):
        priority = ''

    pagination = issues_service.get_issues_page(
        search=search,
        project_id=project_id,
        issue_type=issue_type,
        status=status,
        priority=priority,
        page=page,
        per_page=10
    )

    form_data = issues_service.get_form_data()

    return render_template(
        'issues.html',
        issues=pagination.items,
        pagination=pagination,
        search=search,
        project_id=project_id,
        issue_type=issue_type,
        status=status,
        priority=priority,
        projects=form_data['projects']
    )


@issues_bp.route('/new', methods=['GET', 'POST'])
def create_issue():
    form_data = issues_service.get_form_data()
    error = None

    if request.method == 'POST':
        try:
            issue = issues_service.create_issue(
                request.form.get('title', ''),
                request.form.get('description', ''),
                request.form.get('type', ''),
                request.form.get('status', ''),
                request.form.get('priority', ''),
                request.form.get('project_id', ''),
                request.form.get('category_id', ''),
                request.form.get('assigned_to', ''),
                current_user.id
            )

            current_app.logger.info(
                'Администратор %s создал запись ID=%s: %s',
                current_user.id,
                issue.id,
                issue.title
            )

            log_admin_action('CREATE', 'Ошибка/задача', issue.id, issue.title)
            flash('Ошибка или задача успешно добавлена.', 'success')

            return redirect(url_for('issues.issues_list'))

        except ValueError as exception:
            error = str(exception)

    return render_template(
        'issue_form.html',
        issue=None,
        error=error,
        page_title='Добавление ошибки или задачи',
        **form_data
    )


@issues_bp.route('/edit/<int:issue_id>', methods=['GET', 'POST'])
def edit_issue(issue_id):
    issue = issues_service.get_issue(issue_id)

    if issue is None:
        return 'Запись не найдена.', 404

    form_data = issues_service.get_form_data()
    error = None

    if request.method == 'POST':
        try:
            issues_service.update_issue(
                issue_id,
                request.form.get('title', ''),
                request.form.get('description', ''),
                request.form.get('type', ''),
                request.form.get('status', ''),
                request.form.get('priority', ''),
                request.form.get('project_id', ''),
                request.form.get('category_id', ''),
                request.form.get('assigned_to', '')
            )

            current_app.logger.info(
                'Администратор %s изменил запись ID=%s',
                current_user.id,
                issue_id
            )

            log_admin_action('UPDATE', 'Ошибка/задача', issue_id, request.form.get('title', ''))
            flash('Изменения успешно сохранены.', 'success')

            return redirect(url_for('issues.issues_list'))

        except ValueError as exception:
            error = str(exception)

    return render_template(
        'issue_form.html',
        issue=issue,
        error=error,
        page_title='Редактирование ошибки или задачи',
        **form_data
    )


@issues_bp.route('/delete/<int:issue_id>', methods=['POST'])
def delete_issue(issue_id):
    issue = issues_service.get_issue(issue_id)

    if issue is None:
        return 'Запись не найдена.', 404

    issue_title = issue.title

    deleted = issues_service.delete_issue(issue_id)

    if not deleted:
        return 'Запись не найдена.', 404

    current_app.logger.info(
        'Администратор %s удалил запись ID=%s: %s',
        current_user.id,
        issue_id,
        issue_title
    )

    log_admin_action('DELETE', 'Ошибка/задача', issue_id, issue_title)
    flash('Запись успешно удалена.', 'success')

    return redirect(url_for('issues.issues_list'))
