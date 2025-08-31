# backend/services/file_storage_service.py
import os
import uuid
from pathlib import Path

def save_image(file, folder="static/images"):
    file_name = f"{uuid.uuid4()}_{file.filename}"
    file_path = os.path.join(folder, file_name)
    os.makedirs(Path(file_path).parent, exist_ok=True)

    with open(file_path, "wb") as buffer:
        buffer.write(file.file.read())

    # Return relative URL
    return f"/{folder}/{file_name}"