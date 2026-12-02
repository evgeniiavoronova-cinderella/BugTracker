from sqlalchemy import func
from models import db, Issue, Project, User


def report_summary():
    total = Issue.query.count()
    open_count = Issue.query.filter(Issue.status == 'Open').count()
    pending_count = Issue.query.filter(Issue.status == 'Pending').count()
    solved_count = Issue.query.filter(Issue.status == 'Solved').count()
    closed_count = Issue.query.filter(Issue.status == 'Closed').count()
    high_count = Issue.query.filter(Issue.priority.in_(['Высокий', 'Критический'])).count()
    return {
        'total': total, 'open': open_count, 'pending': pending_count,
        'solved': solved_count, 'closed': closed_count, 'high': high_count
    }


def issues_by_status():
    return db.session.query(Issue.status, func.count(Issue.id)).group_by(
        Issue.status
    ).order_by(Issue.status).all()


def issues_by_priority():
    return db.session.query(Issue.priority, func.count(Issue.id)).group_by(
        Issue.priority
    ).order_by(Issue.priority).all()


def issues_by_project():
    return db.session.query(Project.name, func.count(Issue.id)).outerjoin(
        Issue, Issue.project_id == Project.id
    ).group_by(Project.id, Project.name).order_by(func.count(Issue.id).desc()).all()


def issues_by_assignee():
    return db.session.query(
        User.full_name, func.count(Issue.id)
    ).outerjoin(Issue, Issue.assigned_to == User.id).group_by(
        User.id, User.full_name
    ).order_by(func.count(Issue.id).desc()).all()
