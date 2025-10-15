from datetime import datetime
from app import db

class SecurityPlan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    organization_name = db.Column(db.String(200), nullable=False)
    plan_type = db.Column(db.String(50))  # strategic, tactical, operational
    timeline_months = db.Column(db.Integer, default=12)
    budget_estimate = db.Column(db.Float)
    priority_focus = db.Column(db.String(100))  # compliance, risk_reduction, capability_building
    status = db.Column(db.String(20), default='draft')  # draft, approved, in_progress, completed, archived
    start_date = db.Column(db.DateTime)
    target_completion_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Foreign keys
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    assessment_id = db.Column(db.Integer, db.ForeignKey('assessment.id'))

    # Relationships
    plan_items = db.relationship('PlanItem', backref='security_plan', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<SecurityPlan {self.name}>'

    def calculate_progress(self):
        items = self.plan_items.all()
        if not items:
            return 0.0

        completed_items = sum(1 for item in items if item.status == 'completed')
        progress = (completed_items / len(items)) * 100
        return round(progress, 2)

    def get_overdue_items(self):
        from datetime import datetime
        return self.plan_items.filter(
            PlanItem.due_date < datetime.utcnow(),
            PlanItem.status.in_(['not_started', 'in_progress'])
        ).all()

class PlanItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(100))  # governance, technology, people, process
    priority = db.Column(db.String(20), default='medium')  # low, medium, high, critical
    status = db.Column(db.String(20), default='not_started')  # not_started, in_progress, completed, blocked
    estimated_cost = db.Column(db.Float)
    actual_cost = db.Column(db.Float)
    estimated_hours = db.Column(db.Integer)
    actual_hours = db.Column(db.Integer)
    dependencies = db.Column(db.Text)  # JSON string of dependent item IDs
    assigned_to = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    due_date = db.Column(db.DateTime)
    completed_date = db.Column(db.DateTime)

    # Foreign keys
    security_plan_id = db.Column(db.Integer, db.ForeignKey('security_plan.id'), nullable=False)

    # Relationships
    implementation_steps = db.relationship('ImplementationStep', backref='plan_item', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<PlanItem {self.title}>'

    def mark_completed(self):
        self.status = 'completed'
        self.completed_date = datetime.utcnow()
        db.session.commit()

    def get_priority_color(self):
        priority_colors = {
            'low': 'success',
            'medium': 'info',
            'high': 'warning',
            'critical': 'danger'
        }
        return priority_colors.get(self.priority, 'secondary')

    def get_status_color(self):
        status_colors = {
            'not_started': 'secondary',
            'in_progress': 'primary',
            'completed': 'success',
            'blocked': 'danger'
        }
        return status_colors.get(self.status, 'secondary')

class ImplementationStep(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    step_number = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text, nullable=False)
    instructions = db.Column(db.Text)
    deliverables = db.Column(db.Text)
    tools_required = db.Column(db.Text)
    resources_needed = db.Column(db.Text)
    verification_method = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending, in_progress, completed, skipped
    notes = db.Column(db.Text)
    estimated_duration_hours = db.Column(db.Integer)
    actual_duration_hours = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_date = db.Column(db.DateTime)

    # Foreign keys
    plan_item_id = db.Column(db.Integer, db.ForeignKey('plan_item.id'), nullable=False)

    def __repr__(self):
        return f'<ImplementationStep {self.step_number}>'

    def mark_completed(self):
        self.status = 'completed'
        self.completed_date = datetime.utcnow()
        db.session.commit()

    def get_completion_percentage(self):
        steps = self.query.filter_by(plan_item_id=self.plan_item_id).all()
        if not steps:
            return 0

        completed_steps = sum(1 for step in steps if step.status == 'completed')
        return (completed_steps / len(steps)) * 100