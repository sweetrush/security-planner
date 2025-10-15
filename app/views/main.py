from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import Assessment, SecurityPlan, Report
from app import db

main = Blueprint('main', __name__)

@main.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return render_template('index.html')

@main.route('/dashboard')
@login_required
def dashboard():
    # Get recent activities
    recent_assessments = Assessment.query.filter_by(user_id=current_user.id)\
        .order_by(Assessment.assessment_date.desc()).limit(5).all()

    recent_plans = SecurityPlan.query.filter_by(user_id=current_user.id)\
        .order_by(SecurityPlan.created_at.desc()).limit(5).all()

    recent_reports = Report.query.filter_by(user_id=current_user.id)\
        .order_by(Report.generated_date.desc()).limit(5).all()

    # Get statistics
    assessment_count = Assessment.query.filter_by(user_id=current_user.id).count()
    plan_count = SecurityPlan.query.filter_by(user_id=current_user.id).count()
    report_count = Report.query.filter_by(user_id=current_user.id).count()

    # Get active/in-progress items
    active_assessments = Assessment.query.filter_by(
        user_id=current_user.id,
        status='in_progress'
    ).count()

    active_plans = SecurityPlan.query.filter_by(
        user_id=current_user.id,
        status='in_progress'
    ).count()

    return render_template('dashboard.html',
                         recent_assessments=recent_assessments,
                         recent_plans=recent_plans,
                         recent_reports=recent_reports,
                         assessment_count=assessment_count,
                         plan_count=plan_count,
                         report_count=report_count,
                         active_assessments=active_assessments,
                         active_plans=active_plans)

@main.route('/assessments')
@login_required
def assessments():
    page = request.args.get('page', 1, type=int)
    assessments = Assessment.query.filter_by(user_id=current_user.id)\
        .order_by(Assessment.assessment_date.desc())\
        .paginate(page=page, per_page=10, error_out=False)

    return render_template('assessments/list.html', assessments=assessments)

@main.route('/plans')
@login_required
def plans():
    page = request.args.get('page', 1, type=int)
    plans = SecurityPlan.query.filter_by(user_id=current_user.id)\
        .order_by(SecurityPlan.created_at.desc())\
        .paginate(page=page, per_page=10, error_out=False)

    return render_template('plans/list.html', plans=plans)

@main.route('/reports')
@login_required
def reports():
    page = request.args.get('page', 1, type=int)
    reports = Report.query.filter_by(user_id=current_user.id)\
        .order_by(Report.generated_date.desc())\
        .paginate(page=page, per_page=10, error_out=False)

    return render_template('reports/list.html', reports=reports)

@main.route('/about')
def about():
    return render_template('about.html')

@main.route('/help')
def help():
    return render_template('help.html')