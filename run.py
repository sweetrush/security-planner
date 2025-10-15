import os
from app import create_app, db
from app.models import User, Assessment, SecurityPlan
from flask.cli import with_appcontext
import click

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Assessment': Assessment, 'SecurityPlan': SecurityPlan}

@click.command()
@with_appcontext
def init_db():
    """Initialize the database with default data."""
    db.create_all()
    click.echo('Database initialized.')

@app.cli.command()
def deploy():
    """Run deployment tasks."""
    # Create database tables
    db.create_all()

    # Create initial admin user if it doesn't exist
    from app.models.user import User
    from werkzeug.security import generate_password_hash

    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@example.com',
            password_hash=generate_password_hash('admin123'),
            is_admin=True
        )
        db.session.add(admin)
        db.session.commit()
        click.echo('Admin user created.')

    click.echo('Deployment completed.')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)