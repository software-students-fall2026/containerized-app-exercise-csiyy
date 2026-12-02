"""Flask web application for capturing and managing photos."""

import os

from bson import ObjectId
from bson.errors import InvalidId
from flask import (
    Flask,
    Response,
    render_template,
    request,
    send_from_directory,
    redirect,
    url_for,
)
from flask_login import LoginManager

from colors import get_analysis_status, get_color_results, get_recent_colors
from photos import get_photo, save_photo, delete_photo
from registration import register_bp
from database import users_collection
from login import LoginUser, login_bp

app = Flask(__name__, template_folder=".")
app.secret_key = os.environ["SECRET_KEY"]
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
app.register_blueprint(register_bp)
app.register_blueprint(login_bp)

PAGE_ASSETS = (
    "capture.css,capture.js,waiting.css,waiting.js,"
    "results.css,results.js,register.css,login.css,"
    "savedColors.css,savedColors.js"
)


@login_manager.user_loader
def load_user(user_id):
    """Load a user from MongoDB using their ID."""
    try:
        user = users_collection.find_one({"_id": ObjectId(user_id)})
    except (InvalidId, TypeError):
        return None

    return LoginUser(user) if user else None


@app.get("/")
def home():
    """Redirect visitors to the login page."""
    return redirect(url_for("login"))


@app.get("/webcam")
def webcam():
    """Render the webcam capture page."""
    return render_template("capture.html")


@app.get("/login")
def login():
    """Render the login page."""
    return render_template("login.html")


@app.get("/register")
def register():
    """Render the registration page."""
    return render_template("register.html")


@app.get(f"/<any({PAGE_ASSETS}):filename>")
def page_asset(filename):
    """Serve the CSS and JavaScript for each page."""
    return send_from_directory(app.template_folder, filename)


@app.get("/waiting")
def waiting():
    """Render the waiting page."""
    return render_template("waiting.html", image_id=request.args.get("image_id", ""))


@app.get("/results")
def results():
    """Render the results page."""
    return render_template("results.html", image_id=request.args.get("image_id", ""))


@app.get("/saved-colors")
def saved_colors():
    """Render the saved colors page."""
    saved = get_recent_colors()
    return render_template("savedColors.html", saved_colors=saved)


@app.get("/status/<image_id>")
def status(image_id):
    """Report whether the machine learning client has analyzed a photo."""
    analysis_status = get_analysis_status(image_id)
    if analysis_status is None:
        return {"error": "Photo not found"}, 404
    return {"image_id": image_id, "status": analysis_status}, 200


@app.get("/colors/<image_id>")
def colors(image_id):
    """Return the dominant colors found in a photo."""
    color_results = get_color_results(image_id)
    if color_results is None:
        return {"error": "Colors not found"}, 404
    return {"image_id": image_id, "colors": color_results}, 200


@app.route("/upload", methods=["POST"])
def upload():
    """Upload and save a photo to the database."""
    image = request.files.get("photo")
    if image is None:
        return {"error": "No photo uploaded"}, 400
    image_id = save_photo(image)
    if image_id is None:
        return {"error": "Empty image"}, 400
    return {"message": "Photo saved!", "image_id": image_id}, 201


@app.route("/photo/<image_id>", methods=["GET"])
def retrieve(image_id):
    """Retrieve a photo using its ID."""
    image = get_photo(image_id)
    if image is None:
        return {"error": "Photo not found"}, 404
    return Response(image["image"], mimetype=image["file_type"])


@app.route("/photo/<image_id>", methods=["DELETE"])
def remove(image_id):
    """Delete a photo using its ID."""
    deleted = delete_photo(image_id)
    if not deleted:
        return {"error": "Photo not found"}, 404
    return {
        "message": "Photo deleted successfully",
    }, 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
