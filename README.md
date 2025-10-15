# Security Planner

A comprehensive web application for organizations to develop and deploy their security support based on computer network research best practices.

## Features

- **Security Assessments**: Conduct comprehensive assessments using NIST CSF, CIS Controls, and ISO 27001 frameworks
- **Implementation Planning**: Create detailed security plans with timelines, budgets, and actionable steps
- **Best Practices Library**: Access industry-standard security controls and guidelines
- **Progress Tracking**: Monitor your security improvement journey with real-time progress tracking
- **Reporting Dashboard**: Generate executive summaries and detailed technical reports
- **Compliance Tracking**: Monitor regulatory compliance status

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLAlchemy with SQLite (development), PostgreSQL (production)
- **Frontend**: Bootstrap 5, JavaScript, Chart.js
- **Security Frameworks**: NIST Cybersecurity Framework, CIS Controls, ISO 27001

## Installation

### Prerequisites

- Python 3.8+
- pip
- virtualenv (recommended)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd security-planner
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up configuration**
   ```bash
   cp config.py.example config.py
   # Edit config.py with your settings
   ```

5. **Initialize the database**
   ```bash
   flask deploy
   ```

6. **Run the application**
   ```bash
   python run.py
   ```

The application will be available at `http://localhost:5000`

## Configuration

### Environment Variables

- `SECRET_KEY`: Flask secret key (required for production)
- `DATABASE_URL`: Database connection string
- `FLASK_CONFIG`: Configuration environment (development/production/testing)
- `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`: Email settings

### Security Settings

- `UPLOAD_FOLDER`: Directory for file uploads
- `MAX_CONTENT_LENGTH`: Maximum file upload size (default: 16MB)

## Usage

### Getting Started

1. **Register an account** or use the default admin account:
   - Username: `admin`
   - Password: `admin123`

2. **Create your first assessment**:
   - Navigate to "Assessments" → "New Assessment"
   - Select your security framework (NIST CSF, CIS Controls, or ISO 27001)
   - Fill in organization details

3. **Add security controls**:
   - Review recommended controls from the best practices library
   - Assess current implementation status
   - Add evidence and notes

4. **Generate a security plan**:
   - Create a strategic, tactical, or operational plan
   - Add implementation items with timelines and budgets
   - Track progress against milestones

5. **Generate reports**:
   - Create assessment reports for stakeholders
   - Generate compliance documentation
   - Export data for further analysis

## Security Frameworks

### NIST Cybersecurity Framework

The NIST CSF provides a policy framework of computer security guidance organized into five core functions:

1. **Identify**: Develop an organizational understanding to manage cybersecurity risk
2. **Protect**: Develop and implement appropriate safeguards
3. **Detect**: Develop and implement activities to identify cybersecurity events
4. **Respond**: Develop and implement activities to take action regarding detected events
5. **Recover**: Develop and implement activities to maintain plans for resilience

### CIS Controls

The CIS Controls are a prioritized list of actions that collectively form a defense-in-depth set of best practices:

- **Basic Controls**: Essential for blocking known high-priority attack vectors
- **Foundational Controls**: Technical best practices for cybersecurity
- **Organizational Controls**: People, process, and technology improvements

## API Endpoints

The application provides RESTful API endpoints for integration:

- `GET /api/assessments`: List user assessments
- `POST /api/assessment/{id}/controls`: Add security controls
- `GET /api/plans`: List security plans
- `PUT /api/plan_item/{id}/update`: Update plan item status

## Testing

Run the test suite:

```bash
python -m pytest tests/
```

Or run specific test files:

```bash
python -m pytest tests/test_models.py
```

## Deployment

### Production Deployment

1. **Set environment variables**:
   ```bash
   export FLASK_CONFIG=production
   export SECRET_KEY=your-secret-key
   export DATABASE_URL=your-production-database-url
   ```

2. **Initialize production database**:
   ```bash
   flask deploy
   ```

3. **Run with WSGI server** (e.g., Gunicorn):
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
   ```

### Docker Deployment

```bash
# Build image
docker build -t security-planner .

# Run container
docker run -p 5000:5000 security-planner
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## Security Considerations

- All sensitive data is encrypted at rest
- Passwords are hashed using bcrypt
- CSRF protection is enabled
- Secure headers are configured
- Regular security audits are recommended

## Support

For support and documentation:

- **Documentation**: `/help` route in the application
- **Issues**: Report issues via the project repository
- **Email**: Contact support for enterprise deployments

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Changelog

### Version 1.0.0

- Initial release
- NIST CSF, CIS Controls, and ISO 27001 framework support
- Security assessment and planning tools
- Comprehensive reporting system
- RESTful API
- User authentication and authorization