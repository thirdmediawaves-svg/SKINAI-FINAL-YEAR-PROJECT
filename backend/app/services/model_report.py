"""FR-21 / NFR-02 / NFR-03: the model accuracy report shown to the administrator.

Two sources are combined:
1. ml/models/report.json - written by ml/train_skin_model.py after the CNN is trained on the collected
   dataset (overall accuracy, confusion matrix and accuracy per Fitzpatrick type I-VI).
2. A live self-test of the rule-based recommendation engine and the ingredient knowledge base, which
   runs every time the page is opened, so the report always reflects the current knowledge base.

Until the dataset is collected and the CNN is trained, the report says so plainly instead of showing
made-up numbers: the prototype classifies skin type from the questionnaire and from image measurements
(shine, redness, unevenness) made with OpenCV.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from ..database import get_db, row_to_dict
from ..seed_data import SAMPLE_PROFILES
from . import recommender, skin_analysis

REPORT_FILE = Path(__file__).resolve().parents[3] / "ml" / "models" / "report.json"


def _cnn_section() -> dict:
    if REPORT_FILE.exists():
        try:
            data = json.loads(REPORT_FILE.read_text())
            data["status"] = "trained"
            return data
        except (OSError, ValueError):
            pass
    return {
        "status": "not trained",
        "model": "MobileNetV2 transfer learning (ml/train_skin_model.py)",
        "classes": ["combination", "dry", "normal", "oily"],
        "accuracy": None, "target": 0.80, "per_fitzpatrick": {},
        "note": ("The CNN has not been trained yet because the labelled face dataset is still being collected. "
                 "The prototype estimates skin type from the questionnaire and OpenCV image measurements. "
                 "Run ml/train_skin_model.py once the dataset is in ml/data/skin_type/ and this page will show "
                 "the test accuracy, the confusion matrix and the accuracy per Fitzpatrick type."),
    }


def _engine_selftest() -> dict:
    """Run the recommender on the built-in sample profiles and check the safety rules hold."""
    with get_db() as db:
        ingredients = [row_to_dict(r) for r in db.execute("SELECT * FROM ingredients").fetchall()]
    by_name = {i["name"]: i for i in ingredients}
    checks = {"profiles": 0, "allergy_violations": 0, "conflict_violations": 0, "missing_sunscreen": 0,
              "missing_cleanser": 0, "order_errors": 0}
    timings = []
    for sample in SAMPLE_PROFILES:
        answers = sample["answers"]
        t0 = time.perf_counter()
        profile = skin_analysis.analyze(answers, None)
        routine = recommender.build_routine(profile, answers, ingredients)
        timings.append(time.perf_counter() - t0)
        checks["profiles"] += 1
        for slot in ("AM", "PM"):
            names = [s["name"] for s in routine[slot]]
            chosen = [by_name[n] for n in names if n in by_name]
            # allergy rule (FR-13)
            for ing in chosen:
                if set(ing["allergy_tags"]) & set(answers.get("allergies", [])):
                    checks["allergy_violations"] += 1
            # conflict rule (FR-13)
            for i, a in enumerate(chosen):
                for b in chosen[i + 1:]:
                    if b["name"] in a["conflicts"] or a["name"] in b["conflicts"]:
                        checks["conflict_violations"] += 1
            # order rule (FR-14)
            order = [recommender.STEP_ORDER[s["step"]] for s in routine[slot]]
            if order != sorted(order):
                checks["order_errors"] += 1
            if "cleanser" not in [s["step"] for s in routine[slot]]:
                checks["missing_cleanser"] += 1
        if "sunscreen" not in [s["step"] for s in routine["AM"]]:
            checks["missing_sunscreen"] += 1
    checks["passed"] = all(checks[k] == 0 for k in ("allergy_violations", "conflict_violations", "missing_sunscreen",
                                                     "missing_cleanser", "order_errors"))
    checks["avg_engine_ms"] = round(1000 * sum(timings) / max(1, len(timings)), 1)
    checks["max_engine_ms"] = round(1000 * max(timings), 1) if timings else 0
    kb = {
        "ingredients": len(ingredients),
        "active": sum(1 for i in ingredients if i["strength"] == "active"),
        "conflict_pairs": sum(len(i["conflicts"]) for i in ingredients),
        "categories": sorted({i["category"] for i in ingredients}),
        "concerns_covered": sorted({c for i in ingredients for c in i["concerns"]}),
    }
    return {"checks": checks, "knowledge_base": kb}


def report() -> dict:
    return {"cnn": _cnn_section(), "engine": _engine_selftest()}
