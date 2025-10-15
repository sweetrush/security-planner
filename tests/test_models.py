import unittest
from app import create_app, db
from app.models import User, Assessment, SecurityPlan, SecurityControl, RiskAssessment
from datetime import datetime

class TestModels(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_user_creation(self):
        user = User(username='testuser', email='test@example.com', password_hash='hashed_password')
        db.session.add(user)
        db.session.commit()

        self.assertEqual(user.username, 'testuser')
        self.assertEqual(user.email, 'test@example.com')
        self.assertFalse(user.is_admin)
        self.assertTrue(user.is_active)

    def test_assessment_creation(self):
        user = User(username='testuser', email='test@example.com', password_hash='hashed_password')
        db.session.add(user)
        db.session.commit()

        assessment = Assessment(
            name='Test Assessment',
            organization_name='Test Org',
            framework='nist_csf',
            user_id=user.id
        )
        db.session.add(assessment)
        db.session.commit()

        self.assertEqual(assessment.name, 'Test Assessment')
        self.assertEqual(assessment.organization_name, 'Test Org')
        self.assertEqual(assessment.framework, 'nist_csf')
        self.assertEqual(assessment.status, 'draft')
        self.assertEqual(assessment.overall_score, 0.0)

    def test_security_control_creation(self):
        user = User(username='testuser', email='test@example.com', password_hash='hashed_password')
        db.session.add(user)
        db.session.commit()

        assessment = Assessment(
            name='Test Assessment',
            organization_name='Test Org',
            framework='nist_csf',
            user_id=user.id
        )
        db.session.add(assessment)
        db.session.commit()

        control = SecurityControl(
            control_id='ID.AM-1',
            control_name='Asset Management',
            control_category='Identify',
            assessment_id=assessment.id
        )
        db.session.add(control)
        db.session.commit()

        self.assertEqual(control.control_id, 'ID.AM-1')
        self.assertEqual(control.control_name, 'Asset Management')
        self.assertEqual(control.implementation_status, 'not_implemented')
        self.assertEqual(control.score, 0.0)

    def test_risk_assessment_creation(self):
        user = User(username='testuser', email='test@example.com', password_hash='hashed_password')
        db.session.add(user)
        db.session.commit()

        assessment = Assessment(
            name='Test Assessment',
            organization_name='Test Org',
            framework='nist_csf',
            user_id=user.id
        )
        db.session.add(assessment)
        db.session.commit()

        risk = RiskAssessment(
            risk_name='Test Risk',
            risk_description='A test risk',
            likelihood=3,
            impact=4,
            assessment_id=assessment.id
        )
        db.session.add(risk)
        db.session.commit()

        self.assertEqual(risk.risk_name, 'Test Risk')
        self.assertEqual(risk.likelihood, 3)
        self.assertEqual(risk.impact, 4)
        self.assertEqual(risk.risk_score, 12)
        self.assertEqual(risk.risk_level, 'high')

    def test_assessment_overall_score_calculation(self):
        user = User(username='testuser', email='test@example.com', password_hash='hashed_password')
        db.session.add(user)
        db.session.commit()

        assessment = Assessment(
            name='Test Assessment',
            organization_name='Test Org',
            framework='nist_csf',
            user_id=user.id
        )
        db.session.add(assessment)
        db.session.commit()

        # Add security controls
        control1 = SecurityControl(
            control_id='ID.AM-1',
            control_name='Asset Management 1',
            assessment_id=assessment.id,
            score=80.0
        )
        control2 = SecurityControl(
            control_id='ID.AM-2',
            control_name='Asset Management 2',
            assessment_id=assessment.id,
            score=60.0
        )
        db.session.add_all([control1, control2])
        db.session.commit()

        # Calculate overall score
        score = assessment.calculate_overall_score()
        self.assertEqual(score, 70.0)

    def test_security_plan_creation(self):
        user = User(username='testuser', email='test@example.com', password_hash='hashed_password')
        db.session.add(user)
        db.session.commit()

        plan = SecurityPlan(
            name='Test Security Plan',
            organization_name='Test Org',
            plan_type='strategic',
            timeline_months=12,
            user_id=user.id
        )
        db.session.add(plan)
        db.session.commit()

        self.assertEqual(plan.name, 'Test Security Plan')
        self.assertEqual(plan.plan_type, 'strategic')
        self.assertEqual(plan.timeline_months, 12)
        self.assertEqual(plan.status, 'draft')

if __name__ == '__main__':
    unittest.main()