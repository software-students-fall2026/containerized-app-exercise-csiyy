"""Test how the ML worker handles queued photos."""

from unittest.mock import Mock, patch

from bson import ObjectId

from worker import process_next_photo


def test_no_waiting_photo():
    """Leave both collections untouched when the queue is empty."""
    photos = Mock()
    colors = Mock()
    photos.find_one.return_value = None
    assert not process_next_photo(photos, colors)
    colors.find_one.assert_not_called()
    photos.update_one.assert_not_called()


def test_processes_waiting_photo():
    """Process a photo once and mark it complete."""
    photo_id = ObjectId()
    photos = Mock()
    colors = Mock()
    photos.find_one.return_value = {"_id": photo_id}
    colors.find_one.return_value = None
    with patch("worker.process_image") as analyze:
        assert process_next_photo(photos, colors)
        analyze.assert_called_once_with(str(photo_id), photos, colors)
    photos.update_one.assert_called_once_with(
        {"_id": photo_id}, {"$set": {"analysis_status": "completed"}}
    )


def test_skips_already_saved_results():
    """Recover a completed result if the photo status was not updated."""
    photo_id = ObjectId()
    photos = Mock()
    colors = Mock()
    photos.find_one.return_value = {"_id": photo_id}
    colors.find_one.return_value = {"_id": ObjectId()}
    with patch("worker.process_image") as analyze:
        assert process_next_photo(photos, colors)
        analyze.assert_not_called()
    photos.update_one.assert_called_once_with(
        {"_id": photo_id}, {"$set": {"analysis_status": "completed"}}
    )


def test_marks_unreadable_photo_as_failed():
    """Let later photos proceed when an image cannot be decoded."""
    photo_id = ObjectId()
    photos = Mock()
    colors = Mock()
    photos.find_one.return_value = {"_id": photo_id}
    colors.find_one.return_value = None
    with patch("worker.process_image", side_effect=OSError("Invalid image")):
        assert process_next_photo(photos, colors)
    photos.update_one.assert_called_once_with(
        {"_id": photo_id}, {"$set": {"analysis_status": "failed"}}
    )
