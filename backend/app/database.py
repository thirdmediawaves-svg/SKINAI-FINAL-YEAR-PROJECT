"""Database layer.

PostgreSQL is the project database (as in the proposal and SRS). Set DATABASE_URL, e.g.
    DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/skincare
If DATABASE_URL is not set, the app falls back to a local SQLite file so it can be demonstrated
on any laptop without installing a database server. The same SQL runs on both.

Tables follow the SRS data needs: users (with role), questionnaire answers, skin analyses, routines,
feedback, password resets, the ingredient knowledge base, an admin change log, contact messages and subscribers.
"""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from .config import DATABASE_PATH, DATABASE_URL

IS_POSTGRES = DATABASE_URL.startswith(("postgresql://", "postgres://"))

_TABLES = """
CREATE TABLE IF NOT EXISTS users (
    id              {pk},
    name            TEXT NOT NULL,
    email           TEXT NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    role            TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
    is_active       INTEGER NOT NULL DEFAULT 1,
    failed_logins   INTEGER NOT NULL DEFAULT 0,
    locked_until    TEXT,
    created_at      TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS questionnaires (
    user_id     INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    answers     TEXT NOT NULL,
    updated_at  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS analyses (
    id          {pk},
    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    skin_type   TEXT NOT NULL,
    concerns    TEXT NOT NULL,
    details     TEXT NOT NULL,
    photo_path  TEXT,
    created_at  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS routines (
    id           {pk},
    user_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    analysis_id  INTEGER REFERENCES analyses(id) ON DELETE SET NULL,
    routine      TEXT NOT NULL,
    created_at   TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ingredients (
    id           {pk},
    name         TEXT NOT NULL UNIQUE,
    category     TEXT NOT NULL,
    function     TEXT NOT NULL,
    concerns     TEXT NOT NULL,
    skin_types   TEXT NOT NULL,
    allergy_tags TEXT NOT NULL,
    conflicts    TEXT NOT NULL,
    time_of_day  TEXT NOT NULL CHECK (time_of_day IN ('AM', 'PM', 'AM/PM')),
    strength     TEXT NOT NULL DEFAULT 'gentle' CHECK (strength IN ('gentle', 'active'))
);
CREATE TABLE IF NOT EXISTS change_log (
    id         {pk},
    admin_id   INTEGER NOT NULL REFERENCES users(id),
    action     TEXT NOT NULL,
    item       TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS contact_messages (
    id         {pk},
    name       TEXT NOT NULL,
    email      TEXT NOT NULL,
    topic      TEXT NOT NULL,
    message    TEXT NOT NULL,
    is_read    INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS subscribers (
    id         {pk},
    email      TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS feedback (
    id          {pk},
    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    routine_id  INTEGER NOT NULL REFERENCES routines(id) ON DELETE CASCADE,
    rating      INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment     TEXT NOT NULL DEFAULT '',
    created_at  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS password_resets (
    id          {pk},
    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash  TEXT NOT NULL UNIQUE,
    expires_at  TEXT NOT NULL,
    used        INTEGER NOT NULL DEFAULT 0,
    delivered   TEXT NOT NULL DEFAULT 'pending',
    handover    TEXT,
    created_at  TEXT NOT NULL
)
"""
SCHEMA = _TABLES.format(pk="SERIAL PRIMARY KEY" if IS_POSTGRES else "INTEGER PRIMARY KEY AUTOINCREMENT")

JSON_COLUMNS = {"answers", "concerns", "details", "routine", "skin_types", "allergy_tags", "conflicts"}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Database:
    """Thin wrapper so the routers use one API for PostgreSQL and SQLite.
    SQL is written with '?' placeholders; they become '%s' for PostgreSQL (psycopg)."""

    def __init__(self):
        if IS_POSTGRES:
            import psycopg
            from psycopg.rows import dict_row
            self.raw = psycopg.connect(DATABASE_URL, row_factory=dict_row)
        else:
            self.raw = sqlite3.connect(DATABASE_PATH)
            self.raw.row_factory = sqlite3.Row
            self.raw.execute("PRAGMA foreign_keys = ON")

    def execute(self, sql: str, params: tuple = ()):
        if IS_POSTGRES:
            sql = sql.replace("?", "%s")
        return self.raw.execute(sql, params)

    def insert(self, sql: str, params: tuple = ()) -> int:
        """Run an INSERT and return the new row's id."""
        if IS_POSTGRES:
            return self.execute(sql + " RETURNING id", params).fetchone()["id"]
        return self.execute(sql, params).lastrowid

    def commit(self):
        self.raw.commit()

    def close(self):
        self.raw.close()


@contextmanager
def get_db():
    """Open a connection, commit on success, always close."""
    db = Database()
    try:
        yield db
        db.commit()
    finally:
        db.close()


def row_to_dict(row) -> dict | None:
    """Convert a database row to a dict and decode JSON columns."""
    if row is None:
        return None
    out = dict(row)
    for key in JSON_COLUMNS & out.keys():
        if isinstance(out[key], str):
            out[key] = json.loads(out[key])
    return out


def init_db() -> None:
    """Create tables, the default admin and the starter ingredient knowledge base."""
    from .config import DEFAULT_ADMIN_EMAIL, DEFAULT_ADMIN_PASSWORD
    from .security import hash_password
    from .seed_data import INGREDIENTS

    if not IS_POSTGRES:
        DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_db() as db:
        for statement in SCHEMA.split(";"):
            if statement.strip():
                db.execute(statement)
        if not db.execute("SELECT 1 FROM users WHERE role = 'admin'").fetchone():
            db.execute(
                "INSERT INTO users (name, email, password_hash, role, created_at) VALUES (?, ?, ?, 'admin', ?)",
                ("Administrator", DEFAULT_ADMIN_EMAIL, hash_password(DEFAULT_ADMIN_PASSWORD), now_iso()),
            )
        if not db.execute("SELECT 1 FROM ingredients").fetchone():
            for ing in INGREDIENTS:
                db.execute(
                    """INSERT INTO ingredients (name, category, function, concerns, skin_types, allergy_tags,
                       conflicts, time_of_day, strength) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (ing["name"], ing["category"], ing["function"], json.dumps(ing["concerns"]),
                     json.dumps(ing["skin_types"]), json.dumps(ing["allergy_tags"]),
                     json.dumps(ing["conflicts"]), ing["time_of_day"], ing["strength"]),
                )


def database_name() -> str:
    return "PostgreSQL" if IS_POSTGRES else "SQLite (demo mode)"
