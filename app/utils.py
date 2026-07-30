import os
import uuid
from flask import current_app
from werkzeug.utils import secure_filename
from PIL import Image


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in current_app.config["ALLOWED_EXTENSIONS"]
    )


def save_car_image(file_storage):
    """Save an uploaded image to disk with a unique name and return the filename.
    Resizes large images down so pages load fast. Returns None if no valid file given.
    """
    if not file_storage or file_storage.filename == "":
        return None
    if not allowed_file(file_storage.filename):
        raise ValueError("Unsupported file type. Please upload a PNG, JPG, or WEBP image.")

    ext = secure_filename(file_storage.filename).rsplit(".", 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name)

    image = Image.open(file_storage)
    image = image.convert("RGB") if ext in ("jpg", "jpeg") else image
    max_width = 1200
    if image.width > max_width:
        ratio = max_width / float(image.width)
        image = image.resize((max_width, int(image.height * ratio)))
    image.save(save_path, quality=85, optimize=True)

    return unique_name


def delete_car_image(filename):
    if not filename:
        return
    path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
    if os.path.exists(path):
        os.remove(path)
