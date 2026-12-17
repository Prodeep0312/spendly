import os
import sqlite3

from flask import Flask, render_template, request, redirect, url_for, session

from database.db import get_db, init_db, seed_db, create_user, get_user_by_email, get_user_by_id
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")


# ------------------------------------------------------------------ #
# Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        if session.get("user_id"):
            return redirect(url_for("landing"))
        return render_template("register.html")

    name     = request.form.get("name", "").strip()
    email    = request.form.get("email", "").strip()
    password = request.form.get("password", "")

    if not name or not email or not password:
        return render_template("register.html", error="All fields are required.")
    if len(password) < 8:
        return render_template("register.html", error="Password must be at least 8 characters.")

    try:
        user_id = create_user(name, email, password)
    except sqlite3.IntegrityError:
        return render_template("register.html", error="An account with that email already exists.")

    session["user_id"] = user_id
    session["user_name"] = name
    return redirect(url_for("profile"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        if session.get("user_id"):
            return redirect(url_for("landing"))
        return render_template("login.html")

    email    = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    if not email or not password:
        return render_template("login.html", error="All fields are required.")

    user = get_user_by_email(email)
    if user is None or not check_password_hash(user["password_hash"], password):
        return render_template("login.html", error="Invalid email or password.")

    session["user_id"] = user["id"]
    session["user_name"] = user["name"]
    return redirect(url_for("profile"))


# ------------------------------------------------------------------ #
# Placeholder routes — students will implement these                  #
# ------------------------------------------------------------------ #

@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


@app.route("/logout")
def logout():
    session.pop("user_id", None)
    session.pop("user_name", None)
    return redirect(url_for("landing"))


@app.route("/profile")
def profile():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    user = {
        "name": "Demo User",
        "email": "demo@spendly.com",
        "member_since": "December 2026",
        "initials": "DU",
    }

    stats = {
        "total_spent": "₹400.34",
        "transaction_count": 8,
        "top_category": "Bills",
    }

    transactions = [
        {"date": "Dec 22, 2026", "description": "Dinner out",          "category": "Food",          "amount": "₹27.60"},
        {"date": "Dec 18, 2026", "description": "Misc expenses",        "category": "Other",         "amount": "₹12.30"},
        {"date": "Dec 15, 2026", "description": "New headphones",       "category": "Shopping",      "amount": "₹89.99"},
        {"date": "Dec 12, 2026", "description": "Cinema tickets",       "category": "Entertainment", "amount": "₹54.20"},
        {"date": "Dec 09, 2026", "description": "Pharmacy",             "category": "Health",        "amount": "₹35.75"},
        {"date": "Dec 06, 2026", "description": "Electricity bill",     "category": "Bills",         "amount": "₹120.00"},
        {"date": "Dec 04, 2026", "description": "Metro card top-up",    "category": "Transport",     "amount": "₹18.00"},
        {"date": "Dec 02, 2026", "description": "Groceries at market",  "category": "Food",          "amount": "₹42.50"},
    ]

    category_breakdown = [
        {"category": "Bills",         "total": "₹120.00", "percentage": 30},
        {"category": "Shopping",      "total": "₹89.99",  "percentage": 22},
        {"category": "Food",          "total": "₹70.10",  "percentage": 18},
        {"category": "Entertainment", "total": "₹54.20",  "percentage": 14},
        {"category": "Health",        "total": "₹35.75",  "percentage": 9},
        {"category": "Transport",     "total": "₹18.00",  "percentage": 5},
        {"category": "Other",         "total": "₹12.30",  "percentage": 3},
    ]

    return render_template(
        "profile.html",
        user=user,
        stats=stats,
        transactions=transactions,
        category_breakdown=category_breakdown,
    )


@app.route("/expenses/add")
def add_expense():
    return "Add expense — coming in Step 7"


@app.route("/expenses/<int:id>/edit")
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
def delete_expense(id):
    return "Delete expense — coming in Step 9"


# ------------------------------------------------------------------ #
# Startup: initialize and seed the database                           #
# Runs both for `python app.py` and when imported by pytest.          #
# ------------------------------------------------------------------ #
with app.app_context():
    init_db()
    seed_db()


if __name__ == "__main__":
    app.run(debug=True, port=5001)
