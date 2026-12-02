"""Test the routes that connect the camera, waiting and results pages."""

import pytest
from bson import ObjectId

IMAGE_ID = "507f1f77bcf86cd799439011"


def test_home_redirects_to_login(client):
    """Send visitors at the root URL to the camera page."""
    response = client.get("/")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_login_page_rejects_invalid_credentials(client):
    """Reject login attempts with invalid credentials."""
    from database import users_collection  # pylint: disable=import-outside-toplevel

    users_collection.find_one.return_value = None

    response = client.post(
        "/login",
        data={"username": "unknown", "password": "wrong"},
    )

    assert response.status_code == 200
    assert b"Wrong username or password" in response.data


def test_logout(client):
    """Log out and redirect to the login page."""
    response = client.get("/logout")

    assert response.status_code == 302
    assert response.location.endswith("/login")


@pytest.mark.parametrize(
    ("path", "content"),
    [
        ("/waiting.js", b"checkStatus"),
        ("/results.css", b".color-card"),
        ("/results.js", b"loadColors"),
    ],
)
def test_serves_flow_assets(client, path, content):
    """Serve the scripts and styles the linked pages need."""
    response = client.get(path)
    assert response.status_code == 200
    assert content in response.data


@pytest.mark.parametrize(
    ("page", "stylesheet"),
    [
        ("/login", "login.css"),
        ("/register", "register.css"),
        ("/webcam", "capture.css"),
        ("/waiting", "waiting.css"),
        ("/results", "results.css"),
    ],
)
def test_pages_link_to_served_stylesheets(client, page, stylesheet):
    """Use the Flask asset URL instead of a page-relative stylesheet path."""
    environment = {"SCRIPT_NAME": "/dashboard"}
    response = client.get(page, environ_overrides=environment)
    assert response.status_code == 200
    assert f'href="/dashboard/{stylesheet}"'.encode() in response.data

    css = client.get(f"/{stylesheet}", environ_overrides=environment)
    assert css.status_code == 200
    assert css.mimetype == "text/css"


def test_waiting_page_loads_polling_script(client):
    """Load the polling script only when there is a photo to wait for."""
    with_photo = client.get("/waiting", query_string={"image_id": IMAGE_ID})
    without_photo = client.get("/waiting")
    assert b"waiting.js" in with_photo.data
    assert b"waiting.js" not in without_photo.data


def test_results_page_receives_photo_id(client):
    """Pass the photo ID to the results page script."""
    response = client.get("/results", query_string={"image_id": IMAGE_ID})
    assert response.status_code == 200
    assert f'data-image-id="{IMAGE_ID}"'.encode() in response.data
    assert b"results.js" in response.data


@pytest.mark.parametrize(
    ("stored", "expected"),
    [
        ({}, "pending"),
        ({"analysis_status": "pending"}, "pending"),
        ({"analysis_status": "completed"}, "completed"),
        ({"analysis_status": "failed"}, "failed"),
    ],
)
def test_status(client, photo_collection, stored, expected):
    """Report the machine learning client's progress on a photo."""
    photo_collection.find_one.return_value = {"_id": ObjectId(IMAGE_ID), **stored}
    response = client.get(f"/status/{IMAGE_ID}")
    assert response.status_code == 200
    assert response.json == {"image_id": IMAGE_ID, "status": expected}


def test_status_missing_or_invalid(client, photo_collection):
    """Return 404 for unknown or malformed photo IDs."""
    photo_collection.find_one.return_value = None
    assert client.get(f"/status/{IMAGE_ID}").status_code == 404
    assert client.get("/status/invalid").status_code == 404
    photo_collection.find_one.assert_called_once()


def test_colors_sorted_by_percentage(client, color_collection):
    """Return the saved colors, most dominant first."""
    color_collection.find_one.return_value = {
        "image_id": ObjectId(IMAGE_ID),
        "colors": [
            {"hex": "#0000FF", "percentage": 30.0},
            {"hex": "#FF0000", "percentage": 70.0},
        ],
    }
    response = client.get(f"/colors/{IMAGE_ID}")
    assert response.status_code == 200
    assert response.json["colors"] == [
        {"hex": "#FF0000", "percentage": 70.0},
        {"hex": "#0000FF", "percentage": 30.0},
    ]
    color_collection.find_one.assert_called_once_with(
        {"image_id": ObjectId(IMAGE_ID)}, sort=[("date", -1)]
    )


def test_colors_missing_or_invalid(client, color_collection):
    """Return 404 when no colors exist yet or the ID is malformed."""
    color_collection.find_one.return_value = None
    assert client.get(f"/colors/{IMAGE_ID}").status_code == 404
    assert client.get("/colors/invalid").status_code == 404
    color_collection.find_one.assert_called_once()
