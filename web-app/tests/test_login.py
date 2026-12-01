"""Tests for user login and logout functionality."""
# pylint: disable=import-outside-toplevel

from werkzeug.security import generate_password_hash


def test_login_user_initialization():
    """Test that a login user receives the correct ID."""
    from login import LoginUser

    user = LoginUser({"_id": "12345"})

    assert user.id == "12345"
    assert user.is_authenticated


def test_successful_login(client, user_collection):
    """Test login with a valid username and password."""
    user_collection.find_one.return_value = {
        "_id": "12345",
        "username": "testuser",
        "password_hash": generate_password_hash("password123"),
    }

    response = client.post(
        "/login",
        data={
            "username": "testuser",
            "password": "password123",
        },
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert response.location.endswith("/webcam")


def test_login_with_email(client, user_collection):
    """Test login using an email address."""
    user_collection.find_one.return_value = {
        "_id": "12345",
        "email": "test@example.com",
        "password_hash": generate_password_hash("password123"),
    }

    response = client.post(
        "/login",
        data={
            "username": "test@example.com",
            "password": "password123",
        },
    )

    assert response.status_code == 302


def test_login_wrong_password(client, user_collection):
    """Test login with an incorrect password."""
    user_collection.find_one.return_value = {
        "_id": "12345",
        "username": "testuser",
        "password_hash": generate_password_hash("password123"),
    }

    response = client.post(
        "/login",
        data={
            "username": "testuser",
            "password": "wrongpassword",
        },
    )

    assert response.status_code == 200
    assert b"Wrong username or password" in response.data


def test_login_unknown_user(client, user_collection):
    """Test login when the user does not exist."""
    user_collection.find_one.return_value = None

    response = client.post(
        "/login",
        data={
            "username": "unknown",
            "password": "password123",
        },
    )

    assert response.status_code == 200
    assert b"Wrong username or password" in response.data


def test_login_without_password_hash(client, user_collection):
    """Test login when the database user has no password hash."""
    user_collection.find_one.return_value = {
        "_id": "12345",
        "username": "testuser",
    }

    response = client.post(
        "/login",
        data={
            "username": "testuser",
            "password": "password123",
        },
    )

    assert response.status_code == 200
    assert b"Wrong username or password" in response.data


def test_logout(client):
    """Test that logout redirects to the login page."""
    response = client.get("/logout")

    assert response.status_code == 302
    assert response.location.endswith("/login")
