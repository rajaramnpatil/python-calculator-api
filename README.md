# FastAPI User and Calculation REST API

## FastAPI User & Calculation Routes + Integration Testing

This project extends the Module 11 Python calculator application by implementing a secure REST API using FastAPI, SQLAlchemy, Pydantic, and PostgreSQL.

The application supports user registration, login, JWT authentication, and complete calculation BREAD (Browse, Read, Edit, Add, Delete) operations. It also includes comprehensive automated testing, Docker containerization, security scanning, and continuous integration and deployment using GitHub Actions.

## Project Links

- GitHub Repository: https://github.com/rajaramnpatil/python-calculator-api
- Docker Hub Repository: https://hub.docker.com/r/rajaramnpatil/python-orm-calculation-api
- Successful CI/CD Workflow: https://github.com/rajaramnpatil/python-calculator-api/actions/runs/49964229417

## Features

### User Management

- Secure user registration.
- User login with bcrypt password verification.
- JWT-based authentication.
- Authenticated user profile retrieval.
- Duplicate username and email validation.
- Secure password storage.
- Pydantic request and response validation.

### Calculation Management

- Browse all calculations belonging to the authenticated user.
- Read an individual calculation.
- Edit an existing calculation.
- Add a new calculation.
- Delete an existing calculation.
- Support for addition, subtraction, multiplication, and division.
- SQLAlchemy polymorphic models using single-table inheritance.
- Factory design pattern for calculation creation.
- Automatic result calculation and recalculation.
- User ownership authorization.
- Database transaction management and rollback.

### Application Quality and Deployment

- Comprehensive unit and integration testing.
- Real PostgreSQL integration tests.
- 100% statement and branch coverage.
- Interactive Swagger UI documentation.
- Docker containerization.
- Automated vulnerability scanning using Trivy.
- GitHub Actions CI/CD pipeline.
- Multi-architecture Docker Hub deployment.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.14 | Application development |
| FastAPI | REST API framework |
| Uvicorn | ASGI application server |
| PostgreSQL 17 | Relational database |
| SQLAlchemy | Object-relational mapping |
| Pydantic | Data validation and serialization |
| bcrypt | Password hashing and verification |
| PyJWT | JWT authentication |
| pytest | Automated testing |
| pytest-cov | Code coverage |
| Docker | Application containerization |
| Docker Compose | Container orchestration |
| GitHub Actions | Continuous integration and deployment |
| Trivy | Docker image vulnerability scanning |

## Project Structure

```text
python-calculator-api/
├── .github/
│   └── workflows/
│       └── test.yml
├── app/
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── dependencies.py
│   │   └── tokens.py
│   ├── factories/
│   │   ├── __init__.py
│   │   └── calculation.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── calculation.py
│   │   └── user.py
│   ├── operations/
│   │   └── __init__.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── calculations.py
│   │   └── users.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── calculation.py
│   │   ├── token.py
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
│   ├── unit/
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

## Application Architecture

The application follows a modular architecture that separates API routes,
authentication, business logic, database models, and validation.

```mermaid
flowchart TD
    A[Client / Swagger UI] --> B[FastAPI Routes]
    B --> C[Pydantic Validation]
    B --> D[JWT Authentication]
    C --> E[Business Logic Services]
    D --> E
    E --> F[Calculation Factory]
    E --> G[SQLAlchemy ORM]
    F --> G
    G --> H[(PostgreSQL Database)]
```

This separation makes the application easier to maintain, test, and extend.

## Database Design

The application uses SQLAlchemy ORM to manage two related database tables.

### Users Table

| Column | Description |
|---|---|
| id | Primary key |
| username | Unique username |
| email | Unique email address |
| password_hash | Secure bcrypt password hash |
| created_at | User creation timestamp |

### Calculations Table

| Column | Description |
|---|---|
| id | Primary key |
| user_id | Foreign key referencing users.id |
| a | First operand |
| b | Second operand |
| type | Calculation operation |
| result | Calculated result |
| created_at | Calculation creation timestamp |

### Database Relationship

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

A user can own multiple calculations. Each calculation belongs to one user.

The calculation model uses single-table inheritance to represent the four
calculation subclasses: Add, Subtract, Multiply, and Divide.

The calculation factory creates the appropriate calculation subclass and
computes the result. Editing an existing calculation preserves its ID,
owner, and creation timestamp while recalculating the result.

## REST API Endpoints

### Application Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Application health check |
| GET | `/ready` | Database readiness check |
| GET | `/docs` | Swagger UI documentation |
| GET | `/redoc` | ReDoc documentation |
| GET | `/openapi.json` | OpenAPI specification |

### User Endpoints

| Method | Endpoint | Description | Success Status |
|---|---|---|---|
| POST | `/users/register` | Register a new user | 201 |
| POST | `/users/login` | Authenticate and generate JWT | 200 |
| GET | `/users/me` | Retrieve authenticated user profile | 200 |
| POST | `/users` | Legacy registration endpoint | 201 |
| POST | `/auth/verify` | Legacy credential verification | 200 |

### Calculation BREAD Endpoints

All calculation endpoints require a valid JWT bearer token.

| Operation | Method | Endpoint | Success Status |
|---|---|---|---|
| Browse | GET | `/calculations` | 200 |
| Read | GET | `/calculations/{calculation_id}` | 200 |
| Edit | PUT | `/calculations/{calculation_id}` | 200 |
| Add | POST | `/calculations` | 201 |
| Delete | DELETE | `/calculations/{calculation_id}` | 204 |

### HTTP Error Responses

| Status Code | Description |
|---|---|
| 401 | Invalid credentials or missing/invalid access token |
| 404 | Calculation not found or not owned by the user |
| 409 | Duplicate username or email |
| 422 | Request validation or calculation error |
| 500 | Database operation failed |
| 503 | Database or authentication configuration unavailable |

## Local Installation and Configuration

### Prerequisites

- Python 3.14
- Git
- Docker
- Docker Compose
- PostgreSQL 17

### 1. Clone the Repository

```bash
git clone https://github.com/rajaramnpatil/python-calculator-api.git

cd python-calculator-api
```

### 2. Create a Python Virtual Environment

```bash
python3.14 -m venv venv

source venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip

python -m pip install -r requirements.txt

python -m pip check
```

### 4. Configure Environment Variables

Create the local environment configuration file from the sample file if
one does not already exist.

```bash
cp .env.sample .env
```

Update `.env` with the appropriate configuration.

```dotenv
APP_NAME="FastAPI User and Calculation REST API"
APP_ENV=development
DEBUG=false
LOG_LEVEL=INFO

DB_HOST=localhost
DB_PORT=5433
DB_NAME=FastAPI_db
DB_USER=postgres
DB_PASSWORD=your_database_password

JWT_EXPIRATION_MINUTES=30

WEB_PORT=8001
POSTGRES_HOST_PORT=5433
```

Replace `your_database_password` with your actual PostgreSQL password.
Set `DB_PORT` to the published PostgreSQL port on your host.

Generate a secure random JWT signing key:

```bash
if ! grep -q '^JWT_SECRET_KEY=' .env; then
    printf '\nJWT_SECRET_KEY=' >> .env
    python -c "import secrets; print(secrets.token_hex(32))" >> .env
fi
```

Ensure `.env` is excluded from Git:

```bash
git check-ignore .env
```

Never commit database passwords, JWT signing keys, or Docker Hub access
tokens to the repository.

### 5. Start PostgreSQL

For a fresh environment, start the PostgreSQL service using Docker Compose.

```bash
docker compose -p module12 up -d db

docker compose -p module12 ps
```

Wait until the PostgreSQL container is healthy.

If the PostgreSQL container from a previous module is already running,
reuse the existing container and database instead of creating another
container with the same name.

### 6. Initialize the Database

```bash
python -c "from app.database_init import initialize_database; initialize_database()"
```

SQLAlchemy creates the required tables if they do not already exist.

### 7. Start the FastAPI Application

```bash
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8001
```

The application is available at:

- Application: http://localhost:8001
- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc
- OpenAPI: http://localhost:8001/openapi.json
- Health: http://localhost:8001/health
- Readiness: http://localhost:8001/ready

## Manual API Testing Using Swagger UI

Open the following URL:

http://localhost:8001/docs

### 1. Register a User

Select `POST /users/register` and click **Try it out**.

```json
{
  "username": "demo_user",
  "email": "demo_user@example.com",
  "password": "DemoPassword123!"
}
```

Expected response: `201 Created`.

Use a unique username and email and a disposable password for local
demonstration purposes.

The response contains public user information and does not expose the
password or password hash.

### 2. Login

Select `POST /users/login`.

```json
{
  "username": "demo_user",
  "password": "DemoPassword123!"
}
```

Expected response: `200 OK`.

The response contains an access token, token type, and public user
information.

### 3. Authorize Swagger UI

1. Copy the access token returned by the login endpoint.
2. Click the **Authorize** button in Swagger UI.
3. Paste the access token without the Bearer prefix.
4. Click **Authorize** and close the authorization dialog.
5. Execute `GET /users/me` to verify the authenticated user.

Expected response: `200 OK`.

### 4. Add a Calculation

Select `POST /calculations`.

```json
{
  "a": 10,
  "b": 5,
  "type": "add"
}
```

Expected response: `201 Created`.

Expected calculation result: `15`.

Save the returned calculation ID for the following operations.

### 5. Browse Calculations

Execute:

```text
GET /calculations
```

Expected response: `200 OK`.

The response contains only the calculations owned by the authenticated user.

### 6. Read a Calculation

Execute:

```text
GET /calculations/{calculation_id}
```

Provide the calculation ID returned by the Add operation.

Expected response: `200 OK`.

### 7. Edit a Calculation

Execute:

```text
PUT /calculations/{calculation_id}
```

```json
{
  "a": 20,
  "b": 4,
  "type": "divide"
}
```

Expected response: `200 OK`.

Expected updated result: `5`.

The calculation ID, owner, and creation timestamp remain unchanged.

### 8. Delete a Calculation

Execute:

```text
DELETE /calculations/{calculation_id}
```

Expected response: `204 No Content`.

Attempting to retrieve the deleted calculation should return
`404 Not Found`.

### 9. Test Invalid Calculation Input

Submit the following request:

```json
{
  "a": 20,
  "b": 0,
  "type": "divide"
}
```

Expected response: `422 Unprocessable Content`.

### 10. Test Unauthorized Access

Remove the bearer token using the Swagger authorization dialog and
attempt to access a calculation endpoint.

Expected response: `401 Unauthorized`.

Accessing another user's calculation also returns `404 Not Found`,
preventing disclosure of another user's records.

## Automated Testing

The project includes comprehensive unit and integration tests covering:

- User registration.
- Duplicate username and email validation.
- Password hashing and verification.
- JWT token generation and validation.
- Invalid and expired access tokens.
- User ownership authorization.
- All four arithmetic operations.
- Polymorphic calculation models.
- Calculation factory pattern.
- All five BREAD endpoints.
- Invalid operands and calculation types.
- Division by zero.
- Numeric overflow.
- Database persistence.
- Database transaction management and rollback.
- OpenAPI documentation.
- Application health and readiness.

### Run All Tests

Ensure PostgreSQL is running and the database schema has been initialized.

```bash
python -m pytest
```

### Run Unit Tests

```bash
python -m pytest tests/unit/ --no-cov
```

### Run Integration Tests

```bash
python -m pytest tests/integration/ --no-cov
```

### Run Real PostgreSQL Integration Tests

```bash
python -m pytest -m postgres --no-cov
```

### Run JWT Authentication Tests

```bash
python -m pytest \
    tests/unit/test_jwt.py \
    tests/integration/test_user_login.py \
    tests/integration/test_login_postgres.py \
    --no-cov
```

### Run Calculation BREAD Tests

```bash
python -m pytest \
    tests/unit/test_calculation_bread_service.py \
    tests/integration/test_calculation_bread_api.py \
    tests/integration/test_calculation_bread_postgres.py \
    --no-cov
```

The `--no-cov` option allows individual test groups to run without
enforcing the application-wide coverage threshold.

### Test Environment Isolation

The PostgreSQL integration tests use isolated database transactions
and savepoints. Test data is rolled back after each test to protect
existing database records.

Database test fixtures also verify that:

- The environment is development or testing.
- The PostgreSQL server is local.
- The database name matches the expected test configuration.

### Final Test Results

The complete automated test suite was executed successfully.

| Metric | Result |
|---|---:|
| Total tests passed | 635 |
| Failed tests | 0 |
| Statements covered | 583 / 583 |
| Branches covered | 72 / 72 |
| Statement and branch coverage | 100% |

The project enforces 100% code coverage through `pytest.ini`.

Coverage reports are automatically generated in:

```text
htmlcov/index.html
coverage.xml
```

The HTML coverage report can be opened in a browser for detailed
statement and branch coverage information.

## Docker Containerization

The application is packaged using Docker and supports both AMD64 and
ARM64 architectures.

### Build and Run Using Docker Compose

For a fresh Docker Compose environment:

```bash
docker compose -p module12 up -d --build
```

Verify the containers:

```bash
docker compose -p module12 ps
```

View application logs:

```bash
docker compose -p module12 logs web
```

Docker Compose manages the FastAPI application, PostgreSQL database,
persistent database volume, networking, and database health checks.

When reusing the database from a previous module, avoid creating another
container with the same name. Preserve the existing database volume.

## Docker Hub Deployment

The application image is published to:

https://hub.docker.com/r/rajaramnpatil/python-orm-calculation-api

### Pull the Published Docker Image

```bash
docker pull rajaramnpatil/python-orm-calculation-api:latest
```

### Verify Multi-Architecture Support

```bash
docker buildx imagetools inspect \
    rajaramnpatil/python-orm-calculation-api:latest
```

The published image supports:

- linux/amd64
- linux/arm64

### Run the Published Docker Image

Start or reuse a healthy PostgreSQL container.

Check the available Docker networks:

```bash
docker network ls
```

The Module 12 deployment verification reused the PostgreSQL container
and Docker network from the previous modules.

```bash
docker run -d \
    --name fastapi_calculation_api_published \
    --network python-orm_app_network \
    --env-file .env \
    -e APP_NAME="FastAPI User and Calculation REST API" \
    -e DB_HOST=postgres_db \
    -e DB_PORT=5432 \
    -p 127.0.0.1:8001:8000 \
    rajaramnpatil/python-orm-calculation-api:latest
```

For a fresh Compose deployment, replace `python-orm_app_network` with
the appropriate database network, normally `module12_app_network`
when using the project name `module12`.

### Verify the Running Container

```bash
docker ps

docker logs fastapi_calculation_api_published
```

Verify application health:

```bash
curl -i http://localhost:8001/health
```

Verify database connectivity:

```bash
curl -i http://localhost:8001/ready
```

Both endpoints should return HTTP 200.

The published Docker image was successfully pulled, started, connected
to PostgreSQL, and manually tested through Swagger UI.

## Continuous Integration and Continuous Deployment

The GitHub Actions workflow is defined in:

```text
.github/workflows/test.yml
```

The workflow runs automatically on:

- Pushes to the main branch.
- Pull requests targeting the main branch.
- Manual workflow dispatch.

### CI/CD Pipeline

```mermaid
flowchart TD
    A[Push or Pull Request] --> B[Automated Testing]
    B --> C[PostgreSQL Integration Tests]
    C --> D[100 Percent Coverage Gate]
    D --> E[Docker Image Build]
    E --> F[Trivy Security Scan]
    F --> G[Deploy from Main Branch]
    G --> H[Docker Hub]
```

### Test Job

- Starts a PostgreSQL 17 service container.
- Configures the Python environment.
- Installs application dependencies.
- Initializes the PostgreSQL schema.
- Executes the complete test suite.
- Enforces 100% code coverage.
- Uploads JUnit test results and coverage reports.

### Security Job

- Runs after successful completion of the test job.
- Authenticates with Docker Hub for image pulls.
- Builds the application Docker image.
- Scans the Docker image using Trivy.
- Fails the workflow when fixable HIGH or CRITICAL vulnerabilities
  are detected under the configured scanning policy.

### Deploy Job

- Runs only after successful testing and security scanning.
- Deploys from the main branch.
- Authenticates with Docker Hub using GitHub Actions secrets.
- Builds AMD64 and ARM64 images.
- Publishes the `latest` and Git commit SHA image tags.
- Uses registry-based build caching.

### GitHub Actions Secrets

The following secrets are configured in GitHub:

| Secret | Purpose |
|---|---|
| DOCKERHUB_USERNAME | Docker Hub authentication username |
| DOCKERHUB_TOKEN | Docker Hub access token |

Credentials are stored securely as GitHub Actions secrets rather than
being hardcoded in source files.

### CI/CD Verification

All three GitHub Actions jobs completed successfully:

| Job | Status |
|---|---|
| Automated Testing | Passed |
| Security Scanning | Passed |
| Docker Hub Deployment | Passed |

Successful workflow:

https://github.com/rajaramnpatil/python-calculator-api/actions/runs/49964229417

## Security Implementation

The application implements the following security practices:

### Password Security

- Passwords are hashed using bcrypt.
- Passwords are never stored in plaintext.
- Password hashes are excluded from API responses.

### Authentication

- JWT bearer token authentication.
- HS256 token signing.
- Configurable token expiration, defaulting to 30 minutes.
- Verification of token signature and required claims.
- Secure signing key configuration through environment variables.

### Authorization

- Calculation ownership is determined from the authenticated user.
- Users can access only their own calculations.
- Users cannot submit another user's ID to create a calculation.
- Unauthorized access to another user's calculation returns HTTP 404.

### Application and Database Security

- Pydantic input validation.
- SQLAlchemy ORM-based database operations.
- Database foreign key and check constraints.
- Transaction rollback on database failures.
- Sanitized application error responses.
- Docker image vulnerability scanning.
- Environment-based secret management.

For a production deployment, HTTPS, protected secret storage, rate
limiting, and token revocation or refresh mechanisms should also be
considered. JWT tokens are signed rather than encrypted and should
be protected like credentials.



## Author

Rajaram Patil