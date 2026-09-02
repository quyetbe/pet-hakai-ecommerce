"""
File Upload Helper Utility.
Handles secure file uploads for pet photos and assets.
"""

import os
import uuid
from pathlib import Path
from werkzeug.utils import secure_filename

# Allowed Image Extensions
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}

# Upload Directory
UPLOAD_DIR = Path(__file__).resolve().parent.parent / "static" / "uploads" / "pets"


def allowed_file(filename: str) -> bool:
    """Checks if the uploaded file has an allowed image extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_pet_image(file_storage) -> str:
    """
    Saves an uploaded image file to the static uploads directory.
    
    Args:
        file_storage: Werkzeug FileStorage object from request.files.
        
    Returns:
        str: Web-accessible URL path (e.g. '/static/uploads/pets/uuid_filename.jpg')
    """
    if not file_storage or not file_storage.filename:
        return ""

    if not allowed_file(file_storage.filename):
        raise ValueError("Định dạng ảnh không hợp lệ. Chỉ chấp nhận các định dạng: JPG, PNG, WEBP, GIF.")

    # Ensure upload directory exists
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    original_name = secure_filename(file_storage.filename)
    extension = original_name.rsplit(".", 1)[1].lower()
    unique_filename = f"pet_{uuid.uuid4().hex[:12]}.{extension}"
    
    file_path = UPLOAD_DIR / unique_filename
    file_storage.save(str(file_path))

    return f"/static/uploads/pets/{unique_filename}"
