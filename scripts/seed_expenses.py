"""Seed realistic dummy expenses for a given user.

Usage: python scripts/seed_expenses.py <user_id> <count> <months>
"""

import os
import random
import sys
from datetime import datetime, timedelta

# Allow importing the project's data layer regardless of CWD.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db import get_db

# ── category config ──────────────────────────────────────────────────────────
# (min_amount, max_amount, weight, [descriptions])
CATEGORIES = {
    "Food": (50, 800, 30, [
        "Lunch at local dhaba", "Groceries from kirana store", "Swiggy order",
        "Zomato dinner", "Vegetables from mandi", "Chai and snacks",
        "Biryani takeaway", "Monthly ration", "Office canteen", "Street food",
    ]),
    "Transport": (20, 500, 20, [
        "Auto rickshaw fare", "Ola ride", "Uber to office", "Metro recharge",
        "Petrol", "Bus pass", "Local train ticket", "Parking fee",
    ]),
    "Bills": (200, 3000, 15, [
        "Electricity bill", "Mobile recharge", "Broadband bill", "DTH recharge",
        "Water bill", "Gas cylinder", "Society maintenance", "Credit card bill",
    ]),
    "Health": (100, 2000, 8, [
        "Pharmacy - medicines", "Doctor consultation", "Lab tests",
        "Dental checkup", "Gym membership", "Health supplements",
    ]),
    "Entertainment": (100, 1500, 7, [
        "Movie tickets - PVR", "Netflix subscription", "Spotify premium",
        "Weekend outing", "Concert tickets", "Gaming top-up",
    ]),
    "Shopping": (200, 5000, 12, [
        "Clothes from Myntra", "Amazon order", "Footwear", "Electronics",
        "Flipkart sale purchase", "Home decor", "Gift for family",
    ]),
    "Other": (50, 1000, 8, [
        "Miscellaneous", "Donation", "Stationery", "Haircut and salon",
        "Pet supplies", "Book purchase",
    ]),
}


def parse_args():
    if len(sys.argv) != 4:
        return None
    try:
        return int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    except ValueError:
        return None


def random_date_within(months):
    """Return a YYYY-MM-DD date string randomly within the past `months` months."""
    days_back = months * 30
    offset = random.randint(0, days_back)
    return (datetime.now() - timedelta(days=offset)).strftime("%Y-%m-%d")


def pick_category():
    names = list(CATEGORIES.keys())
    weights = [CATEGORIES[n][2] for n in names]
    return random.choices(names, weights=weights, k=1)[0]


def generate_expense(user_id, months):
    category = pick_category()
    lo, hi, _weight, descriptions = CATEGORIES[category]
    amount = round(random.uniform(lo, hi), 2)
    date = random_date_within(months)
    description = random.choice(descriptions)
    return (user_id, amount, category, date, description)


def main():
    parsed = parse_args()
    if parsed is None:
        print("Usage: /seed-expenses <user_id> <count> <months>")
        print("Example: /seed-expenses 1 50 6")
        sys.exit(1)

    user_id, count, months = parsed

    conn = get_db()
    try:
        # Step 2 — verify user exists.
        user = conn.execute(
            "SELECT id FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if user is None:
            print(f"No user found with id {user_id}.")
            sys.exit(1)

        # Step 3 — generate and insert in a single transaction.
        rows = [generate_expense(user_id, months) for _ in range(count)]

        try:
            conn.executemany(
                "INSERT INTO expenses (user_id, amount, category, date, description) "
                "VALUES (?, ?, ?, ?, ?)",
                rows,
            )
            conn.commit()
        except Exception as exc:
            conn.rollback()
            print(f"Insert failed, rolled back all changes: {exc}")
            sys.exit(1)

        # Step 4 — confirm.
        dates = sorted(r[3] for r in rows)
        print(f"Inserted {count} expenses for user id {user_id}.")
        print(f"Date range: {dates[0]} to {dates[-1]}")
        print()
        print("Sample of inserted records:")
        print(f"  {'amount':>10}  {'category':<14} {'date':<12} description")
        for r in rows[:5]:
            print(f"  Rs {r[1]:>7.2f}  {r[2]:<14} {r[3]:<12} {r[4]}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
