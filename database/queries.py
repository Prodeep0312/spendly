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


def get_summary_stats(user_id, start_date=None, end_date=None):
    """Return {total_spent, transaction_count, top_category} for a user.

    A user with no expenses returns zeros and an em-dash top category.
    Optional start_date/end_date (YYYY-MM-DD strings) narrow the aggregation
    to that date range.
    """
    conn = get_db()
    try:
        base = "FROM expenses WHERE user_id = ?"
        params = [user_id]
        if start_date:
            base += " AND date >= ?"
            params.append(start_date)
        if end_date:
            base += " AND date <= ?"
            params.append(end_date)

        row = conn.execute(
            f"SELECT COUNT(*) AS cnt, COALESCE(SUM(amount), 0) AS total {base}",
            params,
        ).fetchone()
        cnt = row["cnt"]
        total = row["total"]

        if cnt == 0:
            return {"total_spent": 0, "transaction_count": 0, "top_category": "—"}

        top = conn.execute(
            f"SELECT category {base} "
            "GROUP BY category ORDER BY SUM(amount) DESC, category ASC LIMIT 1",
            params,
        ).fetchone()

        return {
            "total_spent": round(total, 2),
            "transaction_count": cnt,
            "top_category": top["category"],
        }
    finally:
        conn.close()


def get_recent_transactions(user_id, limit=10, start_date=None, end_date=None):
    """Return a newest-first list of a user's transactions.

    Each item: {id, date, description, category, amount}. Empty user -> [].
    When start_date/end_date are both None the most recent `limit` rows are
    returned (original behaviour). When either date is supplied all matching
    rows are returned with no LIMIT.
    """
    conn = get_db()
    try:
        sql = (
            "SELECT id, date, description, category, amount FROM expenses "
            "WHERE user_id = ?"
        )
        params = [user_id]

        if start_date:
            sql += " AND date >= ?"
            params.append(start_date)
        if end_date:
            sql += " AND date <= ?"
            params.append(end_date)

        sql += " ORDER BY date DESC, id DESC"
        if not start_date and not end_date:
            sql += " LIMIT ?"
            params.append(limit)

        rows = conn.execute(sql, params).fetchall()
        return [
            {
                "id": row["id"],
                "date": datetime.fromisoformat(row["date"]).strftime("%b %d, %Y"),
                "description": row["description"],
                "category": row["category"],
                "amount": round(row["amount"], 2),
            }
            for row in rows
        ]
    finally:
        conn.close()


def get_category_breakdown(user_id, start_date=None, end_date=None):
    """Return a list of per-category spend, sorted by amount descending.

    Each item: {name, amount, pct}. pct values are integers that sum to
    exactly 100 — the largest category absorbs any rounding remainder.
    Optional start_date/end_date narrow the aggregation to a date range.
    Empty user -> [].
    """
    conn = get_db()
    try:
        sql = (
            "SELECT category, SUM(amount) AS total FROM expenses "
            "WHERE user_id = ?"
        )
        params = [user_id]

        if start_date:
            sql += " AND date >= ?"
            params.append(start_date)
        if end_date:
            sql += " AND date <= ?"
            params.append(end_date)

        sql += " GROUP BY category ORDER BY total DESC, category ASC"
        rows = conn.execute(sql, params).fetchall()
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
