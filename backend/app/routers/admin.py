"""Administrator features (UC-09 ingredient KB, UC-10 users). Every route requires the admin role."""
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
