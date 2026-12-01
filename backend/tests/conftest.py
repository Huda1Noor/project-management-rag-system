import os
from pathlib import Path

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app import models  # noqa: F401

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent
load_dotenv(PROJECT_ROOT / ".env", override=False)
load_dotenv(BACKEND_DIR / ".env", override=False)

def _test_database_url():
    url = os.getenv("TEST_DATABASE_URL", "").strip()
    if not url:
        raise RuntimeError("Set TEST_DATABASE_URL to a dedicated PostgreSQL test database before running tests.")
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    if not url.startswith("postgresql+psycopg://"):
        raise RuntimeError("TEST_DATABASE_URL must point to PostgreSQL.")
    if "test" not in url.lower():
        raise RuntimeError("For safety, TEST_DATABASE_URL must contain 'test' in its database name.")
    return url

@pytest.fixture()
def db_session():
    engine = create_engine(_test_database_url(), pool_pre_ping=True)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()

@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session
    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
