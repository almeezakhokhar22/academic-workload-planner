import pytest

from backend.app import create_app
from backend.config import TestingConfig


@pytest.fixture
def app(tmp_path):
    class TestConfig(TestingConfig):
        DATABASE_PATH = str(tmp_path / "test_database.db")

    app = create_app(TestConfig)

    yield app


@pytest.fixture
def client(app):
    return app.test_client()
