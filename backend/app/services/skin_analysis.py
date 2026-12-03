"""Skin analysis (FR-09, FR-10, FR-11).

PROTOTYPE VERSION (30% milestone)
---------------------------------
The CNN (MobileNetV2 / EfficientNet with transfer learning) is trained in the next phase
(see ml/train_skin_model.py). Until then this module produces the skin profile from:
  1. the questionnaire answers (main signal, weight 0.7), and
  2. three simple image measurements on the 224x224 face (weight 0.3):
       - shine      : share of bright, low-saturation pixels  -> oiliness signal
       - redness    : share of strongly red skin pixels        -> acne / irritation signal
       - unevenness : spread of skin brightness                -> pigmentation signal
When the trained model file exists, `analyze()` will call it instead of the image heuristics,
so the rest of the system (routine engine, API, web app) does not need to change.
"""
from __future__ import annotations

import cv2
import numpy as np

SKIN_TYPES = ["oily", "dry", "normal", "combination"]
CONCERNS = ["acne", "dryness", "pigmentation"]
Q_WEIGHT, IMG_WEIGHT = 0.7, 0.3


def image_features(face_bgr: np.ndarray | None) -> dict | None:
    """Measure shine, redness and tone unevenness on the cropped face."""
    if face_bgr is None:
        return None
    hsv = cv2.cvtColor(face_bgr, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(face_bgr, cv2.COLOR_BGR2LAB)
    ycrcb = cv2.cvtColor(face_bgr, cv2.COLOR_BGR2YCrCb)
    skin = cv2.inRange(ycrcb, (0, 133, 77), (255, 173, 127)) > 0
    if skin.sum() < 500:                      # not enough skin pixels to measure
        skin = np.ones(skin.shape, bool)
    s, v = hsv[..., 1][skin], hsv[..., 2][skin]
    a, l_ = lab[..., 1][skin].astype(float), lab[..., 0][skin].astype(float)
    shine = float(((v > 230) & (s < 60)).mean())
    redness = float((a > 155).mean())
    unevenness = float(l_.std() / 255)
    return {"shine": round(shine, 4), "redness": round(redness, 4), "unevenness": round(unevenness, 4)}


def _clip(x: float) -> float:
    return max(0.0, min(1.0, x))


def analyze(answers: dict, face_bgr: np.ndarray | None) -> dict:
    """Return skin type + concern confidences, combining questionnaire and image."""
    feel = answers.get("skin_feel", "comfortable")
    q_type = {"oily_all_over": "oily", "oily_tzone": "combination",
              "tight_dry": "dry", "comfortable": "normal"}.get(feel, "normal")
    type_scores = {t: (1.0 if t == q_type else 0.0) * Q_WEIGHT for t in SKIN_TYPES}

    level = {"never": 0.1, "sometimes": 0.5, "often": 0.85,
             "none": 0.1, "some": 0.5, "many": 0.85}
    concern_scores = {
        "acne": level.get(answers.get("breakouts", "never"), 0.1) * Q_WEIGHT,
        "dryness": max(level.get(answers.get("dry_patches", "never"), 0.1), 0.6 if q_type == "dry" else 0) * Q_WEIGHT,
        "pigmentation": level.get(answers.get("dark_spots", "none"), 0.1) * Q_WEIGHT,
    }

    feats = image_features(face_bgr)
    if feats:
        oil_img = _clip(feats["shine"] / 0.05)          # 5% shiny pixels = very oily
        type_img = {"oily": oil_img, "dry": _clip(1 - oil_img * 2) * 0.6,
                    "normal": 1 - abs(oil_img - 0.3), "combination": 1 - abs(oil_img - 0.55)}
        for t in SKIN_TYPES:
            type_scores[t] += type_img[t] * IMG_WEIGHT
        concern_scores["acne"] += _clip(feats["redness"] / 0.15) * IMG_WEIGHT
        concern_scores["dryness"] += _clip(1 - oil_img) * 0.5 * IMG_WEIGHT
        concern_scores["pigmentation"] += _clip((feats["unevenness"] - 0.05) / 0.15) * IMG_WEIGHT
    else:  # questionnaire only (photo consent refused): rescale to 0..1
        type_scores = {t: v / Q_WEIGHT for t, v in type_scores.items()}
        concern_scores = {c: v / Q_WEIGHT for c, v in concern_scores.items()}

    total = sum(type_scores.values()) or 1
    type_conf = {t: round(v / total, 2) for t, v in type_scores.items()}
    skin_type = max(type_conf, key=type_conf.get)
    concerns = {c: {"confidence": round(_clip(v), 2), "detected": _clip(v) >= 0.5} for c, v in concern_scores.items()}

    return {
        "skin_type": skin_type,
        "skin_type_confidence": type_conf,
        "concerns": concerns,
        "image_features": feats,
        "method": ("questionnaire + image measurements (prototype; CNN in next phase)" if feats
                   else "questionnaire only (no photo consent)"),
    }
