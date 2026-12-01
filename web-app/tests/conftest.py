"""Fixtures for Flask routes with isolated MongoDB calls."""
# pylint: disable=redefined-outer-name, import-outside-toplevel

import os
from importlib import import_module
from unittest.mock import MagicMock, Mock, patch

import pytest

os.environ["MONGO_URI"] = "mongodb://localhost:27017"
os.environ["MONGO_DB"] = "web-app-tests"
os.environ["SECRET_KEY"] = "test-only-secret-key"

@pytest.fixture(scope="session", name="mongo_client")
def mongo_client_fixture():
    """Provide a MongoDB client without a network connection."""
    client = MagicMock()
    client.__getitem__.return_value = {
        "photos": Mock(),
        "colors": Mock(),
        "users": Mock(),
    }
    return client


@pytest.fixture(scope="session", name="app")
def app_fixture(mongo_client):
    """Expose the real Flask app to pytest-flask."""
    config = {
        "MONGO_URI": "mongodb://localhost:27017",
        "MONGO_DB": "web-app-tests",
        "SECRET_KEY": "test-only-secret-key",
    }

    with patch.dict(os.environ, config):
        with patch("pymongo.MongoClient", return_value=mongo_client):
            import database
            import login

            database.client = mongo_client
            database.users_collection = mongo_client["web-app-tests"]["users"]
            login.users_collection = database.users_collection

            application = import_module("app").app

    application.config["TESTING"] = True
    return application


@pytest.fixture
def photo_collection(mongo_client):
    """Reset the mocked photo collection between tests."""
    collection = mongo_client["web-app-tests"]["photos"]
    collection.reset_mock(return_value=True, side_effect=True)
    return collection


@pytest.fixture
def color_collection(mongo_client):
    """Reset the mocked color collection between tests."""
    collection = mongo_client["web-app-tests"]["colors"]
    collection.reset_mock(return_value=True, side_effect=True)
    return collection

@pytest.fixture
def user_collection(mongo_client):
    """Reset the mocked user collection between tests."""
    collection = mongo_client["web-app-tests"]["users"]
    collection.reset_mock(return_value=True, side_effect=True)
    return collection

@pytest.fixture
def client(app):
    """Provide a Flask test client for route tests."""
    return app.test_client()
