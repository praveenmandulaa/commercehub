# CommerceHub — Phase 1
Local learning project: Django 5.2 LTS, DRF, PostgreSQL 16, Docker Compose, pytest and OpenAPI. Python 3.12 container. Dependencies use bounded ranges, not a resolved lockfile.

## Modules
- `config/settings`: shared, development, testing and production settings. Production settings are a guardrail only, not a deployable production configuration.
- `apps/accounts`: custom AbstractUser with unique email, username login, Django password hashing, admin customization and initial migration. Email uniqueness is case-sensitive; registration/JWT are Phase 2.
- `apps/core`: public liveness and database readiness APIs, request-ID middleware and response serializer.
- `tests`: ten foundation tests, including PostgreSQL uniqueness, password hashing, readiness failure and OpenAPI.

## Architecture
Browser -> Django/DRF -> Django ORM -> PostgreSQL. Swagger and Django admin are served by Django. No frontend, Redis, Celery or payments yet.

## Start
See [Windows setup](docs/SETUP_GUIDE.md). Copy `.env.example` to `.env`, then `docker compose up -d --build`. Migrations run before the local development server starts.

## APIs
| Path | Purpose |
|---|---|
| /api/live/ | Process liveness |
| /api/ready/ | Database connectivity; 503 on database error |
| /api/health/ | Alias of readiness |
| /api/schema/ | OpenAPI |
| /api/docs/ | Swagger UI |
| /api/redoc/ | ReDoc |
| /admin/ | Django admin |

## Learning
AbstractUser extends Django authentication without replacing its password machinery. AUTH_USER_MODEL must be set before the first migration. The ORM maps models to tables; migrations track schema changes. DRF serializers describe response contracts; decorators select HTTP methods and permissions. Middleware wraps requests and responses. Session authentication is available; future customer endpoints will require explicit authorization. Admin uses Django staff permissions. Health checks separate process and database availability. Pytest uses a separate test database created by Django; never run tests against a production server.

## Verification
Source syntax and YAML/ZIP structure checked during packaging. Runtime tests, migration drift and Docker build must be verified locally: the packaging environment lacks Django and Docker and cannot download dependencies. Swagger/ReDoc assets use CDN access. Development server and default secrets are local-only.
