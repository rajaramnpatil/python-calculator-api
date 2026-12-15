# FastAPI Calculation Management API — SQLAlchemy, Polymorphism and PostgreSQL

## 1. Project Overview

This project was developed as part of the Module 11 assignment for the MS in Computer Science program at NJIT.

The objective of this assignment is to implement a Calculation model using SQLAlchemy, validate calculation data using Pydantic schemas and implement the Factory Design Pattern to support different calculation operations.

This project extends the secure user management application developed in Module 10 by introducing calculation management, polymorphic relationships, database constraints, calculation business logic and comprehensive automated testing.

The project also demonstrates Docker containerization, vulnerability scanning and automated CI/CD deployment using GitHub Actions and Docker Hub.

## 2. Repository Links

- GitHub: https://github.com/rajaramnpatil/python-calculator-polymorphic
- Docker Hub: https://hub.docker.com/r/rajaramnpatil/python-orm-calculation
- Successful CI/CD execution: https://github.com/rajaramnpatil/python-calculator-polymorphic/actions/runs/49456691867

## 3. Project Achievements

| Metric | Result |
|---|---|
| Total automated tests | 524 |
| New tests added in Module 11 | 208 |
| Real PostgreSQL integration tests | 49 |
| Failed tests | 0 |
| Statement coverage | 100% |
| Branch coverage | 100% |
| Module 11 implementation features | 7 |
| GitHub Actions jobs | All successful |
| Docker Hub deployment | Successful |
| Published Docker image verification | Successful |
| Supported Docker architectures | AMD64 and ARM64 |

## 4. Project Features

### Calculation Management

- SQLAlchemy ORM-based Calculation model.
- Support for addition, subtraction, multiplication and division.
- Automatic calculation result computation.
- Calculation result storage in PostgreSQL.
- Automatic calculation creation timestamps.
- User ownership through a foreign key.
- Bidirectional User and Calculation relationships.
- SQLAlchemy polymorphic inheritance.
- Single Table Inheritance.
- Factory Design Pattern.
- Dedicated calculation business logic.
- Transaction management and rollback.

### Calculation Validation

- Pydantic CalculationCreate and CalculationRead schemas.
- Numeric operand validation.
- Calculation type validation and normalization.
- Support for the `sub` operation alias.
- Division-by-zero prevention.
- Rejection of boolean and invalid numeric inputs.
- Rejection of infinite and NaN values.
- Detection of non-finite calculation results.
- Protection against unexpected input fields.
- Database-level check constraints.
- Output serialization without sensitive user information.

### User Management and Security

The following functionality from Module 10 is retained:

- SQLAlchemy ORM-based User model.
- Unique username and email constraints.
- Automatic user creation timestamps.
- User registration and credential verification.
- Secure password hashing using bcrypt.
- bcrypt cost factor of 12.
- Password length and UTF-8 byte-length validation.
- Email format validation.
- Username validation and normalization.
- Duplicate username and email handling.
- Protection against exposing passwords and password hashes in API responses.

### Database Management

- PostgreSQL relational database.
- SQLAlchemy database engine and session management.
- Database connection pooling.
- Database connection health checks.
- Automatic database table initialization.
- Database connection retry mechanism using Tenacity.
- Transaction management and rollback.
- Persistent PostgreSQL storage using Docker volumes.
- Environment-based database configuration.
- Protection of sensitive database parameters in SQLAlchemy logs.

### Automated Testing

- Unit testing using pytest.
- Integration testing using real PostgreSQL.
- Calculation model and relationship testing.
- Polymorphic model testing.
- Factory pattern testing.
- Pydantic schema validation testing.
- Calculation business logic testing.
- Database constraint testing.
- Transaction rollback and recovery testing.
- Test data generation using Faker.
- Reusable PostgreSQL test fixtures.
- Automated statement and branch coverage enforcement.
- HTML and XML coverage reports.

### Containerization and CI/CD

- Dockerized FastAPI application.
- Docker Compose configuration.
- Non-root application container.
- Container health checks.
- Automated GitHub Actions testing.
- Trivy vulnerability scanning.
- Automated Docker Hub publishing.
- AMD64 and ARM64 image builds.
- Docker registry build caching.
- Image tagging using latest and Git commit SHA.

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.14 | Application development |
| FastAPI | REST API framework |
| Uvicorn | ASGI application server |
| SQLAlchemy | Object-Relational Mapping |
| PostgreSQL 17 | Relational database |
| psycopg2 | PostgreSQL connectivity |
| Pydantic | Data validation and serialization |
| Pydantic Settings | Application configuration |
| bcrypt | Password hashing and verification |
| Tenacity | Database connection retry mechanism |
| pytest | Automated testing |
| pytest-cov | Code coverage |
| Faker | Test data generation |
| httpx2 | HTTP client support for application testing |
| Docker | Application containerization |
| Docker Compose | Multi-container management |
| Git | Source code version control |
| GitHub Actions | CI/CD automation |
| Trivy | Container vulnerability scanning |
| Docker Buildx | Multi-architecture image builds |
| Docker Hub | Container image registry |

## 6. Application Architecture

The application follows a modular architecture that separates data validation, business logic, calculation operations, object creation and database persistence.

### Calculation Management Architecture

```mermaid
flowchart TD
    A[CalculationCreate Schema] --> B[Calculation Service]
    B --> C[Validate User]
    C --> D[CalculationFactory]
    D --> E[Calculator Operations]
    D --> F[Add]
    D --> G[Subtract]
    D --> H[Multiply]
    D --> I[Divide]
    F --> J[SQLAlchemy Calculation Model]
    G --> J
    H --> J
    I --> J
    J --> K[PostgreSQL Database]
    K --> L[CalculationRead Schema]
```

The Calculation Service validates the user, delegates calculation creation to the factory and manages database transactions.

The factory uses the existing calculator operations to compute the result and creates the appropriate polymorphic SQLAlchemy model.

The CalculationRead schema converts stored calculation objects into validated response data.

Calculation management is currently implemented at the model, schema and service layers. Calculation API endpoints will be introduced in Module 12.

### User Management Architecture

```text
Client / Swagger UI
         |
         v
     FastAPI API
         |
         v
    Pydantic Schemas
         |
         v
   User Business Logic
         |
         +---- bcrypt Password Security
         |
         v
     SQLAlchemy ORM
         |
         v
      PostgreSQL
```

## 7. Project Structure

```text
python-calculator-polymorphic/
├── .github/
│   └── workflows/
│       └── test.yml
├── app/
│   ├── auth/
│   │   ├── __init__.py
│   │   └── dependencies.py
│   ├── factories/
│   │   ├── __init__.py
│   │   └── calculation.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── calculation.py
│   │   └── user.py
│   ├── operations/
│   │   └── __init__.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── calculation.py
│   │   └── user.py
│   ├── services/
│   │   ├── __init__.py
│   │   └── calculation.py
│   ├── __init__.py
│   ├── config.py
│   ├── database.py
│   └── database_init.py
├── tests/
│   ├── integration/
│   │   ├── __init__.py
│   │   ├── test_calculation_postgres.py
│   │   ├── test_database.py
│   │   ├── test_dependencies.py
│   │   ├── test_postgres.py
│   │   ├── test_schema_base.py
│   │   ├── test_user.py
│   │   └── test_user_auth.py
│   ├── unit/
│   │   ├── __init__.py
│   │   ├── test_calculator.py
│   │   ├── test_calculation_model.py
│   │   ├── test_calculation_relationship.py
│   │   ├── test_calculation_schemas.py
│   │   ├── test_calculation_polymorphism.py
│   │   ├── test_calculation_factory.py
│   │   └── test_calculation_service.py
│   ├── __init__.py
│   └── conftest.py
├── .dockerignore
├── .env.sample
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── LICENSE
├── main.py
├── pytest.ini
├── README.md
└── requirements.txt
```

## 8. SQLAlchemy Models

### User Model

The User model represents the users table in PostgreSQL.

| Column | Data Type | Constraints |
|---|---|---|
| id | Integer | Primary key |
| username | String(50) | Unique, not null |
| email | String(255) | Unique, not null |
| password_hash | String(255) | Not null |
| created_at | DateTime | Not null, automatically generated |

Passwords are never stored as plain text.

### Calculation Model

The Calculation model represents the calculations table in PostgreSQL.

| Column | Data Type | Constraints |
|---|---|---|
| id | Integer | Primary key |
| user_id | Integer | Foreign key, indexed, not null |
| a | Float | Not null |
| b | Float | Not null |
| type | String(20) | Not null |
| result | Float | Not null |
| created_at | DateTime | Not null, automatically generated |

The calculation result is computed when the calculation is created and stored in the database. This avoids repeating the same calculation when retrieving historical records.

### Database Constraints

The Calculation model includes the following database constraints:

| Constraint | Purpose |
|---|---|
| calculations_pkey | Ensures a unique calculation ID |
| calculations_user_id_fkey | Ensures the referenced user exists |
| ck_calculation_valid_type | Restricts supported calculation types |
| ck_calculation_nonzero_divisor | Prevents division by zero |
| ix_calculations_user_id | Indexes user ownership lookups |

The application uses SQLAlchemy ORM for model definition and database persistence.

## 9. User and Calculation Relationships

The application implements a bidirectional one-to-many relationship between User and Calculation.

- One user can have multiple calculations.
- Each calculation belongs to one user.
- The user_id column references users.id.
- The foreign key prevents calculations from referencing nonexistent users.

```mermaid
erDiagram
    USERS ||--o{ CALCULATIONS : owns

    USERS {
        int id PK
        string username UK
        string email UK
        string password_hash
        datetime created_at
    }

    CALCULATIONS {
        int id PK
        int user_id FK
        float a
        float b
        string type
        float result
        datetime created_at
    }
```

SQLAlchemy relationships allow navigation in both directions using `user.calculations` and `calculation.user`.

## 10. SQLAlchemy Polymorphism

The project implements Single Table Inheritance using SQLAlchemy.

All calculation types are stored in a single calculations table. The type column identifies the specific calculation subclass.

```mermaid
classDiagram
    Calculation <|-- Add
    Calculation <|-- Subtract
    Calculation <|-- Multiply
    Calculation <|-- Divide

    class Calculation {
        id
        user_id
        a
        b
        type
        result
        created_at
    }
```

| Model | Polymorphic Identity |
|---|---|
| Add | add |
| Subtract | subtract |
| Multiply | multiply |
| Divide | divide |

The Calculation class is configured as a polymorphic abstract base model.

When SQLAlchemy retrieves calculation records, it automatically creates objects of the appropriate subclass based on the stored calculation type.

This approach reduces unnecessary database tables and makes the application easier to extend.

## 11. Factory Design Pattern

The CalculationFactory is responsible for creating the correct calculation object based on validated input.

The factory:

1. Receives a validated CalculationCreate object.
2. Computes the result using the existing calculator operations.
3. Selects the appropriate SQLAlchemy subclass.
4. Creates the calculation object with its user ID, operands and result.
5. Returns the calculation object to the service layer.

Example:

```python
from app.factories import CalculationFactory
from app.schemas import CalculationCreate

data = CalculationCreate(
    a=10,
    b=5,
    type="multiply"
)

calculation = CalculationFactory.create(
    data=data,
    user_id=1
)

print(type(calculation).__name__)
print(calculation.result)
```

Expected output:

```text
Multiply
50.0
```

The factory creates an in-memory calculation object. Database persistence is handled separately by the Calculation Service.

This separation makes the factory easier to test and allows additional calculation types to be introduced with fewer changes to the existing application.

## 12. Pydantic Schemas

The application uses separate schemas for incoming data and outgoing responses.

### CalculationCreate

Used to validate calculation input.

| Field | Data Type | Description |
|---|---|---|
| a | float | First operand |
| b | float | Second operand |
| type | str | Calculation operation |

Example input:

```json
{
    "a": 10,
    "b": 5,
    "type": "divide"
}
```

Supported operation types:

| Operation | Accepted Value |
|---|---|
| Addition | add |
| Subtraction | subtract or sub |
| Multiplication | multiply |
| Division | divide |

Operation names are normalized to lowercase, and surrounding whitespace is removed.

Validation prevents:

- Unsupported calculation types.
- Invalid operand types.
- Boolean operands.
- Missing required fields.
- Unexpected input fields.
- Infinite and NaN operands.
- Division by zero.

### CalculationRead

Used to serialize calculation records.

| Field | Data Type |
|---|---|
| id | int |
| user_id | int |
| a | float |
| b | float |
| type | str |
| result | float |
| created_at | datetime |

Example serialized calculation:

```json
{
    "id": 1,
    "user_id": 1,
    "a": 10.0,
    "b": 5.0,
    "type": "divide",
    "result": 2.0,
    "created_at": "2026-12-14T12:00:00Z"
}
```

This is an example of serialized data, not a Calculation API endpoint response.

Sensitive user information, including passwords and password hashes, is excluded.

### Existing User Schemas

The following schemas from Module 10 are retained:

| Schema | Purpose |
|---|---|
| UserCreate | User registration and input validation |
| UserRead | Safe user information serialization |
| UserLogin | User credential verification |

All schemas inherit the common BaseSchema configuration.

## 13. Calculation Business Logic

The Calculation Service is implemented in:

```text
app/services/calculation.py
```

The `create_calculation()` function:

1. Verifies that the user exists.
2. Delegates object creation to CalculationFactory.
3. Adds the calculation to the database session.
4. Flushes and refreshes the calculation object.
5. Commits the transaction.
6. Returns the persisted calculation.

The service rolls back the transaction when a database or calculation validation error occurs.

A custom UserNotFoundError is raised when the referenced user does not exist.

This approach separates database transaction management from calculation logic and model creation.

The service expects a validated CalculationCreate object and a trusted user ID. Request-level authorization will be implemented with Calculation API endpoints in Module 12.

## 14. Calculator Operations

The existing reusable calculator operations from Module 10 are retained and integrated with the CalculationFactory.

| Operation | Example | Result |
|---|---|---|
| Addition | 10 + 5 | 15 |
| Subtraction | 10 - 5 | 5 |
| Multiplication | 10 × 5 | 50 |
| Division | 10 ÷ 5 | 2 |

The operations module includes:

- Operation registry.
- Numeric operand validation.
- Unsupported operation handling.
- Division-by-zero handling.
- Non-finite result validation.
- Custom calculation exceptions.

Reusing the existing operations avoids duplicating calculation logic.

## 15. Password Security

The application retains bcrypt-based password hashing and verification from Module 10.

- Passwords are hashed before database storage.
- bcrypt generates a salt for password hashing.
- The hashing cost factor is 12.
- Passwords exceeding bcrypt's 72-byte limit are rejected.
- Password hashes are excluded from API responses.
- Incorrect passwords are rejected.
- Invalid or malformed password hashes are handled safely.

Token-based authentication, request-level authorization and rate limiting are outside the current assignment scope.

## 16. Prerequisites

Install the following tools before running the project locally:

- Python 3.14
- Git
- Docker
- Docker Compose

Python is required for running automated tests locally. Docker can run the application without installing Python dependencies directly on the host.

## 17. Local Setup

Clone the repository:

```bash
git clone https://github.com/rajaramnpatil/python-calculator-polymorphic.git
cd python-calculator-polymorphic
```

Create a Python virtual environment:

```bash
python3.14 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
```

Verify installed dependencies:

```bash
python -m pip check
```

## 18. Environment Configuration

Create the local environment configuration:

```bash
cp .env.sample .env
```

Update the .env file with the required configuration.

```dotenv
APP_NAME="FastAPI Calculation Management API"
APP_ENV=development
DEBUG=false
LOG_LEVEL=INFO

DB_HOST=localhost
DB_PORT=5433
DB_NAME=FastAPI_db
DB_USER=postgres
DB_PASSWORD=replace_with_your_password

WEB_PORT=8000
POSTGRES_HOST_PORT=5433
```

Replace the example password with a suitable database password.

When reusing an existing PostgreSQL database, use its existing credentials.

The .env file is excluded from Git to protect sensitive configuration.

Inside Docker Compose, the application connects to PostgreSQL using the service name db and internal port 5432.

The host uses port 5433 to connect to PostgreSQL.

## 19. Running with Docker Compose

For a fresh local environment, build and start the application and PostgreSQL containers:

```bash
docker compose up -d --build --wait
```

Verify container status:

```bash
docker compose ps
```

View application logs:

```bash
docker compose logs web
```

View PostgreSQL logs:

```bash
docker compose logs db
```

Access the application:

- Application: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health: http://localhost:8000/health
- Readiness: http://localhost:8000/ready

Stop the containers created by this Compose project:

```bash
docker compose down
```

PostgreSQL data is preserved in a named Docker volume.

### Reusing an Existing PostgreSQL Database

During Module 11 development, the existing Module 10 PostgreSQL container and persistent volume were reused.

If the Module 10 PostgreSQL container is already running, do not start another Compose stack with conflicting container names or ports.

Verify the existing database container:

```bash
docker ps
```

Initialize any missing database tables:

```bash
python -c "from app.database_init import initialize_database; initialize_database()"
```

SQLAlchemy creates missing tables without dropping existing tables. This initialization process is not a replacement for database migrations when modifying an existing table structure.

Do not remove the existing PostgreSQL volume when reusing the database.

## 20. Running FastAPI Locally

Start PostgreSQL if an existing database container is not already running:

```bash
docker compose up -d --wait db
```

Ensure port 8000 is available before starting FastAPI.

Activate the Python virtual environment:

```bash
source venv/bin/activate
```

Start the application:

```bash
python -m uvicorn main:app --reload
```

Open http://localhost:8000/docs to access the interactive API documentation.

## 21. Existing API Endpoints

The following API endpoints from Module 10 are retained.

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application information |
| GET | /health | Application health check |
| GET | /ready | Database readiness check |
| POST | /users | Register a new user |
| POST | /auth/verify | Verify user credentials |
| GET | /docs | Swagger API documentation |
| GET | /redoc | ReDoc API documentation |
| GET | /openapi.json | OpenAPI specification |

### Register a User

```bash
curl -i -X POST http://localhost:8000/users \
    -H "Content-Type: application/json" \
    -d '{
        "username": "test_user",
        "email": "test@example.com",
        "password": "TestPassword@123"
    }'
```

Expected HTTP status: 201 Created.

Use unique usernames and email addresses when repeating this example.

### Verify User Credentials

```bash
curl -i -X POST http://localhost:8000/auth/verify \
    -H "Content-Type: application/json" \
    -d '{
        "username": "test_user",
        "password": "TestPassword@123"
    }'
```

Expected HTTP status: 200 OK.

### API Error Handling

| Scenario | HTTP Status |
|---|---|
| Successful registration | 201 Created |
| Successful credential verification | 200 OK |
| Invalid credentials | 401 Unauthorized |
| Duplicate username | 409 Conflict |
| Duplicate email | 409 Conflict |
| Invalid email | 422 Unprocessable Entity |
| Invalid password length | 422 Unprocessable Entity |
| Unexpected database error | 500 Internal Server Error |
| Database unavailable | 503 Service Unavailable |

Calculation BREAD endpoints are intentionally excluded from Module 11 and will be implemented in Module 12.

## 22. PostgreSQL Database Verification

Connect to PostgreSQL:

```bash
docker exec -it postgres_db \
    psql -U postgres -d FastAPI_db
```

List database tables:

```sql
\dt
```

Expected tables:

```text
users
calculations
```

Inspect the Calculation table:

```sql
\d calculations
```

View existing users without exposing password hashes:

```sql
SELECT id, username, email, created_at
FROM users;
```

View stored calculations:

```sql
SELECT id, user_id, a, b, type, result, created_at
FROM calculations;
```

Verify record counts:

```sql
SELECT COUNT(*) FROM users;
SELECT COUNT(*) FROM calculations;
```

Exit PostgreSQL:

```sql
\q
```

### Database Isolation Results

The existing database record counts were verified before testing, after regression testing and after published image deployment.

| Table | Before Testing | After Testing | After Deployment |
|---|---|---|---|
| users | 1 | 1 | 1 |
| calculations | 0 | 0 | 0 |

The record counts remained unchanged, and no unwanted test records remained in the calculations table.

## 23. Automated Testing

The project includes unit tests, integration tests and real PostgreSQL integration tests.

### Test Preparation

Activate the virtual environment:

```bash
source venv/bin/activate
```

Ensure PostgreSQL is running. For a fresh environment:

```bash
docker compose up -d --wait db
```

Initialize the database:

```bash
python -c "from app.database_init import initialize_database; initialize_database()"
```

### Run All Automated Tests

```bash
python -m pytest
```

The centralized pytest configuration automatically enables:

- Statement coverage.
- Branch coverage.
- Missing statement reporting.
- HTML coverage reporting.
- XML coverage reporting.
- Mandatory 100% coverage threshold.

### Run Unit Tests

```bash
python -m pytest tests/unit/ -v --no-cov
```

### Run Integration Tests

```bash
python -m pytest tests/integration/ -v --no-cov
```

### Run Tests Without Real PostgreSQL Integration Tests

```bash
python -m pytest -m "not postgres" --no-cov
```

### Run Real PostgreSQL Integration Tests

```bash
python -m pytest -m postgres --no-cov
```

Expected result:

```text
49 passed, 475 deselected
```

### Run Calculation PostgreSQL Integration Tests

```bash
python -m pytest \
    tests/integration/test_calculation_postgres.py \
    -v --no-cov
```

Expected result:

```text
27 passed
```

### Run Calculation Factory Tests

```bash
python -m pytest \
    tests/unit/test_calculation_factory.py \
    -v --no-cov
```

### Run Calculation Schema Tests

```bash
python -m pytest \
    tests/unit/test_calculation_schemas.py \
    -v --no-cov
```

### Run Calculation Service Tests

```bash
python -m pytest \
    tests/unit/test_calculation_service.py \
    -v --no-cov
```

The `--no-cov` option is used for selected test runs because individual test groups are not expected to cover the entire application.

The complete test suite must be executed to verify the mandatory 100% coverage threshold.

## 24. PostgreSQL Integration Testing

The PostgreSQL integration tests verify actual database behavior instead of relying only on mocked database operations.

The tests cover:

- Calculation table existence.
- Persistence of all four calculation types.
- Correct calculation results.
- Polymorphic object retrieval.
- Bidirectional User and Calculation relationships.
- Multiple calculations belonging to one user.
- Calculation ownership across multiple users.
- Unknown user handling.
- Foreign key enforcement.
- Invalid calculation type constraints.
- Division-by-zero constraints.
- Required field constraints.
- Transaction rollback.
- Database session recovery.
- Calculation overflow recovery.
- Preservation of previously committed calculations within the test transaction.
- Pydantic serialization of stored calculations.

Reusable PostgreSQL fixtures are defined in tests/conftest.py.

The fixtures use database transactions and savepoints to isolate test data. The outer transaction is rolled back after each test.

Limited direct SQL statements are used in integration tests to verify database-level constraints independently of application validation.

These tests must only be executed against a local development or testing database, never a production database.

## 25. Test Results and Code Coverage

The complete automated test suite passed successfully in the local development environment, and all GitHub Actions jobs completed successfully.

| Metric | Result |
|---|---|
| Total automated tests | 524 |
| Passed tests | 524 |
| Failed tests | 0 |
| New Module 11 tests | 208 |
| PostgreSQL integration tests | 49 |
| New Calculation PostgreSQL tests | 27 |
| Executable statements | 402 |
| Missed statements | 0 |
| Branch paths | 58 |
| Partially covered branches | 0 |
| Statement coverage | 100% |
| Branch coverage | 100% |
| Required coverage threshold | 100% |
| Local regression execution time | 16.96 seconds |

Coverage reports are generated in:

```text
htmlcov/index.html
coverage.xml
```

## 26. Docker Containerization

The application reuses the Dockerfile and Docker Compose configuration developed in Module 10.

The Dockerfile includes:

- Python 3.14 slim Bookworm base image.
- Operating system package updates.
- Python dependency installation.
- Dependency consistency verification.
- Removal of pip from the runtime environment.
- Non-root application execution.
- Application health checks.
- Environment-based configuration.

Docker Compose manages the FastAPI and PostgreSQL services using a shared Docker network.

PostgreSQL uses a persistent named volume to preserve database records across container restarts.

During Module 11 development, the existing PostgreSQL container, network and persistent volume from Module 10 were reused successfully.

## 27. Container Security Scanning

Trivy is used to identify vulnerabilities in Docker images.

The security scanning policy includes:

- HIGH severity vulnerabilities.
- CRITICAL severity vulnerabilities.
- Failure of the security job when matching vulnerabilities with available fixes are detected.

The Module 11 GitHub Actions security job completed successfully.

Security improvements implemented during Module 10 were retained, including operating system package updates, dependency consistency verification, removal of pip from the runtime environment and non-root application execution.

The current scanning policy excludes vulnerabilities without available fixes. A successful scan does not mean that an image is completely free from all vulnerabilities.

The CI security job scans a locally built image before the deployment job publishes the multi-architecture images.

## 28. GitHub Actions CI/CD Pipeline

The automated CI/CD workflow is defined in:

```text
.github/workflows/test.yml
```

The Module 11 pipeline extends the workflow developed in Module 10.

```mermaid
flowchart TD
    A[GitHub Push] --> B[Test Job]
    B --> C{All Tests Pass?}
    C -->|Yes| D[Security Job]
    C -->|No| E[Pipeline Fails]
    D --> F{Security Policy Passes?}
    F -->|Yes| G[Deploy Job - Main Branch]
    F -->|No| E
    G --> H[Docker Hub]
```

### Job 1 — Test

- Configure Python.
- Start a PostgreSQL service container.
- Install application dependencies.
- Verify dependency consistency.
- Initialize the PostgreSQL database.
- Execute user and calculation tests.
- Enforce 100% code coverage.
- Upload test and coverage reports.

### Job 2 — Security

- Build the Docker image.
- Execute Trivy vulnerability scanning.
- Fail the pipeline when vulnerabilities matching the configured security policy are detected.

### Job 3 — Deploy

- Execute after the preceding jobs succeed and the main branch condition is satisfied.
- Configure QEMU and Docker Buildx.
- Authenticate with Docker Hub.
- Build AMD64 and ARM64 images.
- Publish the images to Docker Hub.
- Tag images using latest and Git commit SHA.
- Maintain registry build caching.

Docker Hub authentication uses GitHub repository secrets:

```text
DOCKERHUB_USERNAME
DOCKERHUB_TOKEN
```

No Docker Hub credentials are stored in the source code.

### Successful CI/CD Results

| Job | Result | Duration |
|---|---|---|
| Test | Successful | 1 minute |
| Security | Successful | 50 seconds |
| Deploy | Successful | 36 seconds |

All three GitHub Actions jobs completed successfully for implementation merge commit `dd4514d`.

Workflow execution:

https://github.com/rajaramnpatil/python-calculator-polymorphic/actions/runs/49456691867

## 29. Docker Hub Deployment

Docker Hub repository:

https://hub.docker.com/r/rajaramnpatil/python-orm-calculation

Download the published application image:

```bash
docker pull rajaramnpatil/python-orm-calculation:latest
```

Inspect supported image architectures:

```bash
docker buildx imagetools inspect \
    rajaramnpatil/python-orm-calculation:latest
```

The published image supports:

- linux/amd64
- linux/arm64

The latest tag identifies the most recently published image. The Git commit SHA tag provides source code version traceability.

### Verified Implementation Image

| Property | Value |
|---|---|
| Repository | rajaramnpatil/python-orm-calculation |
| Tag | latest |
| Image ID | 1a1723e5b7d0 |
| Local disk usage | 681 MB |
| Content size | 150 MB |
| Supported architectures | AMD64 and ARM64 |

Verified image index digest:

```text
sha256:1a1723e5b7d0337a2bf451c2a40e78ebcb445f56a488fb730b98f25a91355199
```

These values represent the image verified after the final implementation merge. The latest tag and digest may change after subsequent deployments.

## 30. Running the Published Docker Hub Image

The published application requires a running PostgreSQL database.

For a fresh environment, start the PostgreSQL service:

```bash
docker compose up -d --wait db
```

If an existing PostgreSQL container is already running, reuse it instead of creating another database container.

Ensure port 8000 is available before starting the published application.

Download the published image:

```bash
docker pull rajaramnpatil/python-orm-calculation:latest
```

Identify the PostgreSQL container network:

```bash
docker inspect postgres_db \
    --format '{{range $name, $config := .NetworkSettings.Networks}}{{println $name}}{{end}}'
```

During development, the existing Module 10 Docker network was:

```text
python-orm_app_network
```

Run the published image:

```bash
docker run -d \
    --name fastapi_calculation_published \
    --network python-orm_app_network \
    --env-file .env \
    -e APP_NAME="FastAPI Calculation Management API" \
    -e DB_HOST=postgres_db \
    -e DB_PORT=5432 \
    -p 127.0.0.1:8000:8000 \
    rajaramnpatil/python-orm-calculation:latest
```

Replace `python-orm_app_network` with the actual PostgreSQL Docker network name when using a different environment.

Verify container status:

```bash
docker ps
```

Verify application startup:

```bash
docker logs fastapi_calculation_published
```

Verify container health:

```bash
docker inspect fastapi_calculation_published \
    --format '{{.State.Health.Status}}'
```

Expected result:

```text
healthy
```

Verify application health and database readiness:

```bash
curl -fsS http://localhost:8000/health
curl -fsS http://localhost:8000/ready
```

Expected responses:

```json
{"status":"healthy"}
```

```json
{"status":"ready"}
```

Verify OpenAPI availability:

```bash
curl -I http://localhost:8000/openapi.json
```

Expected HTTP status: 200 OK.

To remove only the published application container after testing:

```bash
docker stop fastapi_calculation_published
docker rm fastapi_calculation_published
```

The existing PostgreSQL container and persistent volume can remain available for future development.

## 31. Conclusion

This assignment extends the secure user management application developed in Module 10 by introducing calculation management using SQLAlchemy, Pydantic and PostgreSQL.

The implementation demonstrates polymorphic relationships, the Factory Design Pattern, reusable calculation operations, transaction management and comprehensive automated testing.

The final implementation successfully achieved 524 passing tests with 100% statement and branch coverage. All GitHub Actions jobs completed successfully, and the published Docker Hub image was downloaded and executed against the existing PostgreSQL database.

## 32. Acknowledgments

I would like to thank Professor Keith Williams for his guidance and for providing the opportunity to gain practical experience with Python application development, SQLAlchemy, polymorphic relationships, design patterns, database management, automated testing, containerization and CI/CD.

This assignment was completed as part of the Barclays MS in Computer Science Fall 2026 cohort at NJIT.

## 33. Author

Rajaram Patil