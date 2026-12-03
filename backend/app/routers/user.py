"""User features: UC-03 questionnaire, UC-04 selfie analysis, UC-05 routine, UC-06 history, UC-07 photos."""
import json
import uuid

import cv2
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from ..config import ALLOWED_IMAGE_TYPES, MAX_IMAGE_MB, UPLOAD_DIR
from ..database import get_db, now_iso, row_to_dict
from ..schemas import QuestionnaireIn
from ..security import get_current_user
from ..seed_data import ALLERGY_OPTIONS
from ..services import image_quality, recommender, skin_analysis

router = APIRouter(prefix="/api", tags=["user"])


def _answers(db, user_id: int) -> dict | None:
    row = row_to_dict(db.execute("SELECT answers FROM questionnaires WHERE user_id = ?", (user_id,)).fetchone())
    return row["answers"] if row else None


@router.get("/options")
def options():
    """Allergy choices shown in the questionnaire."""
    return {"allergies": ALLERGY_OPTIONS}


# ---------------- UC-03 questionnaire ----------------
@router.get("/questionnaire")
def get_questionnaire(user: dict = Depends(get_current_user)):
    with get_db() as db:
        return {"answers": _answers(db, user["id"])}


@router.put("/questionnaire")
def save_questionnaire(body: QuestionnaireIn, user: dict = Depends(get_current_user)):
    with get_db() as db:
        db.execute(
            """INSERT INTO questionnaires (user_id, answers, updated_at) VALUES (?, ?, ?)
               ON CONFLICT(user_id) DO UPDATE SET answers = excluded.answers, updated_at = excluded.updated_at""",
            (user["id"], body.model_dump_json(), now_iso()),
        )
    return {"message": "Questionnaire saved.", "answers": body.model_dump()}


# ---------------- UC-04 selfie upload + analysis ----------------
@router.post("/analysis")
def analyze(consent: bool = Form(...), photo: UploadFile | None = File(None),
            user: dict = Depends(get_current_user)):
    with get_db() as db:
        answers = _answers(db, user["id"])
    if not answers:
        raise HTTPException(status_code=400, detail="Please complete the skin questionnaire first.")

    face, quality = None, None
    if consent:                                            # FR-05: photo only with consent
        if photo is None:
            raise HTTPException(status_code=400, detail="Please choose a photo to upload.")
        if photo.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(status_code=415, detail="Only JPG or PNG photos are accepted.")
        data = photo.file.read()
        if len(data) > MAX_IMAGE_MB * 1024 * 1024:
            raise HTTPException(status_code=413, detail=f"Photo is larger than {MAX_IMAGE_MB} MB.")
        quality = image_quality.check_and_prepare(data)    # FR-07, FR-08
        if not quality["passed"]:
            return {"accepted": False, "quality": {k: quality[k] for k in ("checks", "tips")}}
        face = quality["face"]

    profile = skin_analysis.analyze(answers, face)         # FR-09, FR-10, FR-11

    photo_name = None
    if face is not None:
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        photo_name = f"{user['id']}_{uuid.uuid4().hex[:12]}.jpg"
        cv2.imwrite(str(UPLOAD_DIR / photo_name), face)

    with get_db() as db:
        analysis_id = db.insert(
            "INSERT INTO analyses (user_id, skin_type, concerns, details, photo_path, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (user["id"], profile["skin_type"], json.dumps(profile["concerns"]), json.dumps(profile), photo_name, now_iso()),
        )

    return {"accepted": True, "analysis_id": analysis_id, "profile": profile,
            "quality": {k: quality[k] for k in ("checks", "tips")} if quality else None}


# ---------------- UC-05 routine ----------------
@router.post("/routine")
def generate_routine(user: dict = Depends(get_current_user)):
    with get_db() as db:
        answers = _answers(db, user["id"])
        latest = row_to_dict(db.execute(
            "SELECT * FROM analyses WHERE user_id = ? ORDER BY id DESC LIMIT 1", (user["id"],)).fetchone())
        if not answers or not latest:
            raise HTTPException(status_code=400, detail="Complete the questionnaire and a skin analysis first.")
        ingredients = [row_to_dict(r) for r in db.execute("SELECT * FROM ingredients").fetchall()]
        routine = recommender.build_routine(latest["details"], answers, ingredients)
        routine_id = db.insert("INSERT INTO routines (user_id, analysis_id, routine, created_at) VALUES (?, ?, ?, ?)",
                               (user["id"], latest["id"], json.dumps(routine), now_iso()))
    return {"routine_id": routine_id, "routine": routine}


# ---------------- UC-06 history ----------------
@router.get("/history")
def history(user: dict = Depends(get_current_user)):
    with get_db() as db:
        analyses = [row_to_dict(r) for r in db.execute(
            "SELECT id, skin_type, concerns, photo_path, created_at FROM analyses WHERE user_id = ? ORDER BY id DESC",
            (user["id"],)).fetchall()]
        routines = [row_to_dict(r) for r in db.execute(
            "SELECT id, analysis_id, routine, created_at FROM routines WHERE user_id = ? ORDER BY id DESC",
            (user["id"],)).fetchall()]
    for a in analyses:
        a["has_photo"] = bool(a.pop("photo_path"))
    return {"analyses": analyses, "routines": routines}


# ---------------- UC-07 delete my photos ----------------
@router.delete("/photos")
def delete_photos(user: dict = Depends(get_current_user)):
    with get_db() as db:
        rows = db.execute("SELECT photo_path FROM analyses WHERE user_id = ? AND photo_path IS NOT NULL",
                          (user["id"],)).fetchall()
        for r in rows:
            (UPLOAD_DIR / r["photo_path"]).unlink(missing_ok=True)
        db.execute("UPDATE analyses SET photo_path = NULL WHERE user_id = ?", (user["id"],))
    return {"message": f"{len(rows)} photo(s) deleted."}


# ---------------- FR-18 delete my account ----------------
@router.delete("/account")
def delete_account(user: dict = Depends(get_current_user)):
    if user["role"] == "admin":
        raise HTTPException(status_code=400, detail="The administrator account cannot be deleted here.")
    with get_db() as db:
        rows = db.execute("SELECT photo_path FROM analyses WHERE user_id = ? AND photo_path IS NOT NULL",
                          (user["id"],)).fetchall()
        for r in rows:
            (UPLOAD_DIR / r["photo_path"]).unlink(missing_ok=True)
        for table in ("routines", "analyses", "questionnaires"):        # child rows first (foreign keys)
            db.execute(f"DELETE FROM {table} WHERE user_id = ?", (user["id"],))
        db.execute("DELETE FROM users WHERE id = ?", (user["id"],))
    return {"message": "Your account and all your data have been deleted."}
