# Hospital Management API

A backend REST API for managing hospital operations, including patient and doctor management, appointments, medical records, prescriptions, role-based access control, and audit logging.

Built with Django REST Framework, PostgreSQL, JWT authentication, Docker, and GitHub Actions.

## Features

### Authentication and Authorization
- JWT-based authentication using access and refresh tokens
- User registration and profile management
- Role-based access control (RBAC)
- Supported user roles:
  - `ADMIN`
  - `DOCTOR`
  - `RECEPTIONIST`
  - `PATIENT`

### Patient Management
- Patient registration and profile management
- Patient information retrieval and updates
- Role-based access to patient records

### Doctor Management
- Doctor profile creation and management
- Doctor specialization and qualification information
- License number management
- Consultation fee and availability management

### Appointment Management
- Appointment booking and management
- Doctor availability scheduling
- Appointment status management
- Appointment cancellation
- Prevention of overlapping doctor and patient appointments
- Validation of doctor availability and appointment time

### Medical Records
- Medical record creation and management
- Diagnosis and treatment information
- Symptoms and examination details
- Follow-up date management
- Access restricted according to user roles

### Prescriptions
- Prescription creation and management
- Doctor-based prescription authorization
- Patient access to their own prescriptions

### Audit Logging
- Audit log creation
- Restricted audit log access
- Prevention of audit log updates and deletion

### API Documentation
- Swagger UI
- ReDoc
- OpenAPI schema

### DevOps and Deployment
- Docker-based application environment
- PostgreSQL database container
- Gunicorn application server
- GitHub Actions CI workflow
- GitHub Actions deployment workflow for AWS EC2
- Nginx reverse proxy configuration

## Technology Stack

| Category | Technology |
|---|---|
| Language | Python 3.13 |
| Backend Framework | Django 6.1.3 |
| REST API | Django REST Framework |
| Authentication | Simple JWT |
| Database | PostgreSQL 16 |
| API Documentation | drf-spectacular |
| Filtering | django-filter |
| Application Server | Gunicorn |
| Web Server Configuration | Nginx |
| Containerization | Docker, Docker Compose |
| Testing | pytest, pytest-django |
| CI/CD | GitHub Actions |
| Deployment Target | AWS EC2 |

## Project Structure

```text
hospital-management-api/
│
├── accounts/
│   ├── migrations/
│   ├── models.py
│   ├── managers.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── patients/
│   ├── migrations/
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── services.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── doctors/
│   ├── migrations/
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── services.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── appointments/
│   ├── migrations/
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── services.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── medical_records/
│   ├── migrations/
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── services.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── prescriptions/
│   ├── migrations/
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── services.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── audit_logs/
│   ├── migrations/
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── services.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── common/
│   ├── exceptions.py
│   ├── pagination.py
│   ├── permissions.py
│   └── validators.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── docker/
│   └── nginx/
│       └── default.conf
│
├── tests/
│   └── conftest.py
│
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── deploy.yml
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## API Endpoints

The following table lists the API route groups configured in the project.

| Module | Base Endpoint |
|---|---|
| Authentication | `/api/auth/` |
| Accounts | `/api/accounts/` |
| Patients | `/api/patients/` |
| Doctors | `/api/doctors/` |
| Appointments | `/api/appointments/` |
| Medical Records | `/api/medical-records/` |
| Prescriptions | `/api/prescriptions/` |
| Audit Logs | `/api/audit-logs/` |

### Authentication Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/token/` | Obtain JWT access and refresh tokens |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| POST | `/api/accounts/register/` | Register a user |
| GET | `/api/accounts/me/` | Retrieve current user profile |
| PATCH | `/api/accounts/me/` | Update current user profile |

### API Documentation

| Resource | Endpoint |
|---|---|
| Swagger UI | `/api/docs/` |
| ReDoc | `/api/redoc/` |
| OpenAPI Schema | `/api/schema/` |
| Django Admin | `/admin/` |

## Authentication

The API uses JWT authentication through `djangorestframework-simplejwt`.

### 1. Register a User

```http
POST /api/accounts/register/
Content-Type: application/json
```

Example request:

```json
{
    "username": "patient01",
    "email": "patient@example.com",
    "password": "YourStrongPassword123!",
    "first_name": "John",
    "last_name": "Doe",
    "phone_number": "+8801712345678"
}
```

### 2. Obtain JWT Tokens

```http
POST /api/auth/token/
Content-Type: application/json
```

Example request:

```json
{
    "email": "patient@example.com",
    "password": "YourStrongPassword123!"
}
```

Use the returned access token in subsequent authenticated requests:

```http
Authorization: Bearer <access_token>
```

### 3. Refresh Access Token

```http
POST /api/auth/token/refresh/
Content-Type: application/json
```

Example request:

```json
{
    "refresh": "<refresh_token>"
}
```

## Role-Based Access Control

The application uses role-based permissions to restrict access to protected resources.

| Role | General Responsibility |
|---|---|
| ADMIN | Administrative management and authorized system access |
| DOCTOR | Doctor-related operations, appointments, medical records, and prescriptions |
| RECEPTIONIST | Patient, doctor, and appointment administration according to permissions |
| PATIENT | Own profile, appointments, medical records, and prescriptions |

Access is enforced through authentication, permission classes, queryset filtering, and service-layer validation.

## Appointment Conflict Prevention

Appointment scheduling includes business-rule validation to prevent conflicting bookings.

The appointment service validates:

- Appointment start and end times
- Future appointment scheduling
- Doctor availability
- Doctor and patient active status
- Existing overlapping appointments
- Appointment status before modification or cancellation

The service also uses database transactions and row-level locking during appointment creation to help protect concurrent booking operations.

## Local Development Setup

### Prerequisites

Install the following:

- Python 3.13
- Docker Desktop
- Docker Compose
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/MKdir75/hospital-management-api.git
cd hospital-management-api
```

Replace the placeholder with your actual repository URL.

### 2. Create Environment File

Copy the example environment file.

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

### 3. Configure Environment Variables

Update your local `.env` file:

```env
SECRET_KEY=your-new-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=hospital_db
DB_USER=hospital_user
DB_PASSWORD=your-database-password
DB_HOST=db
DB_PORT=5432

TIME_ZONE=Asia/Dhaka
```

Use a unique secret key and strong database password. Never commit `.env` or production credentials to Git.

### 4. Build and Start Docker Containers

```bash
docker compose build
```

```bash
docker compose up -d
```

Check container status:

```bash
docker compose ps
```

The local Docker Compose configuration starts:

- PostgreSQL database
- Django API application served by Gunicorn

### 5. Run Database Migrations

```bash
docker compose exec web python manage.py migrate
```

### 6. Create Django Superuser

```bash
docker compose exec web python manage.py createsuperuser
```

Follow the prompts to create an administrative account.

### 7. Access the Application

The local API is exposed on port `8002`.

| Resource | Local URL |
|---|---|
| API | http://localhost:8002/ |
| Swagger UI | http://localhost:8002/api/docs/ |
| ReDoc | http://localhost:8002/api/redoc/ |
| Django Admin | http://localhost:8002/admin/ |

## Running Tests

The project uses pytest and pytest-django.

Run the complete test suite inside Docker:

```bash
docker compose run --rm --entrypoint pytest web -v
```

Run Django system checks:

```bash
docker compose exec web python manage.py check
```

Run tests for an individual application:

```bash
docker compose run --rm --entrypoint pytest web accounts/tests.py -v
```

Replace `accounts/tests.py` with another app's test file when needed.

### Test Results

The current recorded automated test run:

```text
48 passed
1 warning
```

The test coverage includes:

- Accounts
- Patients
- Doctors
- Appointments
- Medical Records
- Prescriptions
- Audit Logs

The Django system check also completed without reported issues.

## Continuous Integration

The CI workflow is located at:

```text
.github/workflows/ci.yml
```

It runs on:

- Pushes to `main` and `develop`
- Pull requests targeting `main` and `develop`
- Manual workflow dispatch

The workflow:

1. Checks out the repository.
2. Sets up Python 3.13.
3. Starts a PostgreSQL 16 service.
4. Installs Python dependencies.
5. Runs Django system checks.
6. Executes the automated test suite.

## Continuous Deployment

The deployment workflow is located at:

```text
.github/workflows/deploy.yml
```

It is configured to run on:

- Pushes to `main`
- Manual workflow dispatch

The deployment job uses a self-hosted Linux x64 GitHub Actions runner.

The configured deployment process:

1. Changes to the application directory on EC2.
2. Pulls the latest code from the `main` branch.
3. Builds production Docker containers.
4. Starts the application.
5. Runs database migrations.
6. Checks container status.

The workflow expects the following EC2 application directory:

```text
/home/ubuntu/hospital-management-api
```

It also expects a production Compose file:

```text
docker-compose.prod.yml
```

Before using deployment, configure the EC2 instance, self-hosted runner, Docker permissions, production environment variables, and production Compose file.

## Nginx Configuration

The Nginx configuration is located at:

```text
docker/nginx/default.conf
```

It includes:

- Reverse proxy to the Django application
- Static file serving
- Media file serving
- Maximum request body size configuration
- Security response headers
- Proxy timeout configuration

The supplied Nginx configuration listens on HTTP port 80. Configure HTTPS/TLS before exposing the application for real production use.

## Environment Variables

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | Django debug mode |
| `ALLOWED_HOSTS` | Allowed hostnames |
| `DB_NAME` | PostgreSQL database name |
| `DB_USER` | PostgreSQL username |
| `DB_PASSWORD` | PostgreSQL password |
| `DB_HOST` | Database host |
| `DB_PORT` | Database port |
| `TIME_ZONE` | Application timezone |

## Security Considerations

- Keep secret keys and database credentials outside source control.
- Use strong, unique production credentials.
- Set `DEBUG=False` in production.
- Configure appropriate production `ALLOWED_HOSTS`.
- Use HTTPS/TLS in production.
- Apply role-based access restrictions to sensitive hospital data.
- Avoid using real patient information in development and testing environments.
- Back up the PostgreSQL database regularly.

## Current Project Status

The recorded development verification includes:

- Database migrations applied
- Django system check successful
- Docker-based application environment configured
- 48 automated tests passing in the recorded test run
- CI workflow configured
- EC2 deployment workflow configured

Production readiness still depends on deployment verification, HTTPS configuration, secrets management, backups, and security review.

## License

No license has been specified for this repository yet.
