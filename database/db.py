"""SQLite data layer for Spendly.

Provides:
    get_db()   — returns a SQLite connection with row_factory and FK enforcement
    init_db()  — creates all tables using CREATE TABLE IF NOT EXISTS (idempotent)
    seed_db()  — inserts demo data for development (only once)
"""

import os
import sqlite3
from datetime import datetime

from werkzeug.security import generate_password_hash, check_password_hash

# Project root = parent of this file's directory (database/), so the DB path is
# the same regardless of the current working directory.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "expense_tracker.db")


def get_db():
    """Open a connection to the SQLite database.

    Rows are returned as sqlite3.Row (dict-like access) and foreign key
    enforcement is enabled on every connection (SQLite defaults it to OFF).
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create the users and expenses tables if they do not already exist."""
    conn = get_db()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                name          TEXT NOT NULL,
                email         TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at    TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS expenses (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER NOT NULL,
                amount      REAL NOT NULL,
                category    TEXT NOT NULL,
                date        TEXT NOT NULL,
                description TEXT,
                created_at  TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def seed_db():
    """Insert a demo user and sample expenses — only if the DB is empty."""
    conn = get_db()
    try:
        count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if count > 0:
            return

        cur = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ("Demo User", "demo@spendly.com", generate_password_hash("demo123")),
        )
        user_id = cur.lastrowid

        # Spread dates across the current month so demo data is always relevant.
        ym = datetime.now().strftime("%Y-%m")

        def d(day):
            return f"{ym}-{day:02d}"

        expenses = [
            (user_id, 42.50, "Food", d(2), "Groceries at market"),
            (user_id, 18.00, "Transport", d(4), "Metro card top-up"),
            (user_id, 120.00, "Bills", d(6), "Electricity bill"),
            (user_id, 35.75, "Health", d(9), "Pharmacy"),
            (user_id, 54.20, "Entertainment", d(12), "Cinema tickets"),
            (user_id, 89.99, "Shopping", d(15), "New headphones"),
            (user_id, 12.30, "Other", d(18), "Misc"),
            (user_id, 27.60, "Food", d(22), "Dinner out"),
        ]
        conn.executemany(
            "INSERT INTO expenses (user_id, amount, category, date, description) "
            "VALUES (?, ?, ?, ?, ?)",
            expenses,
        )
        conn.commit()
    finally:
        conn.close()


def get_user_by_email(email):
    """Return the users row for *email*, or None if no such user exists."""
    conn = get_db()
    try:
        return conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
    finally:
        conn.close()


def get_user_by_id(user_id):
    """Return the users row for *user_id*, or None if no such user exists."""
    conn = get_db()
    try:
        return conn.execute(
            "SELECT * FROM users WHERE id = ?", (user_id,)
        ).fetchone()
    finally:
        conn.close()


def create_user(name, email, password):
    """Hash *password* and insert a new user row. Returns the new user's id.

    Raises ValueError for empty/short inputs.
    Lets sqlite3.IntegrityError propagate on duplicate email.
    """
    if not name or not name.strip():
        raise ValueError("Name is required.")
    if not email or not email.strip():
        raise ValueError("Email is required.")
    if not password or len(password) < 8:
        raise ValueError("Password must be at least 8 characters.")

    hashed = generate_password_hash(password)
    conn = get_db()
    try:
        cur = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name.strip(), email.strip().lower(), hashed),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def add_expense(user_id, amount, category, date, description):
    """Insert one expense row. Returns the new row's id.

    Expects pre-validated arguments:
        user_id     — int (from session)
        amount      — float > 0
        category    — str, one of the seven fixed categories
        date        — str, YYYY-MM-DD
        description — str or None
    """
    conn = get_db()
    try:
        cur = conn.execute(
            "INSERT INTO expenses (user_id, amount, category, date, description) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, amount, category, date, description),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def get_expense_by_id(expense_id):
    """Return the expenses row for *expense_id*, or None if not found.

    Uses SELECT * so the caller receives user_id for ownership verification.
    """
    conn = get_db()
    try:
        return conn.execute(
            "SELECT * FROM expenses WHERE id = ?", (expense_id,)
        ).fetchone()
    finally:
        conn.close()


def update_expense(expense_id, amount, category, date, description):
    """Update amount, category, date, and description for the given expense id.

    user_id is intentionally excluded from the SET clause — a form submission
    must never change the owner of an expense.
    """
    conn = get_db()
    try:
        conn.execute(
            "UPDATE expenses SET amount = ?, category = ?, date = ?, "
            "description = ? WHERE id = ?",
            (amount, category, date, description, expense_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete_expense(expense_id):
    """Delete the expense row with the given id.

    Uses a parameterized DELETE query. Returns nothing.
    Ownership verification is the caller's responsibility.
    """
    conn = get_db()
    try:
        conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        conn.commit()
    finally:
        conn.close()
