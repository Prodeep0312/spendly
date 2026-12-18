"""Pure query helpers for the profile page.

No Flask imports here — each helper opens its own connection via get_db(),
runs a parameterised query, and closes the connection before returning.
Amounts are returned as numbers; the ₹ symbol is applied in the template.
"""

from datetime import datetime

from database.db import get_db


def get_user_profile(user_id):
    """Return {name, email, member_since} for a user, or None if not found.

    member_since is derived from users.created_at, formatted "Month YYYY".
    """
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT name, email, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
    finally:
        conn.close()

    if row is None:
        return None

    return {
        "name": row["name"],
        "email": row["email"],
        "member_since": datetime.fromisoformat(row["created_at"]).strftime("%B %Y"),
    }


def get_summary_stats(user_id):
    """Return {total_spent, transaction_count, top_category} for a user.

    A user with no expenses returns zeros and an em-dash top category.
    """
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS cnt, COALESCE(SUM(amount), 0) AS total "
            "FROM expenses WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        cnt = row["cnt"]
        total = row["total"]

        if cnt == 0:
            return {"total_spent": 0, "transaction_count": 0, "top_category": "—"}

        top = conn.execute(
            "SELECT category FROM expenses WHERE user_id = ? "
            "GROUP BY category ORDER BY SUM(amount) DESC, category ASC LIMIT 1",
            (user_id,),
        ).fetchone()

        return {
            "total_spent": round(total, 2),
            "transaction_count": cnt,
            "top_category": top["category"],
        }
    finally:
        conn.close()


def get_recent_transactions(user_id, limit=10):
    """Return a newest-first list of a user's transactions.

    Each item: {date, description, category, amount}. Empty user -> [].
    """
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT date, description, category, amount FROM expenses "
            "WHERE user_id = ? ORDER BY date DESC, id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        return [
            {
                "date": datetime.fromisoformat(row["date"]).strftime("%b %d, %Y"),
                "description": row["description"],
                "category": row["category"],
                "amount": round(row["amount"], 2),
            }
            for row in rows
        ]
    finally:
        conn.close()


def get_category_breakdown(user_id):
    """Return a list of per-category spend, sorted by amount descending.

    Each item: {name, amount, pct}. pct values are integers that sum to
    exactly 100 — the largest category absorbs any rounding remainder.
    Empty user -> [].
    """
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT category, SUM(amount) AS total FROM expenses "
            "WHERE user_id = ? GROUP BY category "
            "ORDER BY total DESC, category ASC",
            (user_id,),
        ).fetchall()
    finally:
        conn.close()

    if not rows:
        return []

    grand_total = sum(r["total"] for r in rows)
    if grand_total == 0:
        return []

    items = [
        {
            "name": r["category"],
            "amount": round(r["total"], 2),
            "pct": round(r["total"] / grand_total * 100),
        }
        for r in rows
    ]

    diff = 100 - sum(i["pct"] for i in items)
    items[0]["pct"] += diff
    return items
