"""Tests for Step 4: Profile page (hardcoded data, no DB queries)."""


def test_profile_redirects_when_logged_out(client):
    """GET /profile without a session must redirect to /login."""
    response = client.get("/profile")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_profile_returns_200_when_logged_in(client):
    """GET /profile with a valid session must return HTTP 200."""
    with client.session_transaction() as sess:
        sess["user_id"] = 1
        sess["user_name"] = "Demo User"
    response = client.get("/profile")
    assert response.status_code == 200


def test_profile_shows_user_info(client):
    """Profile page must display the hardcoded user name and email."""
    with client.session_transaction() as sess:
        sess["user_id"] = 1
        sess["user_name"] = "Demo User"
    html = client.get("/profile").data.decode()
    assert "Demo User" in html
    assert "demo@spendly.com" in html


def test_profile_has_three_stats(client):
    """Profile page must display at least three summary stat cards."""
    with client.session_transaction() as sess:
        sess["user_id"] = 1
        sess["user_name"] = "Demo User"
    html = client.get("/profile").data.decode()
    assert html.count("profile-stat-card") >= 3


def test_profile_has_transactions(client):
    """Profile page must display at least three hardcoded transaction rows."""
    with client.session_transaction() as sess:
        sess["user_id"] = 1
        sess["user_name"] = "Demo User"
    html = client.get("/profile").data.decode()
    assert "Groceries at market" in html
    assert "Metro card top-up" in html
    assert "Electricity bill" in html


def test_profile_has_category_breakdown(client):
    """Profile page must display at least three category breakdown entries."""
    with client.session_transaction() as sess:
        sess["user_id"] = 1
        sess["user_name"] = "Demo User"
    html = client.get("/profile").data.decode()
    assert "breakdown-bar--bills" in html
    assert "breakdown-bar--food" in html
    assert "breakdown-bar--transport" in html


def test_navbar_shows_username(client):
    """Navbar must display the logged-in user's name when authenticated."""
    with client.session_transaction() as sess:
        sess["user_id"] = 1
        sess["user_name"] = "Demo User"
    html = client.get("/profile").data.decode()
    assert "Demo User" in html
    assert "Sign out" in html


def test_no_hex_colours_in_template(client):
    """Profile page HTML output must not contain inline hex colour values."""
    with client.session_transaction() as sess:
        sess["user_id"] = 1
        sess["user_name"] = "Demo User"
    html = client.get("/profile").data.decode()
    # Hex colours in HTML look like: #abc or #aabbcc inside style="" attributes.
    # The data-width values like "30" should not trigger this check.
    import re
    inline_hex = re.findall(r'style="[^"]*#[0-9a-fA-F]{3,6}', html)
    assert inline_hex == [], f"Found inline hex colours: {inline_hex}"
