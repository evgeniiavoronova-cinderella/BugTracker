from repositories.reports_repository import (
    report_summary, issues_by_status, issues_by_priority,
    issues_by_project, issues_by_assignee
)


def build_report():
    return {
        'summary': report_summary(),
        'by_status': issues_by_status(),
        'by_priority': issues_by_priority(),
        'by_project': issues_by_project(),
        'by_assignee': issues_by_assignee()
    }
