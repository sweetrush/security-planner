from datetime import datetime
from app import db, login_manager
from flask_login import UserMixin

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    # Relationships
    assessments = db.relationship('Assessment', backref='creator', lazy='dynamic', cascade='all, delete-orphan')
    security_plans = db.relationship('SecurityPlan', backref='creator', lazy='dynamic', cascade='all, delete-orphan')
    reports = db.relationship('Report', backref='creator', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.username}>'

    def get_assessment_count(self):
        return self.assessments.count()

    def get_plan_count(self):
        return self.security_plans.count()

    def get_report_count(self):
        return self.reports.count()

    def update_last_login(self):
        self.last_login = datetime.utcnow()
        db.session.commit()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))