import os
import sqlite3
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, session, abort

from database.db import (
    init_db, seed_db, create_user, get_user_by_email,
    add_expense as insert_expense,
    get_expense_by_id,
    update_expense,
    delete_expense as db_delete_expense,
)
from database.queries import (
    get_user_profile,
    get_summary_stats,
    get_recent_transactions,
    get_category_breakdown,
)
from werkzeug.security import check_password_hash


def _parse_date(value):
    """Return value if it is a valid YYYY-MM-DD string, otherwise None."""
    if not value:
        return None
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return value
    except ValueError:
        return None


def _initials(name):
    parts = name.split()
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()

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

    user_id = session["user_id"]
    user = get_user_profile(user_id)
    if user is None:
        session.clear()
        return redirect(url_for("login"))

    user = dict(user)
    user["initials"] = _initials(user["name"])

    start = _parse_date(request.args.get("start"))
    end   = _parse_date(request.args.get("end"))

    if start and end:
        s_dt = datetime.strptime(start, "%Y-%m-%d")
        e_dt = datetime.strptime(end,   "%Y-%m-%d")
        s_str = str(int(s_dt.strftime("%d"))) + " " + s_dt.strftime("%b")
        e_str = str(int(e_dt.strftime("%d"))) + " " + e_dt.strftime("%b %Y")
        filter_label = f"Transactions: {s_str} – {e_str}"
    else:
        filter_label = "Recent Transactions"

    return render_template(
        "profile.html",
        user=user,
        stats=get_summary_stats(user_id, start, end),
        transactions=get_recent_transactions(user_id, start_date=start, end_date=end),
        category_breakdown=get_category_breakdown(user_id, start, end),
        start=start,
        end=end,
        filter_label=filter_label,
    )


@app.route("/analytics")
def analytics():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    return render_template("analytics.html")


CATEGORIES = ["Food", "Transport", "Bills", "Health", "Entertainment", "Shopping", "Other"]


@app.route("/expenses/add", methods=["GET", "POST"])
def add_expense():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    if request.method == "GET":
        return render_template("expense_add.html", categories=CATEGORIES)

    # ---- POST: validate then insert ----
    user_id = session["user_id"]

    raw_amount   = request.form.get("amount",      "").strip()
    raw_category = request.form.get("category",    "").strip()
    raw_date     = request.form.get("date",        "").strip()
    raw_desc     = request.form.get("description", "").strip()

    description = raw_desc if raw_desc else None

    def _form_error(msg):
        return render_template(
            "expense_add.html",
            categories=CATEGORIES,
            error=msg,
            amount=raw_amount,
            category=raw_category,
            date=raw_date,
            description=raw_desc,
        )

    # Amount: must be a positive float
    try:
        amount = float(raw_amount)
        if amount <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return _form_error("Amount must be a number greater than 0.")

    # Category: must be one of the seven fixed values
    if raw_category not in CATEGORIES:
        return _form_error("Please select a valid category.")

    # Date: reuse existing _parse_date() helper
    parsed_date = _parse_date(raw_date)
    if parsed_date is None:
        return _form_error("Please enter a valid date.")

    insert_expense(user_id, amount, raw_category, parsed_date, description)
    return redirect(url_for("profile"))


@app.route("/expenses/<int:id>/edit", methods=["GET", "POST"])
def edit_expense(id):
    if not session.get("user_id"):
        return redirect(url_for("login"))

    expense = get_expense_by_id(id)
    if expense is None:
        abort(404)
    if expense["user_id"] != session["user_id"]:
        abort(403)

    if request.method == "GET":
        return render_template(
            "expense_edit.html",
            categories=CATEGORIES,
            expense_id=id,
            amount=expense["amount"],
            category=expense["category"],
            date=expense["date"],
            description=expense["description"] or "",
        )

    # ---- POST: validate then update ----
    raw_amount   = request.form.get("amount",      "").strip()
    raw_category = request.form.get("category",    "").strip()
    raw_date     = request.form.get("date",        "").strip()
    raw_desc     = request.form.get("description", "").strip()

    description = raw_desc if raw_desc else None

    def _form_error(msg):
        return render_template(
            "expense_edit.html",
            categories=CATEGORIES,
            expense_id=id,
            error=msg,
            amount=raw_amount,
            category=raw_category,
            date=raw_date,
            description=raw_desc,
        )

    # Amount: must be a positive float
    try:
        amount = float(raw_amount)
        if amount <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return _form_error("Amount must be a number greater than 0.")

    # Category: must be one of the seven fixed values
    if raw_category not in CATEGORIES:
        return _form_error("Please select a valid category.")

    # Date: reuse existing _parse_date() helper
    parsed_date = _parse_date(raw_date)
    if parsed_date is None:
        return _form_error("Please enter a valid date.")

    update_expense(id, amount, raw_category, parsed_date, description)
    return redirect(url_for("profile"))


@app.route("/expenses/<int:id>/delete", methods=["POST"])
def delete_expense(id):
    if not session.get("user_id"):
        return redirect(url_for("login"))

    expense = get_expense_by_id(id)
    if expense is None:
        abort(404)
    if expense["user_id"] != session["user_id"]:
        abort(403)

    db_delete_expense(id)
    return redirect(url_for("profile"))


# ------------------------------------------------------------------ #
# Startup: initialize and seed the database                           #
# Runs both for `python app.py` and when imported by pytest.          #
# ------------------------------------------------------------------ #
with app.app_context():
    init_db()
    seed_db()


if __name__ == "__main__":
    app.run(debug=True, port=5001)
