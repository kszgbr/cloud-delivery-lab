import os

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from app.config import Settings
from app.main import create_app

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://clinic:clinic-local-only@localhost:5432/clinic_test",
)


def _ensure_database_exists(url: str) -> None:
    target = make_url(url)
    admin = create_engine(target.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        exists = conn.execute(
            text("select 1 from pg_database where datname = :name"), {"name": target.database}
        ).scalar()
        if not exists:
            conn.execute(text(f'create database "{target.database}"'))
    admin.dispose()


@pytest.fixture(scope="session")
def migrated_database() -> str:
    """A test database built by the real migrations, not by metadata.create_all()."""
    _ensure_database_exists(TEST_DATABASE_URL)
    cfg = Config("alembic.ini")
    cfg.attributes["database_url"] = TEST_DATABASE_URL
    command.upgrade(cfg, "head")
    return TEST_DATABASE_URL


@pytest.fixture
def clean_database(migrated_database: str):
    engine = create_engine(migrated_database)
    with engine.begin() as conn:
        tables = (
            conn.execute(
                text(
                    "select tablename from pg_tables "
                    "where schemaname = 'public' and tablename <> 'alembic_version'"
                )
            )
            .scalars()
            .all()
        )
        if tables:
            conn.execute(text(f"truncate {', '.join(tables)} restart identity cascade"))
    engine.dispose()
    return migrated_database


@pytest.fixture
def client(clean_database: str):
    with TestClient(create_app(Settings(database_url=clean_database))) as c:
        yield c
