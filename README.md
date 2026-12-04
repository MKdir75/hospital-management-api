# Hospital Management API

A backend REST API for managing hospital operations, including patient and doctor management, appointments, medical records, prescriptions, role-based access control, and audit logging.

Built with Django REST Framework, PostgreSQL, JWT authentication, Docker, Nginx, GitHub Actions, and AWS EC2.

## Features

### Authentication and Authorization
- JWT-based authentication using access and refresh tokens
- User registration and profile management
- Role-based access control (RBAC)
- Supported roles:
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
- Specialization and qualification information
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
- Role-based access restrictions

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

### Health Monitoring
- Application health endpoint
- Database connectivity check
- Returns HTTP 200 when healthy and HTTP 503 when the database is unavailable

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
| Reverse Proxy | Nginx |
| Containerization | Docker, Docker Compose |
| Testing | pytest, pytest-django |
| CI/CD | GitHub Actions |
| Container Registry | GitHub Container Registry (GHCR) |
| Deployment | AWS EC2 |
| Deployment Runner | GitHub Actions self-hosted runner |

## Project Structure

```text
hospital-management-api/
|-- accounts/
|-- patients/
|-- doctors/
|-- appointments/
|-- medical_records/
|-- prescriptions/
|-- audit_logs/
|-- common/
|   |-- exceptions.py
|   |-- pagination.py
|   |-- permissions.py
|   |-- validators.py
|   |-- views.py
|   |-- tests.py
|-- config/
|   |-- settings.py
|   |-- urls.py
|   |-- asgi.py
|   |-- wsgi.py
|-- docker/
|   |-- nginx/
|       |-- default.conf
|-- tests/
|   |-- conftest.py
|-- .github/
|   |-- workflows/
|       |-- ci.yml
|       |-- deploy.yml
|-- Dockerfile
|-- docker-compose.yml
|-- docker-compose.prod.yml
|-- entrypoint.sh
|-- requirements.txt
|-- pytest.ini
|-- .dockerignore
|-- .env.example
|-- README.md
```

## API Endpoints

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
| Health Check | `/api/health/` |

### Authentication Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/accounts/register/` | Register a user |
| POST | `/api/auth/token/` | Obtain JWT access and refresh tokens |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| GET | `/api/accounts/me/` | Retrieve current user profile |
| PATCH | `/api/accounts/me/` | Update current user profile |

### API Documentation

| Resource | Endpoint |
|---|---|
| Swagger UI | `/api/docs/` |
| ReDoc | `/api/redoc/` |
| OpenAPI Schema | `/api/schema/` |
| Django Admin | `/admin/` |

### Health Check

```http
GET /api/health/
```

Healthy response:

```json
{
  "status": "healthy",
  "database": "available"
}
```

The endpoint checks database connectivity and returns an unhealthy response with HTTP 503 if the database is unavailable.

## Authentication

The API uses JWT authentication through `djangorestframework-simplejwt`.

### 1. Register a User

```http
POST /api/accounts/register/
Content-Type: application/json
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

Database transactions and row-level locking are used during appointment creation to help protect concurrent booking operations.

## Local Development Setup

### Prerequisites

- Python 3.13
- Docker Desktop
- Docker Compose
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/MKdir75/hospital-management-api.git
cd hospital-management-api
```

### 2. Create Environment File

Windows PowerShell:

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

### 4. Build and Start Containers

```bash
docker compose build
docker compose up -d
```

Check container status:

```bash
docker compose ps
```

The local Compose configuration starts:

- PostgreSQL 16
- Django application served by Gunicorn

### 5. Run Database Migrations

```bash
docker compose exec web python manage.py migrate
```

### 6. Create Django Superuser

```bash
docker compose exec web python manage.py createsuperuser
```

### 7. Access the Application

The local application is exposed on port `8002`.

| Resource | Local URL |
|---|---|
| API | http://localhost:8002/ |
| Health Check | http://localhost:8002/api/health/ |
| Swagger UI | http://localhost:8002/api/docs/ |
| ReDoc | http://localhost:8002/api/redoc/ |
| Django Admin | http://localhost:8002/admin/ |

## Running Tests

The project uses pytest and pytest-django.

Run the complete test suite inside Docker:

```bash
docker compose run --rm --no-deps web pytest -v
```

Run tests for an individual application:

```bash
docker compose run --rm --no-deps web pytest accounts/tests.py -v
```

Run Django system checks:

```bash
docker compose exec web python manage.py check
```

### Latest Recorded Test Results

```text
51 passed
1 warning
```

The recorded full test run completed successfully inside Docker using PostgreSQL.

Test coverage includes:

- Accounts
- Patients
- Doctors
- Appointments
- Medical Records
- Prescriptions
- Audit Logs
- Common utilities and health checks

## Docker Architecture

The project uses separate Docker Compose configurations for local development and production.

### Local Development

Configuration:

```text
docker-compose.yml
```

Services:

- `db`: PostgreSQL 16
- `web`: Django application with Gunicorn

The local application is exposed on host port `8002`.

### Production

Configuration:

```text
docker-compose.prod.yml
```

Services:

- `db`: PostgreSQL 16
- `web`: Django application using the published GHCR image
- `nginx`: Nginx reverse proxy

Production uses Docker named volumes for PostgreSQL data, static files, and media files.

The production Nginx service exposes host port `8002` and forwards requests to the internal Django application.

The application uses an internal Docker network for communication between services.

## Continuous Integration

The CI workflow is located at:

```text
.github/workflows/ci.yml
```

Configured triggers:

- Push to `main` or `develop`
- Pull requests targeting `main` or `develop`
- Manual workflow dispatch

The workflow uses:

- GitHub-hosted Ubuntu runner
- Python 3.13
- PostgreSQL 16 service container

Its intended process is:

1. Check out the repository.
2. Set up Python.
3. Install dependencies.
4. Run Django system checks.
5. Execute automated tests.

## Continuous Deployment

The deployment workflow is located at:

```text
.github/workflows/deploy.yml
```

### Deployment Trigger

The workflow uses manual `workflow_dispatch` with a boolean input:

```yaml
deploy:
  description: "Deploy to EC2 after publishing image"
  default: false
```

- `deploy=false`: Build and publish the Docker image to GHCR.
- `deploy=true`: Build and publish the image, then deploy it to AWS EC2 using the self-hosted runner.

### Build and Publish

GitHub Actions uses a GitHub-hosted Ubuntu runner to:

1. Check out the repository.
2. Set up Docker Buildx.
3. Authenticate with GitHub Container Registry.
4. Build the Docker image.
5. Publish the image.

Published image:

```text
ghcr.io/mkdir75/hospital-management-api:latest
```

### EC2 Deployment

The deployment job runs on a self-hosted Linux x64 runner with the `hospital-api` label.

The deployment process:

1. Changes to the EC2 application directory.
2. Pulls the latest `main` branch code.
3. Authenticates with GHCR.
4. Pulls the published Docker image.
5. Starts production services using Docker Compose without building images on EC2.
6. Runs database migrations.
7. Displays the running container status.

Expected EC2 application directory:

```text
/home/ubuntu/hospital-management-api
```

Production Compose file:

```text
docker-compose.prod.yml
```

The deployment requires:

- AWS EC2 Ubuntu instance
- Docker Engine and Docker Compose
- Configured self-hosted GitHub Actions runner
- Runner labels: `self-hosted`, `linux`, `x64`, `hospital-api`
- GHCR access
- Production `.env` file
- Production Docker Compose configuration

### Production Port Configuration

The Hospital Management API uses:

```text
EC2 host port 8002 -> Nginx port 80
Nginx -> Django/Gunicorn port 8000
```

The separate port configuration allows the Hospital API to coexist with other applications on the same EC2 host, provided their ports and resources are managed appropriately.

## Nginx Configuration

The Nginx configuration is located at:

```text
docker/nginx/default.conf
```

It provides:

- Reverse proxy to the Django application
- Static file serving
- Media file serving
- Request body size configuration
- Security response headers
- Proxy timeout configuration

The current production configuration exposes HTTP. HTTPS/TLS should be configured before using the application for real production traffic.

## Environment Variables

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | Django debug mode |
| `ALLOWED_HOSTS` | Allowed hostnames |
| `DB_NAME` | PostgreSQL database name |
| `DB_USER` | PostgreSQL username |
| `DB_PASSWORD` | PostgreSQL password |
| `DB_HOST` | Database hostname |
| `DB_PORT` | PostgreSQL port |
| `TIME_ZONE` | Application timezone |

## Security Considerations

- Keep secret keys and database credentials outside source control.
- Use unique production credentials.
- Set `DEBUG=False` in production.
- Configure appropriate production `ALLOWED_HOSTS`.
- Use HTTPS/TLS for production traffic.
- Apply role-based access restrictions to sensitive hospital data.
- Avoid using real patient information in development and testing.
- Back up PostgreSQL data regularly.
- Restrict access to production environment variables and deployment credentials.

## Current Project Status

The latest recorded local verification includes:

- Database migrations applied
- Django system check successful
- Docker-based application environment configured
- Health endpoint returning a healthy response
- 51 automated tests passing in the recorded full test run
- GHCR-based Docker image publishing configured
- Manual GitHub Actions deployment workflow configured
- AWS EC2 deployment completed successfully in a previous workflow run

## License

No license has been specified for this repository yet.