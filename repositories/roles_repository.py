from models import db, Role, User


def get_roles_page(search='', page=1, per_page=10):
    query = Role.query

    if search:
        pattern = f'%{search}%'
        query = query.filter(
            db.or_(
                Role.name.ilike(pattern),
                Role.description.ilike(pattern)
            )
        )

    return query.order_by(Role.id.asc()).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )


def get_role_by_id(role_id):
    return db.session.get(Role, role_id)


def get_role_by_name(name):
    return Role.query.filter(
        db.func.lower(Role.name) == name.lower()
    ).first()


def count_users_for_role(role_id):
    return User.query.filter_by(role_id=role_id).count()


def create_role(name, description):
    role = Role(name=name, description=description or None)
    db.session.add(role)
    db.session.commit()
    return role


def update_role(role, name, description):
    role.name = name
    role.description = description or None
    db.session.commit()
    return role


def delete_role(role):
    db.session.delete(role)
    db.session.commit()
