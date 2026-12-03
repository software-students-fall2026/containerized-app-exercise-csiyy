"""Read photo analysis status and color results from MongoDB."""

from bson import ObjectId

from database import colors_collection, photos_collection


def get_analysis_status(image_id):
    """Return "pending", "completed" or "failed" for a photo, or None."""
    if not ObjectId.is_valid(image_id):
        return None
    photo = photos_collection.find_one(
        {"_id": ObjectId(image_id)}, {"analysis_status": 1}
    )
    if photo is None:
        return None
    status = photo.get("analysis_status")
    if status in ("completed", "failed"):
        return status
    return "pending"


def get_color_results(image_id):
    """Return the newest saved colors for a photo, most dominant first."""
    if not ObjectId.is_valid(image_id):
        return None
    document = colors_collection.find_one(
        {"image_id": ObjectId(image_id)}, sort=[("date", -1)]
    )
    if document is None:
        return None
    colors = [
        {"hex": color["hex"], "percentage": color["percentage"]}
        for color in document.get("colors", [])
    ]
    colors.sort(key=lambda color: color["percentage"], reverse=True)
    return colors


def get_recent_colors(limit=10):
    """Return up to ``limit`` of the newest color results, newest first."""
    if not isinstance(limit, int) or limit < 1:
        return []
    return list(colors_collection.find().sort("date", -1).limit(limit))
