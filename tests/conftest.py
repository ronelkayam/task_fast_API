from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.main as main_module
from app.database import Base
from app.deps import get_db
from app.main import app


class FakeLogsCollection:
    def __init__(self) -> None:
        self.docs: list[dict] = []
        self._counter = 0

    def insert_one(self, doc: dict) -> None:
        self._counter += 1
        stored = dict(doc)
        stored["_id"] = f"fake_{self._counter}"
        self.docs.append(stored)

    def find(self, filter_dict: dict | None = None) -> "FakeCursor":
        filter_dict = filter_dict or {}
        matched = [
            dict(d)
            for d in self.docs
            if all(d.get(k) == v for k, v in filter_dict.items())
        ]
        return FakeCursor(matched)


class FakeCursor:
    def __init__(self, items: list[dict]) -> None:
        self._items = items

    def sort(self, _field: str, direction: int) -> list[dict]:
        if direction == -1:
            return list(reversed(self._items))
        return list(self._items)


@pytest.fixture()
def fake_logs() -> FakeLogsCollection:
    return FakeLogsCollection()


@pytest.fixture()
def client(monkeypatch: pytest.MonkeyPatch, fake_logs: FakeLogsCollection) -> Generator[TestClient, None, None]:
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    def override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    monkeypatch.setattr(main_module, "task_logs_collection", fake_logs)
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)