from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, IntegerField, FloatField, DateField, BooleanField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange, Optional
from datetime import datetime

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=80)])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8)])
    password2 = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

class ChangePasswordForm(FlaskForm):
    current_password = PasswordField('Current Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[DataRequired(), Length(min=8)])
    new_password2 = PasswordField('Confirm New Password', validators=[DataRequired(), EqualTo('new_password')])
    submit = SubmitField('Change Password')

class AssessmentForm(FlaskForm):
    name = StringField('Assessment Name', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Description')
    organization_name = StringField('Organization Name', validators=[DataRequired(), Length(max=200)])
    organization_size = SelectField('Organization Size',
                                  choices=[('Small', 'Small (1-50 employees)'),
                                          ('Medium', 'Medium (51-250 employees)'),
                                          ('Large', 'Large (251-1000 employees)'),
                                          ('Enterprise', 'Enterprise (1000+ employees)')],
                                  validators=[DataRequired()])
    industry_sector = SelectField('Industry Sector',
                                choices=[('Healthcare', 'Healthcare'),
                                        ('Finance', 'Financial Services'),
                                        ('Technology', 'Technology'),
                                        ('Government', 'Government'),
                                        ('Education', 'Education'),
                                        ('Retail', 'Retail'),
                                        ('Manufacturing', 'Manufacturing'),
                                        ('Other', 'Other')],
                                validators=[DataRequired()])
    framework = SelectField('Security Framework',
                           choices=[('nist_csf', 'NIST Cybersecurity Framework'),
                                   ('cis_controls', 'CIS Controls'),
                                   ('iso_27001', 'ISO 27001')],
                           validators=[DataRequired()])
    submit = SubmitField('Create Assessment')

class SecurityPlanForm(FlaskForm):
    name = StringField('Plan Name', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Description')
    organization_name = StringField('Organization Name', validators=[DataRequired(), Length(max=200)])
    plan_type = SelectField('Plan Type',
                           choices=[('strategic', 'Strategic Plan'),
                                   ('tactical', 'Tactical Plan'),
                                   ('operational', 'Operational Plan')],
                           validators=[DataRequired()])
    timeline_months = IntegerField('Timeline (Months)', validators=[DataRequired(), NumberRange(min=1, max=60)])
    budget_estimate = FloatField('Budget Estimate ($)', validators=[Optional(), NumberRange(min=0)])
    priority_focus = SelectField('Priority Focus',
                                choices=[('compliance', 'Compliance'),
                                        ('risk_reduction', 'Risk Reduction'),
                                        ('capability_building', 'Capability Building')],
                                validators=[DataRequired()])
    start_date = DateField('Start Date', validators=[Optional()])
    target_completion_date = DateField('Target Completion Date', validators=[Optional()])
    submit = SubmitField('Create Security Plan')

class PlanItemForm(FlaskForm):
    title = StringField('Item Title', validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Description')
    category = SelectField('Category',
                          choices=[('governance', 'Governance'),
                                  ('technology', 'Technology'),
                                  ('people', 'People'),
                                  ('process', 'Process')],
                          validators=[DataRequired()])
    priority = SelectField('Priority',
                          choices=[('low', 'Low'),
                                  ('medium', 'Medium'),
                                  ('high', 'High'),
                                  ('critical', 'Critical')],
                          validators=[DataRequired()])
    estimated_cost = FloatField('Estimated Cost ($)', validators=[Optional(), NumberRange(min=0)])
    estimated_hours = IntegerField('Estimated Hours', validators=[Optional(), NumberRange(min=0)])
    assigned_to = StringField('Assigned To', validators=[Optional(), Length(max=200)])
    due_date = DateField('Due Date', validators=[Optional()])
    submit = SubmitField('Add Plan Item')

class SecurityControlForm(FlaskForm):
    control_id = StringField('Control ID', validators=[Optional(), Length(max=50)])
    control_name = StringField('Control Name', validators=[DataRequired(), Length(max=200)])
    control_category = StringField('Category', validators=[Optional(), Length(max=100)])
    control_description = TextAreaField('Description')
    implementation_status = SelectField('Implementation Status',
                                       choices=[('not_implemented', 'Not Implemented'),
                                               ('partially_implemented', 'Partially Implemented'),
                                               ('implemented', 'Implemented'),
                                               ('exceeds_requirements', 'Exceeds Requirements')],
                                       validators=[DataRequired()])
    score = FloatField('Score (0-100)', validators=[Optional(), NumberRange(min=0, max=100)])
    priority = SelectField('Priority',
                          choices=[('low', 'Low'),
                                  ('medium', 'Medium'),
                                  ('high', 'High'),
                                  ('critical', 'Critical')],
                          validators=[DataRequired()])
    notes = TextAreaField('Notes')
    submit = SubmitField('Add Security Control')

class RiskAssessmentForm(FlaskForm):
    risk_name = StringField('Risk Name', validators=[DataRequired(), Length(max=200)])
    risk_description = TextAreaField('Risk Description')
    threat_source = StringField('Threat Source', validators=[Optional(), Length(max=200)])
    vulnerability_description = TextAreaField('Vulnerability Description')
    likelihood = IntegerField('Likelihood (1-5)', validators=[DataRequired(), NumberRange(min=1, max=5)])
    impact = IntegerField('Impact (1-5)', validators=[DataRequired(), NumberRange(min=1, max=5)])
    mitigation_strategy = TextAreaField('Mitigation Strategy')
    control_measures = TextAreaField('Control Measures')
    submit = SubmitField('Add Risk Assessment')

class ReportForm(FlaskForm):
    title = StringField('Report Title', validators=[DataRequired(), Length(max=200)])
    report_type = SelectField('Report Type',
                             choices=[('assessment', 'Assessment Report'),
                                     ('plan', 'Implementation Plan'),
                                     ('compliance', 'Compliance Report'),
                                     ('executive', 'Executive Summary'),
                                     ('technical', 'Technical Report')],
                             validators=[DataRequired()])
    description = TextAreaField('Description')
    organization_name = StringField('Organization Name', validators=[Optional(), Length(max=200)])
    report_period_start = DateField('Period Start', validators=[Optional()])
    report_period_end = DateField('Period End', validators=[Optional()])
    include_recommendations = BooleanField('Include Recommendations')
    include_implementation_plan = BooleanField('Include Implementation Plan')
    include_metrics = BooleanField('Include Metrics')
    executive_summary = TextAreaField('Executive Summary')
    submit = SubmitField('Generate Report')