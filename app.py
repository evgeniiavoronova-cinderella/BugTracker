import os
from logging.handlers import RotatingFileHandler
from flask import Flask, render_template, redirect, url_for, abort, request
from flask_wtf.csrf import CSRFProtect
from flask_login import LoginManager, current_user
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from config import Config
from models import db, Role, User, Project, Category, Issue, Notification, Integration
from routes.users import users_bp
from routes.auth import auth_bp
from routes.projects import projects_bp
from routes.issues import issues_bp
from routes.categories import categories_bp
from routes.roles import roles_bp
from routes.notifications import notifications_bp
from routes.integrations import integrations_bp
from routes.reports import reports_bp

csrf = CSRFProtect()
login_manager = LoginManager()


def create_app():
    base_dir = os.path.abspath(os.path.dirname(__file__))
    app = Flask(
        __name__,
        template_folder=os.path.join(base_dir, 'templates'),
        static_folder=os.path.join(base_dir, 'static')
    )
    app.config.from_object(Config)

    # Журнал действий администратора: logs/admin.log
    logs_dir = os.path.join(base_dir, 'logs')
    os.makedirs(logs_dir, exist_ok=True)
    log_path = os.path.join(logs_dir, 'admin.log')
    if not any(getattr(handler, '_bugtracker_audit_handler', False) for handler in app.logger.handlers):
        file_handler = RotatingFileHandler(
            log_path, maxBytes=1_000_000, backupCount=5, encoding='utf-8'
        )
        file_handler.set_name('bugtracker_audit_file')
        file_handler._bugtracker_audit_handler = True
        file_handler.setLevel('INFO')
        file_handler.setFormatter(__import__('logging').Formatter(
            '%(asctime)s | %(levelname)s | %(message)s', datefmt='%Y-%m-%d %H:%M:%S'
        ))
        app.logger.addHandler(file_handler)
        app.logger.setLevel('INFO')
    db.init_app(app)
    csrf.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Для доступа необходимо войти в систему.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.session.get(User, int(user_id))
        except (ValueError, TypeError):
            return None

    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(issues_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(roles_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(integrations_bp)
    app.register_blueprint(reports_bp)

    @app.before_request
    def check_access():
        allowed_endpoints = {'static', 'auth.login', 'auth.logout'}
        if request.endpoint in allowed_endpoints:
            return None
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login'))
        if not current_user.role or current_user.role.name != 'Администратор':
            abort(403)
        return None

    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/test-db')
    def test_db():
        try:
            db.session.execute(text('SELECT 1'))
            return 'Подключение к базе данных bugtracker_db успешно!'
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception('Не удалось проверить подключение к базе данных')
            return render_template('errors/500.html'), 500

    @app.errorhandler(403)
    def forbidden(error):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(SQLAlchemyError)
    def database_error(error):
        db.session.rollback()
        app.logger.exception('Ошибка взаимодействия с базой данных')
        return render_template('errors/500.html'), 500

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        app.logger.exception('Внутренняя ошибка сервера')
        return render_template('errors/500.html'), 500

    return app


app = create_app()

if __name__ == '__main__':
    app.run(debug=False)
