"""Password hashing, JWT tokens and role-based access control (FR-02, FR-21, NFR-04)."""
import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, Request

from .config import JWT_ALGORITHM, JWT_SECRET, TOKEN_HOURS
from .database import get_db, row_to_dict

try:  # bcrypt is the algorithm named in the SRS
    import bcrypt
except ImportError:  # pragma: no cover - only when bcrypt is not installed
    bcrypt = None


# ---------------- passwords ----------------
def hash_password(password: str) -> str:
    """Return a one-way hash. bcrypt is used; PBKDF2 is only a fallback if bcrypt is missing."""
    if bcrypt:
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return f"pbkdf2${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    if stored.startswith("pbkdf2$"):
        _, salt_hex, digest_hex = stored.split("$")
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 200_000)
        return hmac.compare_digest(digest.hex(), digest_hex)
    if not bcrypt:
        return False
    return bcrypt.checkpw(password.encode(), stored.encode())


# ---------------- tokens ----------------
def create_token(user: dict) -> str:
    """JWT that carries the user id and ROLE, so the backend can enforce access per request."""
    payload = {
        "sub": str(user["id"]),
        "role": user["role"],
        "exp": datetime.now(timezone.utc) + timedelta(hours=TOKEN_HOURS),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def get_current_user(request: Request) -> dict:
    """Dependency: read 'Authorization: Bearer <token>' and return the logged-in user."""
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Please log in first.")
    try:
        payload = jwt.decode(header[7:], JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Session expired. Please log in again.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid session. Please log in again.")
    with get_db() as db:
        user = row_to_dict(db.execute(
            "SELECT id, name, email, role, is_active FROM users WHERE id = ?", (int(payload["sub"]),)
        ).fetchone())
    if not user or not user["is_active"]:
        raise HTTPException(status_code=401, detail="Account not found or deactivated.")
    return user


def require_admin(user: dict = Depends(get_current_user)) -> dict:
    """Dependency for admin pages: only accounts with the Administrator role pass (FR-21)."""
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Administrator access only.")
    return user
