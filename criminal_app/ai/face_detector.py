"""
Face detection using MTCNN.
Falls back to OpenCV Haar Cascade if deepface/MTCNN is unavailable.
"""
import os
import cv2
import numpy as np

_MTCNN_AVAILABLE = False
_mtcnn_detector = None

try:
    from mtcnn import MTCNN
    _mtcnn_detector = MTCNN()
    _MTCNN_AVAILABLE = True
except Exception:
    pass


def detect_faces(image_path: str) -> list[dict]:
    """
    Detect faces in an image.

    Returns a list of dicts:
        [{'box': [x, y, w, h], 'confidence': float}, ...]
    """
    if not os.path.exists(image_path):
        return []

    img = cv2.imread(image_path)
    if img is None:
        return []

    if _MTCNN_AVAILABLE and _mtcnn_detector:
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = _mtcnn_detector.detect_faces(rgb)
        faces = []
        for r in results:
            faces.append({
                'box': r['box'],
                'confidence': r['confidence'],
                'keypoints': r.get('keypoints', {}),
            })
        return faces
    else:
        # Haar Cascade fallback
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        face_cascade = cv2.CascadeClassifier(cascade_path)
        detected = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
        faces = []
        for (x, y, w, h) in detected:
            faces.append({'box': [int(x), int(y), int(w), int(h)], 'confidence': 0.9})
        return faces


def crop_face(image_path: str, box: list, margin: int = 20) -> np.ndarray | None:
    """Crop and return the face region from an image."""
    img = cv2.imread(image_path)
    if img is None:
        return None
    x, y, w, h = box
    x1 = max(0, x - margin)
    y1 = max(0, y - margin)
    x2 = min(img.shape[1], x + w + margin)
    y2 = min(img.shape[0], y + h + margin)
    return img[y1:y2, x1:x2]


def has_face(image_path: str) -> bool:
    """Quick check: does this image contain at least one face?"""
    return len(detect_faces(image_path)) > 0
