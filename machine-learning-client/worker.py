"""Analyze photos as they arrive in MongoDB."""

import logging
import os
from time import sleep

from pymongo import MongoClient

from process_image import process_image


def process_next_photo(photos, colors):
    """Process the oldest photo still waiting for analysis."""
    photo = photos.find_one(
        {"analysis_status": {"$in": [None, "pending"]}},
        {"_id": 1},
        sort=[("_id", 1)],
    )
    if photo is None:
        return False

    photo_id = photo["_id"]
    try:
        if colors.find_one({"image_id": photo_id}, {"_id": 1}) is None:
            process_image(str(photo_id), photos, colors)
    except (OSError, ValueError) as error:
        logging.warning("Could not analyze photo %s: %s", photo_id, error)
        photos.update_one({"_id": photo_id}, {"$set": {"analysis_status": "failed"}})
    else:
        photos.update_one({"_id": photo_id}, {"$set": {"analysis_status": "completed"}})
    return True


def main():
    """Run the worker with the configured MongoDB connection."""
    mongo_uri = os.getenv("MONGO_URI")
    if not mongo_uri:
        raise SystemExit("MONGO_URI environment variable is required")

    with MongoClient(mongo_uri, serverSelectionTimeoutMS=5000) as client:
        database = client[os.getenv("MONGO_DB", "webcam_color_dashboard")]
        photos, colors = database["photos"], database["colors"]
        while True:
            if not process_next_photo(photos, colors):
                sleep(2)


if __name__ == "__main__":
    main()
