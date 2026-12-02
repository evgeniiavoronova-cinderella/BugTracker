
from models import db, Issue, Project, Category, User


def get_issues_page(
    search='',
    project_id='',
    issue_type='',
    status='',
    priority='',
    page=1,
    per_page=10
):
    query = Issue.query.join(Project)

    if search:
        query = query.filter(
            db.or_(
                Issue.title.ilike(f'%{search}%'),
                Issue.description.ilike(f'%{search}%'),
                Project.name.ilike(f'%{search}%')
            )
        )

    if project_id:
        query = query.filter(Issue.project_id == int(project_id))

    if issue_type:
        query = query.filter(Issue.type == issue_type)

    if status:
        query = query.filter(Issue.status == status)

    if priority:
        query = query.filter(Issue.priority == priority)

    query = query.order_by(Issue.id.desc())

    return query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )


def get_issue_by_id(issue_id):
    return db.session.get(Issue, issue_id)


def get_projects():
    return Project.query.order_by(Project.name.asc()).all()


def get_categories():
    return Category.query.order_by(Category.name.asc()).all()


def get_users():
    return User.query.filter_by(
        is_active=True
    ).order_by(User.full_name.asc()).all()


def create_issue(
    title,
    description,
    issue_type,
    status,
    priority,
    project_id,
    category_id,
    assigned_to,
    created_by
):
    issue = Issue(
        title=title,
        description=description or None,
        type=issue_type,
        status=status,
        priority=priority,
        project_id=project_id,
        category_id=category_id,
        assigned_to=assigned_to,
        created_by=created_by
    )

    db.session.add(issue)
    db.session.commit()

    return issue


def update_issue(
    issue,
    title,
    description,
    issue_type,
    status,
    priority,
    project_id,
    category_id,
    assigned_to
):
    issue.title = title
    issue.description = description or None
    issue.type = issue_type
    issue.status = status
    issue.priority = priority
    issue.project_id = project_id
    issue.category_id = category_id
    issue.assigned_to = assigned_to

    db.session.commit()

    return issue


def delete_issue(issue):
    db.session.delete(issue)
    db.session.commit()
