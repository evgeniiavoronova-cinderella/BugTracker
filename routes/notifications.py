from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from services.notifications_service import (
    list_notifications, notification_form_data, add_notification,
    mark_notification, remove_notification, unread_notifications_count
)
from services.audit_logger import log_admin_action

notifications_bp = Blueprint('notifications', __name__, url_prefix='/notifications')


@notifications_bp.route('/')
def notifications_list():
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '')
    rows = list_notifications(search, status)
    page = request.args.get('page', 1, type=int)
    per_page = 10
    pagination = rows.paginate(page=page, per_page=per_page, error_out=False)
    # Считаем непрочитанные записи непосредственно в таблице notifications.
    unread_count = unread_notifications_count()
    return render_template(
        'notifications.html', notifications=pagination.items,
        pagination=pagination, search=search, status=status,
        unread_count=unread_count
    )


@notifications_bp.route('/add', methods=['GET', 'POST'])
def notification_add():
    users = notification_form_data()
    if request.method == 'POST':
        try:
            item = add_notification(request.form.get('user_id', type=int),
                                    request.form.get('message', ''))
            current_app.logger.info('Создано уведомление пользователю ID %s',
                                    request.form.get('user_id'))
            log_admin_action('CREATE', 'Уведомление', item.id, f"user_id={item.user_id}")
            flash('Уведомление успешно создано.', 'success')
            return redirect(url_for('notifications.notifications_list'))
        except ValueError as error:
            flash(str(error), 'error')
    return render_template('notification_form.html', users=users)


@notifications_bp.route('/<int:notification_id>/read', methods=['POST'])
def notification_read(notification_id):
    try:
        mark_notification(notification_id, True)
        log_admin_action('MARK_READ', 'Уведомление', notification_id)
        flash('Уведомление отмечено как прочитанное.', 'success')
    except LookupError as error:
        flash(str(error), 'error')
    return redirect(request.referrer or url_for('notifications.notifications_list'))


@notifications_bp.route('/<int:notification_id>/unread', methods=['POST'])
def notification_unread(notification_id):
    try:
        mark_notification(notification_id, False)
        log_admin_action('MARK_UNREAD', 'Уведомление', notification_id)
        flash('Уведомление отмечено как непрочитанное.', 'success')
    except LookupError as error:
        flash(str(error), 'error')
    return redirect(request.referrer or url_for('notifications.notifications_list'))


@notifications_bp.route('/<int:notification_id>/delete', methods=['POST'])
def notification_delete(notification_id):
    try:
        remove_notification(notification_id)
        current_app.logger.info('Удалено уведомление ID %s', notification_id)
        log_admin_action('DELETE', 'Уведомление', notification_id)
        flash('Уведомление удалено.', 'success')
    except LookupError as error:
        flash(str(error), 'error')
    return redirect(request.referrer or url_for('notifications.notifications_list'))
