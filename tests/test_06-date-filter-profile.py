"""Tests for Step 6: Date filter for the profile page.

The seed data contains 8 expenses all in the **current month**, so filtering to
the current month must return all 8 rows, while filtering to a far-future month
(2099-01-01 – 2099-01-31) must return empty / zero results.

Month boundaries are computed dynamically so the suite stays green across months.
"""

import calendar
import pytest
from datetime import date, datetime

from database.queries import (
    get_recent_transactions,
    get_summary_stats,
    get_category_breakdown,
)

# ---------------------------------------------------------------------------
# Shared date constants (dynamic — avoids hardcoding a specific month/year)
# ---------------------------------------------------------------------------

_today = date.today()
MONTH_START = date(_today.year, _today.month, 1).isoformat()
MONTH_END   = date(_today.year, _today.month,
                   calendar.monthrange(_today.year, _today.month)[1]).isoformat()

FUTURE_START = "2099-01-01"
FUTURE_END   = "2099-01-31"

DEMO_USER_ID = 1
NO_SUCH_USER = 99999


# ===========================================================================
# Query helper unit tests — no HTTP, call helpers directly
# ===========================================================================

class TestGetRecentTransactionsDateFilter:

    def test_no_dates_returns_at_most_ten_rows(self):
        """Calling with no dates preserves the ≤10-row default behaviour."""
        txns = get_recent_transactions(DEMO_USER_ID)
        assert len(txns) <= 10

    def test_no_dates_returns_expected_shape(self):
        """Each row has the four expected keys and correct Python types."""
        txns = get_recent_transactions(DEMO_USER_ID)
        for t in txns:
            assert set(t.keys()) == {"date", "description", "category", "amount"}
            assert isinstance(t["amount"], float)
            assert isinstance(t["date"], str)

    def test_current_month_filter_returns_all_seeded_rows(self):
        """Filtering to the current month must return all 8 seeded expenses."""
        txns = get_recent_transactions(
            DEMO_USER_ID, start_date=MONTH_START, end_date=MONTH_END
        )
        assert len(txns) == 8

    def test_current_month_filter_rows_are_newest_first(self):
        """Rows returned by the date filter must still be newest-first."""
        txns = get_recent_transactions(
            DEMO_USER_ID, start_date=MONTH_START, end_date=MONTH_END
        )
        assert txns[0]["description"] == "Dinner out"
        assert txns[-1]["description"] == "Groceries at market"

    def test_future_range_returns_empty_list(self):
        """A range with no matching expenses must return an empty list."""
        txns = get_recent_transactions(
            DEMO_USER_ID, start_date=FUTURE_START, end_date=FUTURE_END
        )
        assert txns == []


class TestGetSummaryStatsDateFilter:

    def test_current_month_filter_returns_correct_count_and_total(self):
        """Stats filtered to the current month must equal the all-time stats
        because all seed expenses fall within the current month."""
        stats = get_summary_stats(DEMO_USER_ID, start_date=MONTH_START, end_date=MONTH_END)
        assert stats["transaction_count"] == 8
        assert stats["total_spent"] == 400.34
        assert stats["top_category"] == "Bills"

    def test_current_month_filter_returns_expected_keys(self):
        """Stats dict must always contain exactly these three keys."""
        stats = get_summary_stats(DEMO_USER_ID, start_date=MONTH_START, end_date=MONTH_END)
        assert set(stats.keys()) == {"total_spent", "transaction_count", "top_category"}

    def test_future_range_returns_zero_totals(self):
        """Stats for a range with no expenses must return zeros."""
        stats = get_summary_stats(DEMO_USER_ID, start_date=FUTURE_START, end_date=FUTURE_END)
        assert stats["total_spent"] == 0
        assert stats["transaction_count"] == 0

    def test_future_range_returns_em_dash_top_category(self):
        """When there are no expenses the top_category must be an em-dash."""
        stats = get_summary_stats(DEMO_USER_ID, start_date=FUTURE_START, end_date=FUTURE_END)
        assert stats["top_category"] == "—"


class TestGetCategoryBreakdownDateFilter:

    def test_current_month_filter_returns_seven_categories(self):
        """Filtering to the current month must return all 7 seeded categories."""
        breakdown = get_category_breakdown(
            DEMO_USER_ID, start_date=MONTH_START, end_date=MONTH_END
        )
        assert len(breakdown) == 7

    def test_current_month_filter_pct_sums_to_100(self):
        """Percentage values must still sum to exactly 100 when filtered."""
        breakdown = get_category_breakdown(
            DEMO_USER_ID, start_date=MONTH_START, end_date=MONTH_END
        )
        assert sum(item["pct"] for item in breakdown) == 100

    def test_current_month_filter_sorted_by_amount_descending(self):
        """Breakdown must remain sorted by amount, largest first."""
        breakdown = get_category_breakdown(
            DEMO_USER_ID, start_date=MONTH_START, end_date=MONTH_END
        )
        amounts = [item["amount"] for item in breakdown]
        assert amounts == sorted(amounts, reverse=True)

    def test_future_range_returns_empty_list(self):
        """A range with no matching expenses must return an empty list."""
        breakdown = get_category_breakdown(
            DEMO_USER_ID, start_date=FUTURE_START, end_date=FUTURE_END
        )
        assert breakdown == []


# ===========================================================================
# Route integration tests — use the Flask test client
# ===========================================================================

class TestProfileRouteNoFilter:

    def test_unfiltered_profile_returns_200(self, client):
        """GET /profile with no params and a valid session must return 200."""
        with client.session_transaction() as sess:
            sess["user_id"] = DEMO_USER_ID
        resp = client.get("/profile")
        assert resp.status_code == 200

    def test_unfiltered_heading_is_recent_transactions(self, client):
        """The section heading must be 'Recent Transactions' when no filter is active."""
        with client.session_transaction() as sess:
            sess["user_id"] = DEMO_USER_ID
        html = client.get("/profile").get_data(as_text=True)
        assert "Recent Transactions" in html

    def test_unfiltered_shows_transaction_rows(self, client):
        """The unfiltered table must contain 'profile-date' cells (up to 10)."""
        with client.session_transaction() as sess:
            sess["user_id"] = DEMO_USER_ID
        html = client.get("/profile").get_data(as_text=True)
        assert html.count("profile-date") > 0

    def test_unauthenticated_request_redirects_to_login(self, client):
        """An unauthenticated GET /profile must redirect to /login (auth guard)."""
        resp = client.get("/profile")
        assert resp.status_code == 302
        assert "/login" in resp.headers["Location"]


class TestProfileRouteWithFilter:

    def test_filtered_profile_returns_200(self, client):
        """GET /profile?start=...&end=... with a valid session must return 200."""
        with client.session_transaction() as sess:
            sess["user_id"] = DEMO_USER_ID
        resp = client.get(f"/profile?start={MONTH_START}&end={MONTH_END}")
        assert resp.status_code == 200

    def test_filtered_heading_contains_transactions_prefix(self, client):
        """The heading must start with 'Transactions:' when a filter is active."""
        with client.session_transaction() as sess:
            sess["user_id"] = DEMO_USER_ID
        html = client.get(f"/profile?start={MONTH_START}&end={MONTH_END}").get_data(as_text=True)
        assert "Transactions:" in html

    def test_filtered_heading_does_not_say_recent_transactions(self, client):
        """'Recent Transactions' must NOT appear as the heading when a filter is active."""
        with client.session_transaction() as sess:
            sess["user_id"] = DEMO_USER_ID
        html = client.get(f"/profile?start={MONTH_START}&end={MONTH_END}").get_data(as_text=True)
        assert "Recent Transactions" not in html

    def test_filter_form_repopulates_start_date(self, client):
        """The start date input must carry back the submitted value."""
        with client.session_transaction() as sess:
            sess["user_id"] = DEMO_USER_ID
        html = client.get(f"/profile?start={MONTH_START}&end={MONTH_END}").get_data(as_text=True)
        assert f'value="{MONTH_START}"' in html

    def test_filter_form_repopulates_end_date(self, client):
        """The end date input must carry back the submitted value."""
        with client.session_transaction() as sess:
            sess["user_id"] = DEMO_USER_ID
        html = client.get(f"/profile?start={MONTH_START}&end={MONTH_END}").get_data(as_text=True)
        assert f'value="{MONTH_END}"' in html

    def test_clear_link_appears_when_filter_active(self, client):
        """A 'Clear' link back to /profile must be present when a filter is active."""
        with client.session_transaction() as sess:
            sess["user_id"] = DEMO_USER_ID
        html = client.get(f"/profile?start={MONTH_START}&end={MONTH_END}").get_data(as_text=True)
        assert "Clear" in html

    def test_clear_link_points_to_unfiltered_profile(self, client):
        """The 'Clear' link href must point back to /profile (no query params)."""
        with client.session_transaction() as sess:
            sess["user_id"] = DEMO_USER_ID
        html = client.get(f"/profile?start={MONTH_START}&end={MONTH_END}").get_data(as_text=True)
        # The link must exist and target /profile without query parameters.
        assert 'href="/profile"' in html

    def test_future_range_produces_empty_table(self, client):
        """A filter for a range with no data must render a table with no row cells."""
        with client.session_transaction() as sess:
            sess["user_id"] = DEMO_USER_ID
        html = client.get(f"/profile?start={FUTURE_START}&end={FUTURE_END}").get_data(as_text=True)
        assert "profile-date" not in html

    def test_future_range_returns_200(self, client):
        """An empty result set must still return HTTP 200 (not an error page)."""
        with client.session_transaction() as sess:
            sess["user_id"] = DEMO_USER_ID
        resp = client.get(f"/profile?start={FUTURE_START}&end={FUTURE_END}")
        assert resp.status_code == 200


class TestProfileRouteInvalidDates:

    @pytest.mark.parametrize("bad_start,bad_end", [
        ("bad-date", "also-bad"),
        ("not-a-date", "2026-13-45"),
        ("", ""),
        ("2026/12/01", "2026/12/31"),
    ])
    def test_invalid_dates_fall_back_to_unfiltered(self, client, bad_start, bad_end):
        """Any invalid date string must silently fall back to unfiltered behaviour
        and the heading must remain 'Recent Transactions'."""
        with client.session_transaction() as sess:
            sess["user_id"] = DEMO_USER_ID
        url = f"/profile?start={bad_start}&end={bad_end}"
        resp = client.get(url)
        assert resp.status_code == 200
        html = resp.get_data(as_text=True)
        assert "Recent Transactions" in html

    @pytest.mark.parametrize("bad_start,bad_end", [
        ("bad-date", "also-bad"),
        ("not-a-date", "2026-13-45"),
        ("2026/12/01", "2026/12/31"),
    ])
    def test_invalid_dates_do_not_show_clear_link(self, client, bad_start, bad_end):
        """With invalid/ignored dates no 'Clear' link should appear in the HTML
        (the filter is not considered active)."""
        with client.session_transaction() as sess:
            sess["user_id"] = DEMO_USER_ID
        url = f"/profile?start={bad_start}&end={bad_end}"
        html = client.get(url).get_data(as_text=True)
        assert "Clear" not in html
