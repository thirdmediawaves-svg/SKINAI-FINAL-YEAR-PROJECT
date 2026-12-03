"""Photo quality check and pre-processing with OpenCV (FR-07, FR-08).

Steps: decode -> size check -> lighting check -> blur check -> face detection
       -> crop the face with a margin -> resize to 224 x 224 (CNN input size).
"""
from __future__ import annotations

import os

import cv2
import numpy as np

from ..config import MODEL_INPUT_SIZE

MIN_SIDE = 200          # pixels
DARK_LIMIT = 60         # mean grey level below this = too dark
BRIGHT_LIMIT = 215      # mean grey level above this = over-exposed
BLUR_LIMIT = 60.0       # variance of the Laplacian below this = blurry
MIN_FACE_SHARE = 0.06   # face must cover at least 6% of the photo

_cascade = None


def _face_detector():
    """Load OpenCV's built-in Haar cascade once (ships with the opencv-python package)."""
    global _cascade
    if _cascade is None:
        base = getattr(getattr(cv2, "data", None), "haarcascades", "") or ""
        path = os.path.join(base, "haarcascade_frontalface_default.xml")
        cascade = cv2.CascadeClassifier(path) if os.path.exists(path) else None
        _cascade = cascade if cascade is not None and not cascade.empty() else False
    return _cascade or None


def _skin_mask(img_bgr: np.ndarray) -> np.ndarray:
    """Rough skin-colour mask in YCrCb space (used as a fallback and for skin measurements)."""
    ycrcb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2YCrCb)
    return cv2.inRange(ycrcb, (0, 133, 77), (255, 173, 127))


def _check(name: str, passed: bool, value, message: str) -> dict:
    return {"name": name, "passed": bool(passed), "value": value, "message": message}


def check_and_prepare(image_bytes: bytes) -> dict:
    """Run every quality check. Returns checks, tips and (if all passed) the 224x224 face image."""
    data = np.frombuffer(image_bytes, dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
        return {"passed": False, "checks": [_check("File", False, None, "Not a readable JPG or PNG image.")],
                "tips": ["Upload a JPG or PNG photo."], "face": None}

    checks, tips = [], []
    h, w = img.shape[:2]

    # 1) size
    ok = min(h, w) >= MIN_SIDE
    checks.append(_check("Resolution", ok, f"{w}x{h}", "Good size." if ok else "Photo is too small."))
    if not ok:
        tips.append(f"Use a photo at least {MIN_SIDE}x{MIN_SIDE} pixels.")

    # work on a standard width so thresholds behave the same for every camera
    scale = 600 / w
    work = cv2.resize(img, (600, max(1, int(h * scale))))
    grey = cv2.cvtColor(work, cv2.COLOR_BGR2GRAY)

    # 2) lighting
    brightness = float(grey.mean())
    if brightness < DARK_LIMIT:
        checks.append(_check("Lighting", False, round(brightness, 1), "Too dark."))
        tips.append("Face a window or a bright light.")
    elif brightness > BRIGHT_LIMIT:
        checks.append(_check("Lighting", False, round(brightness, 1), "Too bright / over-exposed."))
        tips.append("Avoid direct flash or strong sunlight on the face.")
    else:
        checks.append(_check("Lighting", True, round(brightness, 1), "Good lighting."))

    # 3) sharpness
    sharpness = float(cv2.Laplacian(grey, cv2.CV_64F).var())
    ok = sharpness >= BLUR_LIMIT
    checks.append(_check("Sharpness", ok, round(sharpness, 1), "Sharp enough." if ok else "Photo is blurry."))
    if not ok:
        tips.append("Hold the camera still and tap to focus on your face.")

    # 4) face detection
    face_box = None
    detector = _face_detector()
    if detector is not None:
        faces = detector.detectMultiScale(grey, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80))
        if len(faces):
            x, y, fw, fh = max(faces, key=lambda f: f[2] * f[3])
            face_box = tuple(int(v / scale) for v in (x, y, fw, fh))
        method = "Haar cascade"
    else:  # fallback: largest skin-coloured region
        mask = _skin_mask(work)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            x, y, fw, fh = cv2.boundingRect(max(contours, key=cv2.contourArea))
            if fw * fh > 0.04 * work.shape[0] * work.shape[1]:
                face_box = tuple(int(v / scale) for v in (x, y, fw, fh))
        method = "skin-region fallback"

    if face_box is None:
        checks.append(_check("Face detected", False, method, "No face found."))
        tips.append("Look straight at the camera with your whole face visible.")
    else:
        share = face_box[2] * face_box[3] / (w * h)
        ok = share >= MIN_FACE_SHARE
        checks.append(_check("Face detected", ok, f"{share:.0%} of photo",
                             "Face found." if ok else "Face is too small in the photo."))
        if not ok:
            tips.append("Move closer so your face fills most of the photo.")

    passed = all(c["passed"] for c in checks)
    face = None
    if passed:
        x, y, fw, fh = face_box
        m = int(0.15 * max(fw, fh))                       # 15% margin around the face
        x0, y0 = max(0, x - m), max(0, y - m)
        x1, y1 = min(w, x + fw + m), min(h, y + fh + m)
        face = cv2.resize(img[y0:y1, x0:x1], (MODEL_INPUT_SIZE, MODEL_INPUT_SIZE), interpolation=cv2.INTER_AREA)

    return {"passed": passed, "checks": checks, "tips": tips, "face": face}
