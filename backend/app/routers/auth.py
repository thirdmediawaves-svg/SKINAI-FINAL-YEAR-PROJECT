"""UC-01 Login and UC-02 Register (FR-01, FR-02)."""
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException

from ..config import LOCK_MINUTES, MAX_FAILED_LOGINS
from ..database import get_db, now_iso, row_to_dict
from ..schemas import LoginIn, RegisterIn
from ..security import create_token, get_current_user, hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", status_code=201)
def register(body: RegisterIn):
    """Create a normal user account. Admin accounts are never created here."""
    with get_db() as db:
        if db.execute("SELECT 1 FROM users WHERE email = ?", (body.email,)).fetchone():
            raise HTTPException(status_code=409, detail="This email is already registered.")
        db.execute(
            "INSERT INTO users (name, email, password_hash, role, created_at) VALUES (?, ?, ?, 'user', ?)",
            (body.name.strip(), body.email, hash_password(body.password), now_iso()),
        )
    return {"message": "Account created. Please log in."}


@router.post("/login")
def login(body: LoginIn):
    """Shared login for users AND the administrator; the response tells the app which dashboard to open."""
    email = body.email.strip().lower()
    with get_db() as db:
        user = row_to_dict(db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone())
        if not user:
            raise HTTPException(status_code=401, detail="Wrong email or password.")
        if not user["is_active"]:
            raise HTTPException(status_code=403, detail="This account has been deactivated by the administrator.")

        now = datetime.now(timezone.utc)
        if user["locked_until"] and datetime.fromisoformat(user["locked_until"]) > now:
            minutes = int((datetime.fromisoformat(user["locked_until"]) - now).total_seconds() // 60) + 1
            raise HTTPException(status_code=423, detail=f"Too many wrong attempts. Try again in {minutes} minute(s).")

        if not verify_password(body.password, user["password_hash"]):
            failed = user["failed_logins"] + 1
            locked = (now + timedelta(minutes=LOCK_MINUTES)).isoformat() if failed >= MAX_FAILED_LOGINS else None
            db.execute("UPDATE users SET failed_logins = ?, locked_until = ? WHERE id = ?",
                       (0 if locked else failed, locked, user["id"]))
            db.commit()   # save the counter BEFORE raising, otherwise the error would undo it
            if locked:
                raise HTTPException(status_code=423, detail=f"Account locked for {LOCK_MINUTES} minutes after "
                                                             f"{MAX_FAILED_LOGINS} wrong attempts.")
            left = MAX_FAILED_LOGINS - failed
            raise HTTPException(status_code=401, detail=f"Wrong email or password. {left} attempt(s) left.")

        db.execute("UPDATE users SET failed_logins = 0, locked_until = NULL WHERE id = ?", (user["id"],))

    return {
        "token": create_token(user),
        "user": {"id": user["id"], "name": user["name"], "email": user["email"], "role": user["role"]},
        "dashboard": "admin" if user["role"] == "admin" else "user",
    }


@router.get("/me")
def me(user: dict = Depends(get_current_user)):
    return user
