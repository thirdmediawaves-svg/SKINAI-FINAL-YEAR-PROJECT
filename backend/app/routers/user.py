"""User features: UC-03 questionnaire, UC-04 selfie analysis, UC-05 routine, UC-06 history, UC-07 photos,
FR-17 progress comparison, FR-18 profile, FR-19 feedback."""
import json
import uuid

import cv2
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from ..config import ALLOWED_IMAGE_TYPES, MAX_IMAGE_MB, UPLOAD_DIR
from ..database import get_db, now_iso, row_to_dict
from ..schemas import FeedbackIn, PasswordChangeIn, ProfileIn, QuestionnaireIn
from ..security import get_current_user, hash_password, verify_password
from ..seed_data import ALLERGY_OPTIONS
from ..services import explainer, image_quality, recommender, skin_analysis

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
        routine = explainer.add_explanations(recommender.build_routine(latest["details"], answers, ingredients))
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
        ratings = {r["routine_id"]: r["rating"] for r in db.execute(
            "SELECT routine_id, rating FROM feedback WHERE user_id = ?", (user["id"],)).fetchall()}
    for a in analyses:
        a["has_photo"] = bool(a.pop("photo_path"))
    for r in routines:
        r["rating"] = ratings.get(r["id"])
    return {"analyses": analyses, "routines": routines}


# ---------------- FR-17 compare two analyses (progress over time) ----------------
@router.get("/history/compare")
def compare(first: int, second: int, user: dict = Depends(get_current_user)):
    """Side-by-side comparison of two saved analyses: skin type, each concern's confidence and the change."""
    with get_db() as db:
        rows = {}
        for aid in (first, second):
            row = row_to_dict(db.execute("SELECT id, skin_type, concerns, details, photo_path, created_at FROM analyses "
                                         "WHERE id = ? AND user_id = ?", (aid, user["id"])).fetchone())
            if not row:
                raise HTTPException(status_code=404, detail="Analysis not found.")
            rows[aid] = row
    a, b = rows[first], rows[second]
    if a["created_at"] > b["created_at"]:                       # always show the older one first
        a, b = b, a
    names = sorted(set(a["concerns"]) | set(b["concerns"]))
    concerns = []
    for n in names:
        before = a["concerns"].get(n, {}).get("confidence", 0)
        after = b["concerns"].get(n, {}).get("confidence", 0)
        concerns.append({"concern": n, "before": before, "after": after, "change": round(after - before, 2)})
    improved = sum(1 for c in concerns if c["change"] < -0.05)
    worse = sum(1 for c in concerns if c["change"] > 0.05)
    summary = ("Your skin looks better in the newer analysis." if improved > worse else
               "Some concerns are stronger in the newer analysis; keep the routine consistent and re-check in 4 weeks."
               if worse > improved else "No clear change between the two analyses.")
    return {
        "before": {"id": a["id"], "skin_type": a["skin_type"], "created_at": a["created_at"], "has_photo": bool(a["photo_path"])},
        "after": {"id": b["id"], "skin_type": b["skin_type"], "created_at": b["created_at"], "has_photo": bool(b["photo_path"])},
        "concerns": concerns, "summary": summary,
    }


# ---------------- FR-19 feedback and rating ----------------
@router.post("/feedback", status_code=201)
def give_feedback(body: FeedbackIn, user: dict = Depends(get_current_user)):
    with get_db() as db:
        if not db.execute("SELECT 1 FROM routines WHERE id = ? AND user_id = ?", (body.routine_id, user["id"])).fetchone():
            raise HTTPException(status_code=404, detail="Routine not found.")
        db.execute("DELETE FROM feedback WHERE routine_id = ? AND user_id = ?", (body.routine_id, user["id"]))
        db.execute("INSERT INTO feedback (user_id, routine_id, rating, comment, created_at) VALUES (?, ?, ?, ?, ?)",
                   (user["id"], body.routine_id, body.rating, body.comment.strip(), now_iso()))
    return {"message": "Thank you for your feedback.", "rating": body.rating}


# ---------------- FR-18 edit profile / change password ----------------
@router.put("/profile")
def update_profile(body: ProfileIn, user: dict = Depends(get_current_user)):
    with get_db() as db:
        db.execute("UPDATE users SET name = ? WHERE id = ?", (body.name.strip(), user["id"]))
    return {"message": "Profile updated.", "user": {**user, "name": body.name.strip()}}


@router.put("/password")
def change_password(body: PasswordChangeIn, user: dict = Depends(get_current_user)):
    with get_db() as db:
        row = db.execute("SELECT password_hash FROM users WHERE id = ?", (user["id"],)).fetchone()
        if not verify_password(body.current_password, row["password_hash"]):
            raise HTTPException(status_code=400, detail="Current password is wrong.")
        db.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(body.new_password), user["id"]))
    return {"message": "Password changed."}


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
        for table in ("feedback", "password_resets", "routines", "analyses", "questionnaires"):  # child rows first
            db.execute(f"DELETE FROM {table} WHERE user_id = ?", (user["id"],))
        db.execute("DELETE FROM users WHERE id = ?", (user["id"],))
    return {"message": "Your account and all your data have been deleted."}
