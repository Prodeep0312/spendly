"""Tests for Step 5: Backend connection — /profile wired to live SQLite data.

The app seeds the demo user (id=1) with 8 expenses at import time, so these
tests run against that seed. A non-existent id (99999) exercises the empty
branches without writing to the database.

Seed dates use the CURRENT month, so assertions here never hardcode a month
or year — they rely on counts, relative order, and shape instead.
"""

import re

from database.queries import (
    get_user_profile,
    get_summary_stats,
    get_recent_transactions,
    get_category_breakdown,
)

NO_SUCH_USER = 99999


# ------------------------------------------------------------------ #
# Unit tests: get_user_profile                                        #
# ------------------------------------------------------------------ #

def test_get_user_profile_valid():
    user = get_user_profile(1)
    assert user["name"] == "Demo User"
    assert user["email"] == "demo@spendly.com"
    # member_since is "Month YYYY" (e.g. "December 2026") — don't pin the month.
    assert re.match(r"^[A-Z][a-z]+ \d{4}$", user["member_since"])


def test_get_user_profile_missing():
    assert get_user_profile(NO_SUCH_USER) is None


# ------------------------------------------------------------------ #
# Unit tests: get_summary_stats                                       #
# ------------------------------------------------------------------ #

def test_get_summary_stats_with_expenses():
    assert get_summary_stats(1) == {
        "total_spent": 400.34,
        "transaction_count": 8,
        "top_category": "Bills",
    }


def test_get_summary_stats_empty():
    assert get_summary_stats(NO_SUCH_USER) == {
        "total_spent": 0,
        "transaction_count": 0,
        "top_category": "—",
    }


# ------------------------------------------------------------------ #
# Unit tests: get_recent_transactions                                 #
# ------------------------------------------------------------------ #

def test_get_recent_transactions_with_expenses():
    txns = get_recent_transactions(1)
    assert len(txns) == 8
    # Newest-first ordering (ORDER BY date DESC, id DESC).
    assert txns[0]["description"] == "Dinner out"
    assert txns[-1]["description"] == "Groceries at market"
    for t in txns:
        assert set(t.keys()) == {"date", "description", "category", "amount"}
        assert isinstance(t["amount"], float)
        assert isinstance(t["date"], str)
        assert isinstance(t["description"], str)
        assert isinstance(t["category"], str)


def test_get_recent_transactions_empty():
    assert get_recent_transactions(NO_SUCH_USER) == []


# ------------------------------------------------------------------ #
# Unit tests: get_category_breakdown                                  #
# ------------------------------------------------------------------ #

def test_get_category_breakdown_with_expenses():
    result = get_category_breakdown(1)
    assert len(result) == 7
    assert result[0]["name"] == "Bills"
    assert all(isinstance(item["pct"], int) for item in result)
    assert sum(item["pct"] for item in result) == 100
    amounts = [item["amount"] for item in result]
    assert amounts == sorted(amounts, reverse=True)


def test_get_category_breakdown_empty():
    assert get_category_breakdown(NO_SUCH_USER) == []


# ------------------------------------------------------------------ #
# Route tests: GET /profile                                           #
# ------------------------------------------------------------------ #

def test_profile_redirects_when_logged_out(client):
    resp = client.get("/profile")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_profile_shows_live_user_and_currency(client):
    with client.session_transaction() as sess:
        sess["user_id"] = 1
        sess["user_name"] = "Demo User"
    resp = client.get("/profile")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Demo User" in html
    assert "demo@spendly.com" in html
    assert "₹" in html
    assert "400.34" in html
    assert "Bills" in html


def test_profile_transaction_rows_newest_first(client):
    with client.session_transaction() as sess:
        sess["user_id"] = 1
    html = client.get("/profile").get_data(as_text=True)
    # 8 seeded transactions, each rendered in a cell with class "profile-date".
    assert html.count("profile-date") == 8
    # Newest-first: the newest description appears before the oldest.
    assert html.index("Dinner out") < html.index("Groceries at market")


def test_profile_category_breakdown_has_seven(client):
    with client.session_transaction() as sess:
        sess["user_id"] = 1
    html = client.get("/profile").get_data(as_text=True)
    assert html.count("breakdown-row") == 7
    assert "breakdown-bar--bills" in html
    assert "breakdown-bar--food" in html
    assert "breakdown-bar--transport" in html
