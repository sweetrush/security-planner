from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from app.models import Assessment, SecurityPlan, PlanItem, SecurityControl, RiskAssessment
from app import db
import json
from datetime import datetime, timedelta

api = Blueprint('api', __name__)

@api.route('/assessments', methods=['GET'])
@login_required
def get_assessments():
    assessments = Assessment.query.filter_by(user_id=current_user.id).all()
    return jsonify([{
        'id': a.id,
        'name': a.name,
        'organization': a.organization_name,
        'framework': a.framework,
        'status': a.status,
        'overall_score': a.overall_score,
        'assessment_date': a.assessment_date.isoformat()
    } for a in assessments])

@api.route('/assessment/<int:id>/controls', methods=['GET', 'POST'])
@login_required
def assessment_controls(id):
    assessment = Assessment.query.get_or_404(id)
    if assessment.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    if request.method == 'POST':
        data = request.get_json()
        control = SecurityControl(
            control_id=data.get('control_id'),
            control_name=data.get('control_name'),
            control_category=data.get('control_category'),
            control_description=data.get('control_description'),
            implementation_status=data.get('implementation_status', 'not_implemented'),
            score=data.get('score', 0.0),
            priority=data.get('priority', 'medium'),
            notes=data.get('notes'),
            assessment_id=assessment.id
        )
        db.session.add(control)
        db.session.commit()
        assessment.calculate_overall_score()

        return jsonify({
            'id': control.id,
            'control_id': control.control_id,
            'control_name': control.control_name,
            'implementation_status': control.implementation_status,
            'score': control.score
        }), 201

    controls = assessment.security_controls.all()
    return jsonify([{
        'id': c.id,
        'control_id': c.control_id,
        'control_name': c.control_name,
        'control_category': c.control_category,
        'implementation_status': c.implementation_status,
        'score': c.score,
        'priority': c.priority,
        'last_assessed': c.last_assessed.isoformat()
    } for c in controls])

@api.route('/assessment/<int:id>/risks', methods=['GET', 'POST'])
@login_required
def assessment_risks(id):
    assessment = Assessment.query.get_or_404(id)
    if assessment.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    if request.method == 'POST':
        data = request.get_json()
        risk = RiskAssessment(
            risk_name=data.get('risk_name'),
            risk_description=data.get('risk_description'),
            threat_source=data.get('threat_source'),
            vulnerability_description=data.get('vulnerability_description'),
            likelihood=data.get('likelihood', 1),
            impact=data.get('impact', 1),
            mitigation_strategy=data.get('mitigation_strategy'),
            control_measures=data.get('control_measures'),
            assessment_id=assessment.id
        )
        risk.calculate_risk_score()
        db.session.add(risk)

        return jsonify({
            'id': risk.id,
            'risk_name': risk.risk_name,
            'risk_level': risk.risk_level,
            'risk_score': risk.risk_score
        }), 201

    risks = assessment.risk_assessments.all()
    return jsonify([{
        'id': r.id,
        'risk_name': r.risk_name,
        'risk_level': r.risk_level,
        'risk_score': r.risk_score,
        'likelihood': r.likelihood,
        'impact': r.impact,
        'status': r.status
    } for r in risks])

@api.route('/plans', methods=['GET'])
@login_required
def get_plans():
    plans = SecurityPlan.query.filter_by(user_id=current_user.id).all()
    return jsonify([{
        'id': p.id,
        'name': p.name,
        'organization': p.organization_name,
        'status': p.status,
        'progress': p.calculate_progress(),
        'created_at': p.created_at.isoformat()
    } for p in plans])

@api.route('/plan/<int:id>/items', methods=['GET', 'POST'])
@login_required
def plan_items(id):
    plan = SecurityPlan.query.get_or_404(id)
    if plan.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    if request.method == 'POST':
        data = request.get_json()
        item = PlanItem(
            title=data.get('title'),
            description=data.get('description'),
            category=data.get('category'),
            priority=data.get('priority', 'medium'),
            estimated_cost=data.get('estimated_cost'),
            estimated_hours=data.get('estimated_hours'),
            assigned_to=data.get('assigned_to'),
            due_date=datetime.fromisoformat(data.get('due_date')) if data.get('due_date') else None,
            security_plan_id=plan.id
        )
        db.session.add(item)
        db.session.commit()

        return jsonify({
            'id': item.id,
            'title': item.title,
            'status': item.status,
            'priority': item.priority
        }), 201

    items = plan.plan_items.all()
    return jsonify([{
        'id': i.id,
        'title': i.title,
        'category': i.category,
        'status': i.status,
        'priority': i.priority,
        'estimated_cost': i.estimated_cost,
        'due_date': i.due_date.isoformat() if i.due_date else None,
        'assigned_to': i.assigned_to
    } for i in items])

@api.route('/plan_item/<int:id>/update', methods=['PUT'])
@login_required
def update_plan_item(id):
    item = PlanItem.query.get_or_404(id)
    if item.security_plan.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    data = request.get_json()

    if 'status' in data:
        item.status = data['status']
        if data['status'] == 'completed':
            item.mark_completed()

    if 'actual_cost' in data:
        item.actual_cost = data['actual_cost']

    if 'actual_hours' in data:
        item.actual_hours = data['actual_hours']

    if 'notes' in data:
        item.notes = data['notes']

    db.session.commit()

    return jsonify({
        'id': item.id,
        'status': item.status,
        'actual_cost': item.actual_cost,
        'actual_hours': item.actual_hours
    })

@api.route('/control/<int:id>/update', methods=['PUT'])
@login_required
def update_security_control(id):
    control = SecurityControl.query.get_or_404(id)
    if control.assessment.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    data = request.get_json()

    if 'implementation_status' in data:
        control.implementation_status = data['implementation_status']

    if 'score' in data:
        control.score = data['score']

    if 'notes' in data:
        control.notes = data['notes']

    if 'priority' in data:
        control.priority = data['priority']

    control.last_assessed = datetime.utcnow()
    db.session.commit()
    control.assessment.calculate_overall_score()

    return jsonify({
        'id': control.id,
        'implementation_status': control.implementation_status,
        'score': control.score,
        'assessment_score': control.assessment.overall_score
    })

@api.route('/risk/<int:id>/update', methods=['PUT'])
@login_required
def update_risk_assessment(id):
    risk = RiskAssessment.query.get_or_404(id)
    if risk.assessment.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403

    data = request.get_json()

    if 'likelihood' in data:
        risk.likelihood = data['likelihood']

    if 'impact' in data:
        risk.impact = data['impact']

    if 'mitigation_strategy' in data:
        risk.mitigation_strategy = data['mitigation_strategy']

    if 'status' in data:
        risk.status = data['status']

    risk.calculate_risk_score()

    return jsonify({
        'id': risk.id,
        'risk_score': risk.risk_score,
        'risk_level': risk.risk_level
    })

@api.route('/dashboard/stats')
@login_required
def dashboard_stats():
    """Get dashboard statistics"""
    assessment_count = Assessment.query.filter_by(user_id=current_user.id).count()
    plan_count = SecurityPlan.query.filter_by(user_id=current_user.id).count()

    active_assessments = Assessment.query.filter_by(
        user_id=current_user.id,
        status='in_progress'
    ).count()

    active_plans = SecurityPlan.query.filter_by(
        user_id=current_user.id,
        status='in_progress'
    ).count()

    # Get recent activity
    recent_assessments = Assessment.query.filter_by(user_id=current_user.id)\
        .order_by(Assessment.assessment_date.desc()).limit(5).all()

    return jsonify({
        'assessment_count': assessment_count,
        'plan_count': plan_count,
        'active_assessments': active_assessments,
        'active_plans': active_plans,
        'recent_assessments': [{
            'id': a.id,
            'name': a.name,
            'framework': a.framework,
            'score': a.overall_score,
            'date': a.assessment_date.strftime('%Y-%m-%d')
        } for a in recent_assessments]
    })