"""Shared pytest fixtures for the application."""


from uuid import uuid4

from app.auth.dependencies import create_user
from app.schemas.user import UserCreate

import pytest
from faker import Faker


@pytest.fixture
def fake():
    """Provide a Faker instance for generating test data."""
    generator = Faker()
    generator.seed_instance(42)
    return generator


@pytest.fixture
def user_data(fake):
    """Generate valid user data for testing."""
    return {
        "username": fake.user_name(),
        "email": fake.email(domain="example.com"),
        "password": fake.password(length=16)
    }


from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.config import get_settings


@pytest.fixture(scope="session")
def postgres_engine():
    """Connect to the existing PostgreSQL development database."""

    settings = get_settings()

    if settings.app_env not in ("development", "testing"):
        pytest.fail("Database tests cannot run in production")

    if settings.db_host not in ("localhost", "127.0.0.1"):
        pytest.fail("Database tests require a local PostgreSQL instance")

    if settings.db_name != "FastAPI_db":
        pytest.fail("Unexpected database name")

    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,
        hide_parameters=True,
    )

    try:
        with engine.connect() as connection:
            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

            assert database_name == "FastAPI_db"

        yield engine

    finally:
        engine.dispose()


@pytest.fixture
def postgres_session(postgres_engine):
    """Provide an isolated database session for each test."""

    with postgres_engine.connect() as connection:
        transaction = connection.begin()

        session = Session(
            bind=connection,
            join_transaction_mode="create_savepoint",
            expire_on_commit=False,
        )

        try:
            yield session

        finally:
            session.close()

            if transaction.is_active:
                transaction.rollback()    


@pytest.fixture
def postgres_user_data(user_data):
    """Generate unique registration data."""

    unique_id = uuid4().hex

    return UserCreate(
        username=f"test_{unique_id}",
        email=f"test_{unique_id}@example.com",
        password=user_data["password"],
    )


@pytest.fixture
def postgres_user(postgres_session, postgres_user_data):
    """Create a user in the isolated transaction."""

    return create_user(
        postgres_session,
        postgres_user_data,
    )

@pytest.fixture
def jwt_settings(monkeypatch):
    """Use an isolated, test-only signing key for authentication tests."""

    from types import SimpleNamespace

    from pydantic import SecretStr

    settings = SimpleNamespace(
        jwt_secret_key=SecretStr("test-only-signing-key-" + "a" * 64),
        jwt_expiration_minutes=30,
    )

    monkeypatch.setattr("app.auth.tokens.get_settings", lambda: settings)

    return settings
