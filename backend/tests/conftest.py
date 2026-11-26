"""Pytest fixtures for WapiDesk V2."""

from __future__ import annotations
import pytest
from fastapi.testclient import TestClient
from app.config import settings
from app.main import app
from app.services import SupportAgent
from app.storage import Store


@pytest.fixture
def test_store():
    # Use in-memory SQLite store for fast, isolated tests
    store = Store(":memory:")
    yield store
    store.conn.close()


@pytest.fixture
def client(test_store):
    app.state.store = test_store
    app.state.agent = SupportAgent(test_store, settings)
    with TestClient(app) as c:
        yield c
