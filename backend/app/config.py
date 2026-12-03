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
