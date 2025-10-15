from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_required, current_user
from app.models import Assessment, SecurityPlan, PlanItem, ImplementationStep, SecurityControl, RiskAssessment
from app import db
from app.forms import AssessmentForm, SecurityPlanForm, PlanItemForm
import json
from datetime import datetime, timedelta

planner = Blueprint('planner', __name__)

@planner.route('/assessment/new', methods=['GET', 'POST'])
@login_required
def new_assessment():
    form = AssessmentForm()
    if form.validate_on_submit():
        assessment = Assessment(
            name=form.name.data,
            description=form.description.data,
            organization_name=form.organization_name.data,
            organization_size=form.organization_size.data,
            industry_sector=form.industry_sector.data,
            framework=form.framework.data,
            user_id=current_user.id
        )
        db.session.add(assessment)
        db.session.commit()

        flash('Assessment created successfully!', 'success')
        return redirect(url_for('planner.edit_assessment', id=assessment.id))

    return render_template('planner/assessment_form.html', form=form, title='New Assessment')

@planner.route('/assessment/<int:id>')
@login_required
def view_assessment(id):
    assessment = Assessment.query.get_or_404(id)
    if assessment.user_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('main.assessments'))

    security_controls = assessment.security_controls.all()
    risk_assessments = assessment.risk_assessments.all()

    return render_template('planner/assessment_view.html',
                         assessment=assessment,
                         security_controls=security_controls,
                         risk_assessments=risk_assessments)

@planner.route('/assessment/<int:id>/edit')
@login_required
def edit_assessment(id):
    assessment = Assessment.query.get_or_404(id)
    if assessment.user_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('main.assessments'))

    security_controls = assessment.security_controls.all()
    risk_assessments = assessment.risk_assessments.all()

    return render_template('planner/assessment_edit.html',
                         assessment=assessment,
                         security_controls=security_controls,
                         risk_assessments=risk_assessments)

@planner.route('/assessment/<int:id>/complete')
@login_required
def complete_assessment(id):
    assessment = Assessment.query.get_or_404(id)
    if assessment.user_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('main.assessments'))

    assessment.status = 'completed'
    assessment.calculate_overall_score()
    db.session.commit()

    flash('Assessment completed!', 'success')
    return redirect(url_for('planner.view_assessment', id=id))

@planner.route('/plan/new', methods=['GET', 'POST'])
@login_required
def new_plan():
    form = SecurityPlanForm()
    if form.validate_on_submit():
        # Set default dates if not provided
        start_date = form.start_date.data or datetime.utcnow()
        target_completion = form.target_completion_date.data or (start_date + timedelta(days=form.timeline_months.data * 30))

        plan = SecurityPlan(
            name=form.name.data,
            description=form.description.data,
            organization_name=form.organization_name.data,
            plan_type=form.plan_type.data,
            timeline_months=form.timeline_months.data,
            budget_estimate=form.budget_estimate.data,
            priority_focus=form.priority_focus.data,
            start_date=start_date,
            target_completion_date=target_completion,
            user_id=current_user.id
        )
        db.session.add(plan)
        db.session.commit()

        flash('Security plan created successfully!', 'success')
        return redirect(url_for('planner.edit_plan', id=plan.id))

    return render_template('planner/plan_form.html', form=form, title='New Security Plan')

@planner.route('/plan/<int:id>')
@login_required
def view_plan(id):
    plan = SecurityPlan.query.get_or_404(id)
    if plan.user_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('main.plans'))

    plan_items = plan.plan_items.order_by(PlanItem.priority.desc(), PlanItem.due_date).all()
    progress = plan.calculate_progress()
    overdue_items = plan.get_overdue_items()

    return render_template('planner/plan_view.html',
                         plan=plan,
                         plan_items=plan_items,
                         progress=progress,
                         overdue_items=overdue_items)

@planner.route('/plan/<int:id>/edit')
@login_required
def edit_plan(id):
    plan = SecurityPlan.query.get_or_404(id)
    if plan.user_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('main.plans'))

    plan_items = plan.plan_items.order_by(PlanItem.priority.desc(), PlanItem.due_date).all()
    return render_template('planner/plan_edit.html', plan=plan, plan_items=plan_items)

@planner.route('/plan/<int:id>/item/new', methods=['GET', 'POST'])
@login_required
def new_plan_item(id):
    plan = SecurityPlan.query.get_or_404(id)
    if plan.user_id != current_user.id:
        flash('Access denied', 'danger')
        return redirect(url_for('main.plans'))

    form = PlanItemForm()
    if form.validate_on_submit():
        plan_item = PlanItem(
            title=form.title.data,
            description=form.description.data,
            category=form.category.data,
            priority=form.priority.data,
            estimated_cost=form.estimated_cost.data,
            estimated_hours=form.estimated_hours.data,
            assigned_to=form.assigned_to.data,
            due_date=form.due_date.data,
            security_plan_id=plan.id
        )
        db.session.add(plan_item)
        db.session.commit()

        flash('Plan item added successfully!', 'success')
        return redirect(url_for('planner.edit_plan', id=plan.id))

    return render_template('planner/plan_item_form.html', form=form, plan=plan, title='New Plan Item')

@planner.route('/api/plan_item/<int:id>/status', methods=['POST'])
@login_required
def update_plan_item_status(id):
    plan_item = PlanItem.query.get_or_404(id)
    if plan_item.security_plan.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    data = request.get_json()
    new_status = data.get('status')

    if new_status in ['not_started', 'in_progress', 'completed', 'blocked']:
        plan_item.status = new_status
        if new_status == 'completed':
            plan_item.mark_completed()

        db.session.commit()
        return jsonify({'success': True, 'status': new_status})

    return jsonify({'error': 'Invalid status'}), 400

@planner.route('/best_practices')
@login_required
def best_practices():
    framework = request.args.get('framework', 'nist_csf')
    category = request.args.get('category')

    # Load best practices based on framework and category
    best_practices = get_best_practices(framework, category)

    return render_template('planner/best_practices.html',
                         framework=framework,
                         category=category,
                         best_practices=best_practices)

def get_best_practices(framework, category=None):
    """Get best practices based on framework and category"""
    practices = {
        'nist_csf': {
            'identify': [
                {
                    'id': 'ID.AM-1',
                    'title': 'Asset Management Policy',
                    'description': 'Formal policies and procedures for asset management are established and maintained.',
                    'implementation_guide': 'Develop comprehensive asset inventory procedures, define roles and responsibilities, and establish regular review cycles.'
                },
                {
                    'id': 'ID.RA-1',
                    'title': 'Risk Management Process',
                    'description': 'Risk management processes are established, managed, and agreed upon by organizational stakeholders.',
                    'implementation_guide': 'Implement risk assessment methodology, define risk tolerance levels, and establish continuous monitoring processes.'
                }
            ],
            'protect': [
                {
                    'id': 'PR.AC-1',
                    'title': 'Access Control Policy',
                    'description': 'Formal policies and procedures for access control are established and maintained.',
                    'implementation_guide': 'Develop access control policies, implement principle of least privilege, and establish access review procedures.'
                },
                {
                    'id': 'PR.DS-1',
                    'title': 'Data-at-Rest Protection',
                    'description': 'Data-at-rest is protected according to the organization\'s risk management strategy.',
                    'implementation_guide': 'Implement encryption for sensitive data, establish key management procedures, and classify data by sensitivity.'
                }
            ]
        }
    }

    if framework in practices:
        if category and category in practices[framework]:
            return practices[framework][category]
        return practices[framework]

    return {}