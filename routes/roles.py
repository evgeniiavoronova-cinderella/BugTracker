from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import current_user

from services import roles_service
from services.audit_logger import log_admin_action


roles_bp = Blueprint('roles', __name__, url_prefix='/roles')


@roles_bp.route('/')
def roles_list():
    search = request.args.get('q', '').strip()

    try:
        page = max(1, int(request.args.get('page', 1)))
    except (TypeError, ValueError):
        page = 1

    pagination = roles_service.get_roles_page(
        search=search,
        page=page,
        per_page=10
    )

    return render_template(
        'roles.html',
        roles=pagination.items,
        pagination=pagination,
        search=search
    )


@roles_bp.route('/new', methods=['GET', 'POST'])
def create_role():
    error = None

    if request.method == 'POST':
        try:
            role = roles_service.create_role(
                request.form.get('name', ''),
                request.form.get('description', '')
            )
            current_app.logger.info(
                'Администратор %s создал роль ID=%s: %s',
                current_user.id, role.id, role.name
            )
            log_admin_action('CREATE', 'Уровень доступа', role.id, role.name)
            flash('Уровень доступа успешно добавлен.', 'success')
            return redirect(url_for('roles.roles_list'))
        except ValueError as exception:
            error = str(exception)

    return render_template(
        'role_form.html',
        role=None,
        error=error,
        page_title='Добавление уровня доступа'
    )


@roles_bp.route('/edit/<int:role_id>', methods=['GET', 'POST'])
def edit_role(role_id):
    role = roles_service.get_role(role_id)
    if role is None:
        return 'Уровень доступа не найден.', 404

    error = None
    if request.method == 'POST':
        try:
            roles_service.update_role(
                role_id,
                request.form.get('name', ''),
                request.form.get('description', '')
            )
            current_app.logger.info(
                'Администратор %s изменил уровень доступа ID=%s',
                current_user.id, role_id
            )
            log_admin_action('UPDATE', 'Уровень доступа', role_id, request.form.get('name', ''))
            flash('Изменения успешно сохранены.', 'success')
            return redirect(url_for('roles.roles_list'))
        except ValueError as exception:
            error = str(exception)

    return render_template(
        'role_form.html',
        role=role,
        error=error,
        page_title='Редактирование уровня доступа'
    )


@roles_bp.route('/delete/<int:role_id>', methods=['POST'])
def delete_role(role_id):
    try:
        role_name = roles_service.delete_role(role_id)
        current_app.logger.info(
            'Администратор %s удалил уровень доступа ID=%s: %s',
            current_user.id, role_id, role_name
        )
        log_admin_action('DELETE', 'Уровень доступа', role_id, role_name)
        flash('Уровень доступа удалён.', 'success')
    except ValueError as exception:
        flash(str(exception), 'error')

    return redirect(url_for('roles.roles_list'))
