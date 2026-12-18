from collections.abc import Generator
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.core.database import Base, get_db
from app.main import app
from app.seed.demo_data import ensure_demo_seed

TEST_ENGINE = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=TEST_ENGINE, autoflush=False, autocommit=False, expire_on_commit=False)


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    Base.metadata.drop_all(bind=TEST_ENGINE)
    Base.metadata.create_all(bind=TEST_ENGINE)
    session = TestingSessionLocal()
    ensure_demo_seed(session)
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def get_demo_context(client: TestClient) -> tuple[str, str]:
    auth_resp = client.post("/api/v1/auth/demo")
    assert auth_resp.status_code == 200
    token = auth_resp.json()["accessToken"]
    headers = {"Authorization": f"Bearer {token}"}
    biz_resp = client.get("/api/v1/businesses", headers=headers)
    assert biz_resp.status_code == 200
    apex_id = biz_resp.json()["items"][0]["id"]
    return token, apex_id
