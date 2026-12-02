from flask import Blueprint, render_template
from services.reports_service import build_report

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


@reports_bp.route('/')
def reports_dashboard():
    report = build_report()
    return render_template('reports.html', report=report)
