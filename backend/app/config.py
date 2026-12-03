"""Central settings for the backend.

Values can be overridden with environment variables, so nothing secret is hard-coded
in a real deployment.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent          # .../backend

# PostgreSQL connection string (main database, as in the proposal), e.g.
#   postgresql://postgres:yourpassword@localhost:5432/skincare
# Leave empty to run in SQLite demo mode (no database server needed).
DATABASE_URL = os.getenv("DATABASE_URL", "")

# SQLite file used only in demo mode.
DATABASE_PATH = Path(os.getenv("SKINCARE_DB", BASE_DIR / "skincare.db"))

# Where accepted (cropped, resized) face photos are stored.
UPLOAD_DIR = Path(os.getenv("SKINCARE_UPLOADS", BASE_DIR / "uploads"))

# JWT settings. CHANGE the secret before any real deployment.
JWT_SECRET = os.getenv("SKINCARE_JWT_SECRET", "change-this-secret-before-deployment")
JWT_ALGORITHM = "HS256"
TOKEN_HOURS = 8

# Login protection (FR-02, NFR-04): lock an account after 3 wrong passwords for 15 minutes.
MAX_FAILED_LOGINS = 3
LOCK_MINUTES = 15

# Default administrator created on first start (UC-01: admins do not self-register).
DEFAULT_ADMIN_EMAIL = os.getenv("SKINCARE_ADMIN_EMAIL", "admin@skincare.local")
DEFAULT_ADMIN_PASSWORD = os.getenv("SKINCARE_ADMIN_PASSWORD", "Admin@123")

# Photo rules (FR-06, FR-07).
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png"}
MAX_IMAGE_MB = 8
MODEL_INPUT_SIZE = 224          # MobileNetV2 / EfficientNet input size

# Public address of the website, used in password-reset links (FR-03). Render sets RENDER_EXTERNAL_URL itself.
PUBLIC_URL = (os.getenv("SKINCARE_PUBLIC_URL") or os.getenv("RENDER_EXTERNAL_URL") or "http://127.0.0.1:8000").rstrip("/")

# Optional email settings for password-reset mails (FR-03). If SMTP_HOST is empty, no email is sent and the
# administrator can hand the reset link to the user from the admin dashboard instead.
SMTP_HOST = os.getenv("SKINCARE_SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SKINCARE_SMTP_PORT", "587"))
SMTP_USER = os.getenv("SKINCARE_SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SKINCARE_SMTP_PASSWORD", "")
SMTP_FROM = os.getenv("SKINCARE_SMTP_FROM", SMTP_USER or "noreply@skinai.local")
RESET_TOKEN_HOURS = 2

# Optional large language model for routine explanations (FR-15). Leave the key empty and the system uses its
# built-in template explanations (NFR-08: the routine must still appear when the LLM is unavailable).
LLM_API_KEY = os.getenv("SKINCARE_LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("SKINCARE_LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
LLM_MODEL = os.getenv("SKINCARE_LLM_MODEL", "gpt-4o-mini")
LLM_TIMEOUT_SECONDS = 8
