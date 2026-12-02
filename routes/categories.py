from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import current_user
from services import categories_service
from services.audit_logger import log_admin_action

categories_bp = Blueprint('categories', __name__, url_prefix='/categories')


@categories_bp.route('/')
def categories_list():
    search = request.args.get('q', '').strip()
    try:
        page = max(1, int(request.args.get('page', 1)))
    except (TypeError, ValueError):
        page = 1
    pagination = categories_service.get_categories_page(search=search, page=page, per_page=10)
    return render_template('categories.html', categories=pagination.items,
                           pagination=pagination, search=search)


@categories_bp.route('/new', methods=['GET', 'POST'])
def create_category():
    error = None
    if request.method == 'POST':
        try:
            category = categories_service.create_category(
                request.form.get('name', ''), request.form.get('description', ''))
            current_app.logger.info('Администратор %s создал категорию ID=%s: %s',
                                    current_user.id, category.id, category.name)
            log_admin_action('CREATE', 'Категория', category.id, category.name)
            flash('Категория успешно добавлена.', 'success')
            return redirect(url_for('categories.categories_list'))
        except ValueError as exception:
            error = str(exception)
    return render_template('category_form.html', category=None, error=error,
                           page_title='Добавление категории')


@categories_bp.route('/edit/<int:category_id>', methods=['GET', 'POST'])
def edit_category(category_id):
    category = categories_service.get_category(category_id)
    if category is None:
        return 'Категория не найдена.', 404
    error = None
    if request.method == 'POST':
        try:
            categories_service.update_category(category_id,
                request.form.get('name', ''), request.form.get('description', ''))
            current_app.logger.info('Администратор %s изменил категорию ID=%s',
                                    current_user.id, category_id)
            log_admin_action('UPDATE', 'Категория', category_id, request.form.get('name', ''))
            flash('Изменения успешно сохранены.', 'success')
            return redirect(url_for('categories.categories_list'))
        except ValueError as exception:
            error = str(exception)
    return render_template('category_form.html', category=category, error=error,
                           page_title='Редактирование категории')


@categories_bp.route('/delete/<int:category_id>', methods=['POST'])
def delete_category(category_id):
    category = categories_service.get_category(category_id)
    if category is None:
        return 'Категория не найдена.', 404
    category_name = category.name
    try:
        categories_service.delete_category(category_id)
    except ValueError as exception:
        flash(str(exception), 'error')
        return redirect(url_for('categories.categories_list'))
    current_app.logger.info('Администратор %s удалил категорию ID=%s: %s',
                            current_user.id, category_id, category_name)
    log_admin_action('DELETE', 'Категория', category_id, category_name)
    flash('Категория успешно удалена.', 'success')
    return redirect(url_for('categories.categories_list'))
