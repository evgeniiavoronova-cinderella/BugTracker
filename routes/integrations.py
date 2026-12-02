from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from services.integrations_service import (
    list_integrations, integration_form_data,
    save_integration_data, remove_integration
)
from services.audit_logger import log_admin_action

integrations_bp = Blueprint('integrations', __name__, url_prefix='/integrations')


@integrations_bp.route('/')
def integrations_list():
    search = request.args.get('search', '').strip()
    integration_type = request.args.get('type', '')
    active = request.args.get('active', '')
    rows = list_integrations(search, integration_type, active)
    page = request.args.get('page', 1, type=int)
    pagination = rows.paginate(page=page, per_page=10, error_out=False)
    return render_template('integrations.html', integrations=pagination.items,
                           pagination=pagination, search=search,
                           integration_type=integration_type, active=active)


@integrations_bp.route('/add', methods=['GET', 'POST'])
def integration_add():
    projects = integration_form_data()
    if request.method == 'POST':
        try:
            item = save_integration_data(None, request.form)
            current_app.logger.info('Создана интеграция ID %s', item.id)
            log_admin_action('CREATE', 'Интеграция', item.id, item.service_name)
            flash('Интеграция успешно добавлена.', 'success')
            return redirect(url_for('integrations.integrations_list'))
        except ValueError as error:
            flash(str(error), 'error')
    return render_template('integration_form.html', projects=projects, integration=None)


@integrations_bp.route('/<int:integration_id>/edit', methods=['GET', 'POST'])
def integration_edit(integration_id):
    projects = integration_form_data()
    from repositories.integrations_repository import get_integration
    integration = get_integration(integration_id)
    if not integration:
        flash('Интеграция не найдена.', 'error')
        return redirect(url_for('integrations.integrations_list'))
    if request.method == 'POST':
        try:
            save_integration_data(integration_id, request.form)
            current_app.logger.info('Изменена интеграция ID %s', integration_id)
            log_admin_action('UPDATE', 'Интеграция', integration_id)
            flash('Изменения сохранены.', 'success')
            return redirect(url_for('integrations.integrations_list'))
        except ValueError as error:
            flash(str(error), 'error')
    return render_template('integration_form.html', projects=projects, integration=integration)


@integrations_bp.route('/<int:integration_id>/delete', methods=['POST'])
def integration_delete(integration_id):
    try:
        remove_integration(integration_id)
        current_app.logger.info('Удалена интеграция ID %s', integration_id)
        log_admin_action('DELETE', 'Интеграция', integration_id)
        flash('Интеграция удалена.', 'success')
    except LookupError as error:
        flash(str(error), 'error')
    return redirect(url_for('integrations.integrations_list'))
