"""Test the webcam pages and photo API through Flask."""

from io import BytesIO
from types import SimpleNamespace

import pytest
from bson import ObjectId

IMAGE_ID = "507f1f77bcf86cd799439011"
IMAGE_BYTES = b"sample photo bytes"


@pytest.mark.parametrize(
    ("path", "content"),
    [
        ("/webcam", b"Enable Camera"),
        ("/capture.css", b".viewfinder"),
        ("/capture.js", b"uploadPhoto"),
        ("/waiting.css", b".loader"),
        ("/results", b"Your Top 5 Colors"),
    ],
)
def test_serves_pages_and_assets(client, path, content):
    """Serve the expected content at each public path."""
    response = client.get(path)
    assert response.status_code == 200
    assert content in response.data


def test_waiting_renders_photo_id(client):
    """Expose the uploaded photo ID to the loading screen."""
    response = client.get("/waiting", query_string={"image_id": IMAGE_ID})
    assert response.status_code == 200
    assert f'data-image-id="{IMAGE_ID}"'.encode() in response.data
    assert b"Analyzing Your Photo" in response.data


def test_waiting_without_photo(client):
    """Offer a way back when there is no photo to analyze."""
    response = client.get("/waiting")
    assert response.status_code == 200
    assert b"No photo to analyze" in response.data
    assert b'href="/webcam"' in response.data


def test_upload_photo(client, photo_collection):
    """Store multipart photo bytes and return the saved ID."""
    photo_collection.insert_one.return_value = SimpleNamespace(
        inserted_id=ObjectId(IMAGE_ID)
    )
    response = client.post(
        "/upload", data={"photo": (BytesIO(IMAGE_BYTES), "capture.jpg")}
    )
    assert response.status_code == 201
    assert response.json["image_id"] == IMAGE_ID
    photo_collection.insert_one.assert_called_once()
    stored = photo_collection.insert_one.call_args.args[0]
    assert stored["filename"] == "capture.jpg"
    assert stored["file_type"] == "image/jpeg"
    assert bytes(stored["image"]) == IMAGE_BYTES


@pytest.mark.parametrize(
    ("include_empty_photo", "message"),
    [(False, "No photo uploaded"), (True, "Empty image")],
)
def test_rejects_missing_or_empty_photo(
    client, photo_collection, include_empty_photo, message
):
    """Reject missing and empty uploads without writing to MongoDB."""
    data = {"photo": (BytesIO(), "empty.jpg")} if include_empty_photo else {}
    response = client.post("/upload", data=data)
    assert response.status_code == 400
    assert response.json == {"error": message}
    photo_collection.insert_one.assert_not_called()


def test_get_photo(client, photo_collection):
    """Return the stored bytes with their original content type."""
    photo_collection.find_one.return_value = {
        "image": IMAGE_BYTES,
        "file_type": "image/jpeg",
    }
    response = client.get(f"/photo/{IMAGE_ID}")
    assert response.status_code == 200
    assert response.mimetype == "image/jpeg"
    assert response.data == IMAGE_BYTES
    photo_collection.find_one.assert_called_once_with({"_id": ObjectId(IMAGE_ID)})


def test_delete_photo(client, photo_collection):
    """Delete the photo matching the requested ID."""
    photo_collection.delete_one.return_value = SimpleNamespace(deleted_count=1)
    response = client.delete(f"/photo/{IMAGE_ID}")
    assert response.status_code == 200
    assert response.json == {"message": "Photo deleted successfully"}
    photo_collection.delete_one.assert_called_once_with({"_id": ObjectId(IMAGE_ID)})


def test_missing_photo(client, photo_collection):
    """Return 404 when a well-formed ID has no matching photo."""
    photo_collection.find_one.return_value = None
    photo_collection.delete_one.return_value = SimpleNamespace(deleted_count=0)
    assert client.get(f"/photo/{IMAGE_ID}").status_code == 404
    assert client.delete(f"/photo/{IMAGE_ID}").status_code == 404


def test_invalid_photo_id(client, photo_collection):
    """Reject malformed IDs before a database lookup or deletion."""
    assert client.get("/photo/invalid").status_code == 404
    assert client.delete("/photo/invalid").status_code == 404
    photo_collection.find_one.assert_not_called()
    photo_collection.delete_one.assert_not_called()
