"""
Face recognition using DeepFace (FaceNet model + MTCNN detector).
Falls back to histogram comparison if DeepFace is unavailable.
"""
import os
import cv2
import numpy as np

_DEEPFACE_AVAILABLE = False

try:
    from deepface import DeepFace
    _DEEPFACE_AVAILABLE = True
except Exception:
    pass

MODEL_NAME    = 'Facenet'
DETECTOR      = 'mtcnn'
DISTANCE_METRIC = 'cosine'
THRESHOLD     = 0.40   # cosine distance below this = match


def get_embedding(image_path: str) -> np.ndarray | None:
    """Generate a FaceNet face embedding vector for the given image."""
    if not os.path.exists(image_path):
        return None

    if _DEEPFACE_AVAILABLE:
        try:
            result = DeepFace.represent(
                img_path=image_path,
                model_name=MODEL_NAME,
                detector_backend=DETECTOR,
                enforce_detection=False,
            )
            if result:
                return np.array(result[0]['embedding'])
        except Exception:
            pass

    # Fallback: return a histogram as a pseudo-embedding
    img = cv2.imread(image_path)
    if img is None:
        return None
    hist = cv2.calcHist([img], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
    cv2.normalize(hist, hist)
    return hist.flatten()


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Return cosine similarity (0–1, higher = more similar)."""
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


def compare_faces(query_path: str, candidate_path: str) -> dict:
    """
    Compare two face images.
    Returns {'match': bool, 'similarity': float, 'distance': float}
    """
    if _DEEPFACE_AVAILABLE:
        try:
            result = DeepFace.verify(
                img1_path=query_path,
                img2_path=candidate_path,
                model_name=MODEL_NAME,
                detector_backend=DETECTOR,
                distance_metric=DISTANCE_METRIC,
                enforce_detection=False,
            )
            return {
                'match':      result['verified'],
                'similarity': round(1 - result['distance'], 4),
                'distance':   round(result['distance'], 4),
            }
        except Exception:
            pass

    # Fallback: histogram similarity
    emb_q = get_embedding(query_path)
    emb_c = get_embedding(candidate_path)
    if emb_q is None or emb_c is None:
        return {'match': False, 'similarity': 0.0, 'distance': 1.0}

    sim = cosine_similarity(emb_q, emb_c)
    return {
        'match':      sim >= (1 - THRESHOLD),
        'similarity': round(sim, 4),
        'distance':   round(1 - sim, 4),
    }


def search_criminal_database(query_image_path: str, criminal_image_paths: list[dict]) -> list[dict]:
    """
    Search a list of criminal image records against the query image.

    Args:
        query_image_path: absolute path to uploaded query image
        criminal_image_paths: list of {'criminal_id': int, 'image_path': str, ...}

    Returns:
        List of matched records sorted by similarity (highest first).
    """
    results = []
    for record in criminal_image_paths:
        candidate = record.get('image_path', '')
        if not candidate or not os.path.exists(candidate):
            continue
        cmp = compare_faces(query_image_path, candidate)
        if cmp['match']:
            results.append({**record, **cmp})

    results.sort(key=lambda r: r['similarity'], reverse=True)
    return results
