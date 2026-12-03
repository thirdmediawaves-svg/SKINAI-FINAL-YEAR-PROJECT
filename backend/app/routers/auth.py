"""UC-01 Login, UC-02 Register and password reset (FR-01, FR-02, FR-03)."""
import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException

from ..config import LOCK_MINUTES, MAX_FAILED_LOGINS, PUBLIC_URL, RESET_TOKEN_HOURS
from ..database import get_db, now_iso, row_to_dict
from ..schemas import ForgotIn, LoginIn, RegisterIn, ResetIn
from ..security import create_token, get_current_user, hash_password, verify_password
from ..services import mailer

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


# ---------------- FR-03 forgot / reset password ----------------
def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


@router.post("/forgot-password")
def forgot_password(body: ForgotIn):
    """Step 1: create a one-time reset token (stored hashed, valid 2 hours) and email the link.
    The answer is the same whether or not the email exists, so accounts cannot be guessed."""
    generic = {"message": "If that email is registered, a reset link has been prepared. "
                          "Check your inbox, or ask the administrator for the link."}
    with get_db() as db:
        user = row_to_dict(db.execute("SELECT id, name, email FROM users WHERE email = ? AND is_active = 1",
                                      (body.email,)).fetchone())
        if not user:
            return generic
        token = secrets.token_urlsafe(32)
        expires = (datetime.now(timezone.utc) + timedelta(hours=RESET_TOKEN_HOURS)).isoformat(timespec="seconds")
        link = f"{PUBLIC_URL}/reset-password?token={token}"
        sent = mailer.send_reset_email(user["email"], user["name"], link)
        db.execute("UPDATE password_resets SET used = 1 WHERE user_id = ? AND used = 0", (user["id"],))
        # The token is stored hashed. When no email service is configured, the plain link is kept in
        # 'handover' so the administrator can pass it to the user; it is wiped as soon as it is used.
        db.execute(
            "INSERT INTO password_resets (user_id, token_hash, expires_at, delivered, handover, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user["id"], _token_hash(token), expires, "email" if sent else "admin", None if sent else link, now_iso()),
        )
    return generic


@router.get("/reset-password/check")
def reset_check(token: str):
    """Tell the reset page whether the token in the link is still valid."""
    with get_db() as db:
        row = row_to_dict(db.execute("SELECT expires_at, used FROM password_resets WHERE token_hash = ?",
                                     (_token_hash(token),)).fetchone())
    valid = bool(row) and not row["used"] and datetime.fromisoformat(row["expires_at"]) > datetime.now(timezone.utc)
    return {"valid": valid}


@router.post("/reset-password")
def reset_password(body: ResetIn):
    """Step 2: set the new password if the token is valid, unused and not expired."""
    with get_db() as db:
        row = row_to_dict(db.execute("SELECT * FROM password_resets WHERE token_hash = ?",
                                     (_token_hash(body.token),)).fetchone())
        if not row or row["used"] or datetime.fromisoformat(row["expires_at"]) <= datetime.now(timezone.utc):
            raise HTTPException(status_code=400, detail="This reset link is invalid or has expired. Request a new one.")
        db.execute("UPDATE users SET password_hash = ?, failed_logins = 0, locked_until = NULL WHERE id = ?",
                   (hash_password(body.password), row["user_id"]))
        db.execute("UPDATE password_resets SET used = 1, handover = NULL WHERE id = ?", (row["id"],))
    return {"message": "Password changed. You can log in with the new password now."}
