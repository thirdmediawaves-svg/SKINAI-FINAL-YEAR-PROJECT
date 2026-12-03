"""Administrator features (UC-09 ingredient KB, UC-10 users, UC-11 feedback and model report).
Every route requires the admin role (FR-20, FR-21)."""
import json

from fastapi import APIRouter, Depends, HTTPException

from ..database import get_db, now_iso, row_to_dict
from ..schemas import IngredientIn, ReadIn, UserStatusIn
from ..security import require_admin

router = APIRouter(prefix="/api/admin", tags=["admin"])


def _log(db, admin: dict, action: str, item: str) -> None:
    db.execute("INSERT INTO change_log (admin_id, action, item, created_at) VALUES (?, ?, ?, ?)",
               (admin["id"], action, item, now_iso()))


def _values(body: IngredientIn) -> tuple:
    return (body.name.strip(), body.category, body.function.strip(), json.dumps(body.concerns),
            json.dumps(body.skin_types), json.dumps(body.allergy_tags), json.dumps(body.conflicts),
            body.time_of_day, body.strength)


@router.get("/stats")
def stats(admin: dict = Depends(require_admin)):
    with get_db() as db:
        def count(table: str, where: str = "") -> int:
            return db.execute(f"SELECT COUNT(*) AS n FROM {table} {where}").fetchone()["n"]
        return {
            "users": count("users", "WHERE role = 'user'"),
            "ingredients": count("ingredients"),
            "analyses": count("analyses"),
            "routines": count("routines"),
            "messages": count("contact_messages", "WHERE is_read = 0"),
            "subscribers": count("subscribers"),
            "feedback": count("feedback"),
            "avg_rating": (db.execute("SELECT AVG(rating) AS a FROM feedback").fetchone()["a"] or 0),
        }


# ---------------- UC-09 ingredient knowledge base ----------------
@router.get("/ingredients")
def list_ingredients(admin: dict = Depends(require_admin)):
    with get_db() as db:
        return [row_to_dict(r) for r in db.execute("SELECT * FROM ingredients ORDER BY category, name").fetchall()]


@router.post("/ingredients", status_code=201)
def add_ingredient(body: IngredientIn, admin: dict = Depends(require_admin)):
    with get_db() as db:
        if db.execute("SELECT 1 FROM ingredients WHERE lower(name) = lower(?)", (body.name.strip(),)).fetchone():
            raise HTTPException(status_code=409, detail="An ingredient with this name already exists.")
        new_id = db.insert("""INSERT INTO ingredients (name, category, function, concerns, skin_types, allergy_tags,
                              conflicts, time_of_day, strength) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""", _values(body))
        _log(db, admin, "add ingredient", body.name)
        return row_to_dict(db.execute("SELECT * FROM ingredients WHERE id = ?", (new_id,)).fetchone())


@router.put("/ingredients/{ingredient_id}")
def update_ingredient(ingredient_id: int, body: IngredientIn, admin: dict = Depends(require_admin)):
    with get_db() as db:
        if not db.execute("SELECT 1 FROM ingredients WHERE id = ?", (ingredient_id,)).fetchone():
            raise HTTPException(status_code=404, detail="Ingredient not found.")
        if db.execute("SELECT 1 FROM ingredients WHERE lower(name) = lower(?) AND id != ?",
                      (body.name.strip(), ingredient_id)).fetchone():
            raise HTTPException(status_code=409, detail="Another ingredient already has this name.")
        db.execute("""UPDATE ingredients SET name=?, category=?, function=?, concerns=?, skin_types=?, allergy_tags=?,
                      conflicts=?, time_of_day=?, strength=? WHERE id = ?""", (*_values(body), ingredient_id))
        _log(db, admin, "edit ingredient", body.name)
        return row_to_dict(db.execute("SELECT * FROM ingredients WHERE id = ?", (ingredient_id,)).fetchone())


@router.delete("/ingredients/{ingredient_id}")
def delete_ingredient(ingredient_id: int, admin: dict = Depends(require_admin)):
    with get_db() as db:
        row = db.execute("SELECT name FROM ingredients WHERE id = ?", (ingredient_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Ingredient not found.")
        db.execute("DELETE FROM ingredients WHERE id = ?", (ingredient_id,))
        _log(db, admin, "delete ingredient", row["name"])
    return {"message": f"Deleted {row['name']}."}


# ---------------- UC-10 users ----------------
@router.get("/users")
def list_users(admin: dict = Depends(require_admin)):
    with get_db() as db:
        return [row_to_dict(r) for r in db.execute(
            """SELECT u.id, u.name, u.email, u.role, u.is_active, u.created_at,
                      (SELECT COUNT(*) FROM analyses a WHERE a.user_id = u.id) AS analyses
               FROM users u ORDER BY u.id""").fetchall()]


@router.patch("/users/{user_id}")
def set_user_status(user_id: int, body: UserStatusIn, admin: dict = Depends(require_admin)):
    if user_id == admin["id"]:
        raise HTTPException(status_code=400, detail="You cannot deactivate your own account.")
    with get_db() as db:
        row = db.execute("SELECT email FROM users WHERE id = ?", (user_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="User not found.")
        db.execute("UPDATE users SET is_active = ? WHERE id = ?", (int(body.is_active), user_id))
        _log(db, admin, "activate user" if body.is_active else "deactivate user", row["email"])
    return {"message": "User updated."}


@router.get("/change-log")
def change_log(admin: dict = Depends(require_admin)):
    with get_db() as db:
        return [row_to_dict(r) for r in db.execute(
            """SELECT c.action, c.item, c.created_at, u.email AS admin FROM change_log c
               JOIN users u ON u.id = c.admin_id ORDER BY c.id DESC LIMIT 50""").fetchall()]


# ---------------- website: contact messages + newsletter ----------------
@router.get("/messages")
def list_messages(admin: dict = Depends(require_admin)):
    with get_db() as db:
        return [row_to_dict(r) for r in db.execute("SELECT * FROM contact_messages ORDER BY id DESC").fetchall()]


@router.patch("/messages/{message_id}")
def mark_message(message_id: int, body: ReadIn, admin: dict = Depends(require_admin)):
    with get_db() as db:
        if not db.execute("SELECT 1 FROM contact_messages WHERE id = ?", (message_id,)).fetchone():
            raise HTTPException(status_code=404, detail="Message not found.")
        db.execute("UPDATE contact_messages SET is_read = ? WHERE id = ?", (int(body.is_read), message_id))
    return {"message": "Updated."}


@router.delete("/messages/{message_id}")
def delete_message(message_id: int, admin: dict = Depends(require_admin)):
    with get_db() as db:
        db.execute("DELETE FROM contact_messages WHERE id = ?", (message_id,))
        _log(db, admin, "delete message", f"#{message_id}")
    return {"message": "Message deleted."}


@router.get("/subscribers")
def list_subscribers(admin: dict = Depends(require_admin)):
    with get_db() as db:
        return [row_to_dict(r) for r in db.execute("SELECT * FROM subscribers ORDER BY id DESC").fetchall()]


# ---------------- UC-11 feedback (FR-21) ----------------
@router.get("/feedback")
def list_feedback(admin: dict = Depends(require_admin)):
    with get_db() as db:
        rows = [row_to_dict(r) for r in db.execute(
            """SELECT f.id, f.rating, f.comment, f.created_at, f.routine_id, u.name AS user_name, u.email
               FROM feedback f JOIN users u ON u.id = f.user_id ORDER BY f.id DESC LIMIT 200""").fetchall()]
        dist = {str(i): 0 for i in range(1, 6)}
        for r in db.execute("SELECT rating, COUNT(*) AS n FROM feedback GROUP BY rating").fetchall():
            dist[str(r["rating"])] = r["n"]
    avg = round(sum(int(k) * v for k, v in dist.items()) / max(1, sum(dist.values())), 2)
    return {"feedback": rows, "distribution": dist, "average": avg, "count": sum(dist.values())}


# ---------------- UC-11 model accuracy report (FR-21, NFR-02, NFR-03) ----------------
@router.get("/model-report")
def model_report(admin: dict = Depends(require_admin)):
    """Accuracy of the skin-type model on the held-out test set, overall and per Fitzpatrick type,
    plus live usage figures from the database."""
    from ..services.model_report import report
    with get_db() as db:
        usage = {
            "analyses": db.execute("SELECT COUNT(*) AS n FROM analyses").fetchone()["n"],
            "with_photo": db.execute("SELECT COUNT(*) AS n FROM analyses WHERE photo_path IS NOT NULL").fetchone()["n"],
            "skin_types": {r["skin_type"]: r["n"] for r in db.execute(
                "SELECT skin_type, COUNT(*) AS n FROM analyses GROUP BY skin_type").fetchall()},
        }
    return {**report(), "usage": usage}


# ---------------- FR-03 reset links waiting for hand-over (no email service configured) ----------------
@router.get("/reset-links")
def reset_links(admin: dict = Depends(require_admin)):
    with get_db() as db:
        rows = [row_to_dict(r) for r in db.execute(
            """SELECT p.id, p.handover AS link, p.expires_at, p.created_at, u.name, u.email FROM password_resets p
               JOIN users u ON u.id = p.user_id WHERE p.used = 0 AND p.handover IS NOT NULL AND p.expires_at > ?
               ORDER BY p.id DESC""", (now_iso(),)).fetchall()]
    return {"links": rows}
