"""One-shot script: insert a single realistic Indian user into the DB."""

import random
import sys
import os

# Allow importing from the project root (database/db.py)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime
from werkzeug.security import generate_password_hash
from database.db import get_db

# ── name pool ────────────────────────────────────────────────────────────────
FIRST_NAMES = [
    "Aarav", "Arjun", "Rohan", "Vikram", "Kiran", "Rahul",
    "Priya", "Ananya", "Divya", "Meera", "Sneha", "Kavya",
    "Suresh", "Deepak", "Rajesh", "Amit", "Pooja", "Neha",
    "Ravi", "Sanjay", "Nikhil", "Aditya", "Ishaan", "Yash",
    "Tanvi", "Shruti", "Ankita", "Riya", "Anjali", "Nisha",
]

LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Iyer", "Nair", "Reddy",
    "Joshi", "Gupta", "Rao", "Singh", "Mehta", "Pillai",
    "Bhat", "Kulkarni", "Pandey", "Mishra", "Agarwal", "Chaudhary",
    "Kapoor", "Malhotra", "Desai", "Shah", "Chandra", "Nambiar",
]


def generate_user():
    first = random.choice(FIRST_NAMES)
    last  = random.choice(LAST_NAMES)
    name  = f"{first} {last}"

    suffix = random.randint(10, 999)
    email  = f"{first.lower()}.{last.lower()}{suffix}@gmail.com"

    return name, email


def seed():
    password_hash = generate_password_hash("password123")
    created_at    = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for _attempt in range(20):          # give up after 20 collisions (extremely unlikely)
        name, email = generate_user()

        db = get_db()
        try:
            exists = db.execute(
                "SELECT id FROM users WHERE email = ?", (email,)
            ).fetchone()

            if exists:
                continue                # regenerate

            cur = db.execute(
                "INSERT INTO users (name, email, password_hash, created_at) "
                "VALUES (?, ?, ?, ?)",
                (name, email, password_hash, created_at),
            )
            db.commit()
            user_id = cur.lastrowid
        finally:
            db.close()

        print("User seeded successfully!")
        print(f"  id    : {user_id}")
        print(f"  name  : {name}")
        print(f"  email : {email}")
        return

    print("Could not find a unique email after 20 attempts — try again.")
    sys.exit(1)


if __name__ == "__main__":
    seed()
