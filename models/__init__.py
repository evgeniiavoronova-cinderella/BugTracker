
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


class Role(db.Model):
    __tablename__ = 'roles'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.String(255))

    users = db.relationship('User', back_populates='role')


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    role = db.relationship('Role', back_populates='users')


class Project(db.Model):
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    repository_url = db.Column(db.String(500))
    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )


class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(255))


class Issue(db.Model):
    __tablename__ = 'issues'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)

    type = db.Column(
        db.Enum('Bug', 'Task', name='issue_type'),
        nullable=False
    )

    status = db.Column(
        db.Enum(
            'Open',
            'Pending',
            'Solved',
            'Closed',
            'On Hold',
            name='issue_status'
        ),
        default='Open'
    )

    priority = db.Column(
        db.Enum(
            'Низкий',
            'Средний',
            'Высокий',
            'Критический',
            name='issue_priority'
        ),
        default='Средний'
    )

    project_id = db.Column(
        db.Integer,
        db.ForeignKey('projects.id'),
        nullable=False
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey('categories.id')
    )

    assigned_to = db.Column(
        db.Integer,
        db.ForeignKey('users.id')
    )

    created_by = db.Column(
        db.Integer,
        db.ForeignKey('users.id'),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    project = db.relationship('Project')
    category = db.relationship('Category')

    assignee = db.relationship(
        'User',
        foreign_keys=[assigned_to]
    )

    creator = db.relationship(
        'User',
        foreign_keys=[created_by]
    )


class Notification(db.Model):
    __tablename__ = 'notifications'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id'),
        nullable=False
    )
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )


class Integration(db.Model):
    __tablename__ = 'integrations'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(
        db.Integer,
        db.ForeignKey('projects.id'),
        nullable=False
    )

    integration_type = db.Column(
        db.Enum('Git', 'CI/CD', name='integration_type'),
        nullable=False
    )

    service_name = db.Column(db.String(100), nullable=False)
    repository_url = db.Column(db.String(500))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )
