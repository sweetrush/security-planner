from datetime import datetime
from app import db

class Assessment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    organization_name = db.Column(db.String(200), nullable=False)
    organization_size = db.Column(db.String(50))  # Small, Medium, Large, Enterprise
    industry_sector = db.Column(db.String(100))
    assessment_date = db.Column(db.DateTime, default=datetime.utcnow)
    framework = db.Column(db.String(50))  # nist_csf, cis_controls, iso_27001
    maturity_level = db.Column(db.Integer, default=1)  # 1-5 maturity scale
    overall_score = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default='draft')  # draft, in_progress, completed, archived

    # Foreign keys
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    # Relationships
    security_controls = db.relationship('SecurityControl', backref='assessment', lazy='dynamic', cascade='all, delete-orphan')
    risk_assessments = db.relationship('RiskAssessment', backref='assessment', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Assessment {self.name}>'

    def calculate_overall_score(self):
        controls = self.security_controls.all()
        if not controls:
            return 0.0

        total_score = sum(control.score for control in controls)
        self.overall_score = total_score / len(controls)
        db.session.commit()
        return self.overall_score

    def get_maturity_level_name(self):
        maturity_levels = {
            1: "Initial/Ad Hoc",
            2: "Informal",
            3: "Formal",
            4: "Managed",
            5: "Optimized"
        }
        return maturity_levels.get(self.maturity_level, "Unknown")

class SecurityControl(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    control_id = db.Column(db.String(50))  # NIST control ID, CIS control number, etc.
    control_name = db.Column(db.String(200), nullable=False)
    control_category = db.Column(db.String(100))
    control_description = db.Column(db.Text)
    implementation_status = db.Column(db.String(20), default='not_implemented')
    score = db.Column(db.Float, default=0.0)  # 0-100 score
    priority = db.Column(db.String(20), default='medium')  # low, medium, high, critical
    notes = db.Column(db.Text)
    evidence_files = db.Column(db.Text)  # JSON string of file paths
    last_assessed = db.Column(db.DateTime, default=datetime.utcnow)

    # Foreign keys
    assessment_id = db.Column(db.Integer, db.ForeignKey('assessment.id'), nullable=False)

    def __repr__(self):
        return f'<SecurityControl {self.control_name}>'

    def get_status_color(self):
        status_colors = {
            'not_implemented': 'danger',
            'partially_implemented': 'warning',
            'implemented': 'success',
            'exceeds_requirements': 'primary'
        }
        return status_colors.get(self.implementation_status, 'secondary')

class RiskAssessment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    risk_name = db.Column(db.String(200), nullable=False)
    risk_description = db.Column(db.Text)
    threat_source = db.Column(db.String(200))
    vulnerability_description = db.Column(db.Text)
    likelihood = db.Column(db.Integer, default=1)  # 1-5 scale
    impact = db.Column(db.Integer, default=1)  # 1-5 scale
    risk_score = db.Column(db.Float, default=0.0)  # likelihood * impact
    risk_level = db.Column(db.String(20))  # low, medium, high, critical
    mitigation_strategy = db.Column(db.Text)
    control_measures = db.Column(db.Text)
    residual_risk = db.Column(db.Integer)
    review_date = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='identified')  # identified, assessed, mitigated, accepted, transferred

    # Foreign keys
    assessment_id = db.Column(db.Integer, db.ForeignKey('assessment.id'), nullable=False)

    def __repr__(self):
        return f'<RiskAssessment {self.risk_name}>'

    def calculate_risk_score(self):
        self.risk_score = self.likelihood * self.impact

        # Determine risk level based on score
        if self.risk_score <= 2:
            self.risk_level = 'low'
        elif self.risk_score <= 6:
            self.risk_level = 'medium'
        elif self.risk_score <= 12:
            self.risk_level = 'high'
        else:
            self.risk_level = 'critical'

        db.session.commit()
        return self.risk_score

    def get_risk_color(self):
        risk_colors = {
            'low': 'success',
            'medium': 'warning',
            'high': 'danger',
            'critical': 'dark'
        }
        return risk_colors.get(self.risk_level, 'secondary')