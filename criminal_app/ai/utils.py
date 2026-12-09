"""Image preprocessing helpers for AI pipeline."""
import os
import uuid
import cv2
import numpy as np
from django.conf import settings


def save_temp_image(django_file) -> str:
    """Save an uploaded Django InMemoryUploadedFile to a temp path. Returns path."""
    ext = os.path.splitext(django_file.name)[1] or '.jpg'
    filename = f"tmp_{uuid.uuid4().hex}{ext}"
    tmp_dir = os.path.join(settings.MEDIA_ROOT, 'tmp')
    os.makedirs(tmp_dir, exist_ok=True)
    full_path = os.path.join(tmp_dir, filename)
    with open(full_path, 'wb') as f:
        for chunk in django_file.chunks():
            f.write(chunk)
    return full_path


def resize_image(image_path: str, size: tuple = (224, 224)) -> np.ndarray | None:
    """Read and resize an image to the given size."""
    img = cv2.imread(image_path)
    if img is None:
        return None
    return cv2.resize(img, size)


def cleanup_temp(path: str):
    """Delete a temp file silently."""
    try:
        os.remove(path)
    except Exception:
        pass


def get_media_path(relative_path: str) -> str:
    """Convert a model ImageField relative path to absolute filesystem path."""
    return os.path.join(settings.MEDIA_ROOT, str(relative_path))
