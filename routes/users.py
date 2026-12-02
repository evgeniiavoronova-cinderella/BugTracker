
from flask import Blueprint, render_template, request, redirect, url_for

from services import users_service
from services.audit_logger import log_admin_action


users_bp = Blueprint('users', __name__, url_prefix='/users')


@users_bp.route('/')
def users_list():
    search = request.args.get('q', '').strip()
    status = request.args.get('status', '')

    if status not in ('active', 'inactive'):
        status = ''

    try:
        page = max(1, int(request.args.get('page', 1)))
    except (TypeError, ValueError):
        page = 1

    pagination = users_service.get_users_page(
        search=search,
        status=status,
        page=page,
        per_page=10
    )

    return render_template(
        'users.html',
        users=pagination.items,
        pagination=pagination,
        search=search,
        status=status
    )


@users_bp.route('/new', methods=['GET', 'POST'])
def create_user():
    roles = users_service.get_roles()
    error = None

    if request.method == 'POST':
        try:
            full_name = request.form.get('full_name', '')
            email = request.form.get('email', '')
            password = request.form.get('password', '')
            role_id = request.form.get('role_id', '')

            if not role_id:
                raise ValueError('Выберите уровень доступа.')

            user = users_service.create_user(
                full_name,
                email,
                password,
                role_id
            )
            log_admin_action('CREATE', 'Пользователь', getattr(user, 'id', None), email)

            return redirect(url_for('users.users_list'))

        except ValueError as exception:
            error = str(exception)

    return render_template(
        'add_user.html',
        roles=roles,
        error=error
    )


@users_bp.route('/edit/<int:user_id>', methods=['GET', 'POST'])
def edit_user(user_id):
    user = users_service.get_user(user_id)

    if user is None:
        return 'Пользователь не найден', 404

    roles = users_service.get_roles()
    error = None

    if request.method == 'POST':
        try:
            full_name = request.form.get('full_name', '')
            email = request.form.get('email', '')
            role_id = request.form.get('role_id', '')
            is_active = request.form.get('is_active') == '1'

            if not role_id:
                raise ValueError('Выберите уровень доступа.')

            users_service.update_user(
                user_id,
                full_name,
                email,
                role_id,
                is_active
            )
            log_admin_action('UPDATE', 'Пользователь', user_id, email)

            return redirect(url_for('users.users_list'))

        except ValueError as exception:
            error = str(exception)

    return render_template(
        'edit_user.html',
        user=user,
        roles=roles,
        error=error
    )


@users_bp.route('/delete/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    deleted = users_service.delete_user(user_id)

    if not deleted:
        return 'Пользователь не найден', 404

    log_admin_action('DELETE', 'Пользователь', user_id)
    return redirect(url_for('users.users_list'))
