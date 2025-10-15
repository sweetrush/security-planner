from datetime import datetime
from app import db

class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    report_type = db.Column(db.String(50))  # assessment, plan, compliance, executive, technical
    description = db.Column(db.Text)
    organization_name = db.Column(db.String(200))
    report_period_start = db.Column(db.DateTime)
    report_period_end = db.Column(db.DateTime)
    generated_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='draft')  # draft, generating, completed, failed
    file_path = db.Column(db.String(500))  # Path to generated PDF/file
    template_used = db.Column(db.String(100))
    include_recommendations = db.Column(db.Boolean, default=True)
    include_implementation_plan = db.Column(db.Boolean, default=True)
    include_metrics = db.Column(db.Boolean, default=True)
    executive_summary = db.Column(db.Text)
    key_findings = db.Column(db.Text)

    # Foreign keys
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    assessment_id = db.Column(db.Integer, db.ForeignKey('assessment.id'))
    security_plan_id = db.Column(db.Integer, db.ForeignKey('security_plan.id'))

    # Relationships
    sections = db.relationship('ReportSection', backref='report', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Report {self.title}>'

    def get_status_color(self):
        status_colors = {
            'draft': 'secondary',
            'generating': 'primary',
            'completed': 'success',
            'failed': 'danger'
        }
        return status_colors.get(self.status, 'secondary')

    def calculate_completion_percentage(self):
        total_sections = self.sections.count()
        if total_sections == 0:
            return 0

        completed_sections = self.sections.filter_by(status='completed').count()
        return (completed_sections / total_sections) * 100

class ReportSection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    section_title = db.Column(db.String(200), nullable=False)
    section_order = db.Column(db.Integer, nullable=False)
    content = db.Column(db.Text)
    section_type = db.Column(db.String(50))  # text, table, chart, recommendation, metrics
    status = db.Column(db.String(20), default='pending')  # pending, generating, completed, failed
    data_source = db.Column(db.String(100))  # assessment, plan, compliance_framework
    metadata = db.Column(db.Text)  # JSON string with additional section data
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Foreign keys
    report_id = db.Column(db.Integer, db.ForeignKey('report.id'), nullable=False)

    def __repr__(self):
        return f'<ReportSection {self.section_title}>'

    def get_status_color(self):
        status_colors = {
            'pending': 'secondary',
            'generating': 'primary',
            'completed': 'success',
            'failed': 'danger'
        }
        return status_colors.get(self.status, 'secondary')