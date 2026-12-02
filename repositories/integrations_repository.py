from models import db, Integration, Project


def get_integrations(search='', integration_type='', active=''):
    query = db.session.query(Integration, Project.name).join(
        Project, Integration.project_id == Project.id
    )

    if search:
        pattern = f'%{search}%'
        query = query.filter(
            db.or_(
                Integration.service_name.ilike(pattern),
                Integration.repository_url.ilike(pattern),
                Project.name.ilike(pattern),
            )
        )

    if integration_type in ('Git', 'CI/CD'):
        query = query.filter(Integration.integration_type == integration_type)
    if active == 'yes':
        query = query.filter(Integration.is_active.is_(True))
    elif active == 'no':
        query = query.filter(Integration.is_active.is_(False))

    return query.order_by(Integration.created_at.desc(), Integration.id.desc())


def get_integration(integration_id):
    return db.session.get(Integration, integration_id)


def get_projects():
    return Project.query.order_by(Project.name).all()


def save_integration(item, project_id, integration_type, service_name, repository_url, is_active):
    item.project_id = project_id
    item.integration_type = integration_type
    item.service_name = service_name
    item.repository_url = repository_url or None
    item.is_active = bool(is_active)
    db.session.add(item)
    db.session.commit()
    return item


def delete_integration(item):
    db.session.delete(item)
    db.session.commit()
