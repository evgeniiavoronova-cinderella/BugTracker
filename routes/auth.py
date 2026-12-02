from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_user, logout_user

from werkzeug.security import check_password_hash

from models import User


auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password_hash, password):

            if not user.is_active:
                flash(
                    'Учётная запись деактивирована. Обратитесь к администратору.',
                    'error'
                )

                return render_template('login.html')

            login_user(user)

            flash('Вы успешно вошли в систему.', 'success')

            return redirect(url_for('index'))

        flash('Неверный email или пароль.', 'error')

    return render_template('login.html')


@auth_bp.route('/logout', methods=['POST'])
def logout():

    logout_user()

    flash('Вы вышли из системы.', 'success')

    return redirect(url_for('auth.login'))