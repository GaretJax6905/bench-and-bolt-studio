"""SQLite persistence for repair inquiries.

Shared scaffold. Mo (slice B: queue, status, history, persistence) owns this
module going forward and may restructure it. Tom's intake slice only calls
`create_inquiry`, and the read-only queue calls `list_inquiries` / `get_inquiry`.
"""

import sqlite3
from contextlib import closing

PENDING_REVIEW = "pending_review"

# Canonical lowercase status values. The database CHECK below rejects anything else,
# so a casing mismatch ("Accepted", "PENDING_REVIEW") fails loudly instead of
# silently breaking transition lookups.
STATUSES = ("pending_review", "accepted", "declined", "completed")

STATUS_LABELS = {
    "pending_review": "Pending review",
    "accepted": "Accepted",
    "declined": "Declined",
    "completed": "Completed",
}

ALLOWED_TRANSITIONS = {
    PENDING_REVIEW: ("accepted", "declined"),
    "accepted": ("completed",),
    "declined": (),
    "completed": (),
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS inquiries (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    rider_label   TEXT    NOT NULL,
    bike_type     TEXT    NOT NULL CHECK (bike_type IN ('city', 'road', 'other')),
    problem       TEXT    NOT NULL,
    preferred_day TEXT    NOT NULL DEFAULT '',
    status        TEXT    NOT NULL DEFAULT 'pending_review'
                  CHECK (status IN ('pending_review', 'accepted', 'declined', 'completed')),
    created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS status_history (
    id INTEGER PRIMARY KEY,
    inquiry_id INTEGER NOT NULL REFERENCES inquiries(id),
    previous_status TEXT NOT NULL,
    new_status TEXT NOT NULL,
    changed_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS status_history_inquiry ON status_history(inquiry_id, id);
"""


def _connect(db_path):
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path):
    """Create the table if it does not exist yet."""
    with closing(_connect(db_path)) as conn, conn:
        conn.executescript(SCHEMA)


def create_inquiry(db_path, data):
    """Save an already-validated inquiry as Pending review and return its id."""
    with closing(_connect(db_path)) as conn, conn:
        cur = conn.execute(
            "INSERT INTO inquiries (rider_label, bike_type, problem, preferred_day, status)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                data["rider_label"],
                data["bike_type"],
                data["problem"],
                data["preferred_day"],
                PENDING_REVIEW,
            ),
        )
        return cur.lastrowid


def get_inquiry(db_path, inquiry_id):
    with closing(_connect(db_path)) as conn:
        row = conn.execute("SELECT * FROM inquiries WHERE id = ?", (inquiry_id,)).fetchone()
        return dict(row) if row else None


def list_inquiries(db_path):
    """All inquiries, created_at ascending (oldest first); id breaks same-second ties."""
    with closing(_connect(db_path)) as conn:
        rows = conn.execute("SELECT * FROM inquiries ORDER BY created_at ASC, id ASC").fetchall()
        return [dict(r) for r in rows]


def count_inquiries(db_path):
    with closing(_connect(db_path)) as conn:
        return conn.execute("SELECT COUNT(*) FROM inquiries").fetchone()[0]


def change_status(db_path, inquiry_id, target):
    """Return the HTTP outcome and save an allowed transition with its history."""
    with closing(_connect(db_path)) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute(
            "SELECT status FROM inquiries WHERE id = ?", (inquiry_id,)
        ).fetchone()
        if row is None:
            return 404
        if target not in STATUSES:
            return 400
        previous = row["status"]
        if target not in ALLOWED_TRANSITIONS[previous]:
            return 409
        conn.execute("UPDATE inquiries SET status = ? WHERE id = ?", (target, inquiry_id))
        conn.execute(
            "INSERT INTO status_history (inquiry_id, previous_status, new_status)"
            " VALUES (?, ?, ?)",
            (inquiry_id, previous, target),
        )
        return 303


def list_status_history(db_path, inquiry_id):
    with closing(_connect(db_path)) as conn:
        return conn.execute(
            "SELECT previous_status, new_status, changed_at"
            " FROM status_history WHERE inquiry_id = ? ORDER BY id",
            (inquiry_id,),
        ).fetchall()
