"""Public website endpoints (no login): ingredient library, site stats, live engine demo, contact form, newsletter."""
from fastapi import APIRouter, HTTPException

from ..database import get_db, now_iso, row_to_dict
from ..schemas import ContactIn, DemoIn, NewsletterIn
from ..seed_data import ALLERGY_OPTIONS
from ..services import recommender

router = APIRouter(prefix="/api/public", tags=["public"])


@router.get("/ingredients")
def ingredient_library():
    """Read-only ingredient library shown on the public website."""
    with get_db() as db:
        rows = [row_to_dict(r) for r in db.execute(
            """SELECT id, name, category, function, concerns, skin_types, allergy_tags, conflicts, time_of_day, strength
               FROM ingredients ORDER BY category, name""").fetchall()]
    return {"ingredients": rows, "allergy_labels": ALLERGY_OPTIONS}


@router.get("/stats")
def site_stats():
    with get_db() as db:
        def count(sql: str) -> int:
            return db.execute(sql).fetchone()["n"]
        return {
            "ingredients": count("SELECT COUNT(*) AS n FROM ingredients"),
            "routines": count("SELECT COUNT(*) AS n FROM routines"),
            "users": count("SELECT COUNT(*) AS n FROM users WHERE role = 'user'"),
        }


@router.post("/contact", status_code=201)
def contact(body: ContactIn):
    with get_db() as db:
        db.execute("INSERT INTO contact_messages (name, email, topic, message, created_at) VALUES (?, ?, ?, ?, ?)",
                   (body.name.strip(), body.email, body.topic, body.message.strip(), now_iso()))
    return {"message": "Thank you! Your message has been received. The team will reply by email."}


@router.post("/newsletter", status_code=201)
def newsletter(body: NewsletterIn):
    with get_db() as db:
        if db.execute("SELECT 1 FROM subscribers WHERE email = ?", (body.email,)).fetchone():
            raise HTTPException(status_code=409, detail="This email is already subscribed.")
        db.execute("INSERT INTO subscribers (email, created_at) VALUES (?, ?)", (body.email, now_iso()))
    return {"message": "Subscribed! You'll receive our skincare tips."}


@router.post("/demo-routine")
def demo_routine(body: DemoIn):
    """Runs the real recommendation engine on a made-up skin profile so visitors can try it before signing up."""
    profile = {"skin_type": body.skin_type,
               "concerns": {c: {"confidence": 0.75 if c in body.concerns else 0.15, "detected": c in body.concerns}
                            for c in ("acne", "dryness", "pigmentation")}}
    answers = {"allergies": [a for a in body.allergies if a in ALLERGY_OPTIONS], "sensitive": body.sensitive,
               "pregnant": body.pregnant, "budget": body.budget}
    with get_db() as db:
        ingredients = [row_to_dict(r) for r in db.execute("SELECT * FROM ingredients").fetchall()]
    return recommender.build_routine(profile, answers, ingredients)
