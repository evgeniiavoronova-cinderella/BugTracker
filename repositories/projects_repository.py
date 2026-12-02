
from models import db, Project


def get_projects_page(search='', page=1, per_page=10):
    query = Project.query

    if search:
        query = query.filter(
            db.or_(
                Project.name.ilike(f'%{search}%'),
                Project.description.ilike(f'%{search}%'),
                Project.repository_url.ilike(f'%{search}%')
            )
        )

    query = query.order_by(Project.id.desc())

    return query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )


def get_project_by_id(project_id):
    return db.session.get(Project, project_id)


def create_project(name, description, repository_url):
    project = Project(
        name=name,
        description=description,
        repository_url=repository_url or None
    )

    db.session.add(project)
    db.session.commit()

    return project


def update_project(project, name, description, repository_url):
    project.name = name
    project.description = description
    project.repository_url = repository_url or None

    db.session.commit()

    return project


def delete_project(project):
    db.session.delete(project)
    db.session.commit()
