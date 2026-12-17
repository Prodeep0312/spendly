# Spec: Login and Logout

## Overview
This feature completes the authentication cycle started in Step 2 by implementing credential verification (`POST /login`) and session teardown (`GET /logout`). A returning user submits their email and password; the app looks up the account with `get_user_by_email()`, verifies the password with `check_password_hash`, writes `session["user_id"]`, and redirects to the landing page. Logout clears the session and redirects to landing. The navbar in `base.html` is made session-aware so it shows the correct links for logged-in and logged-out states. This step is a prerequisite for Step 4 (profile) and all expense routes, which all guard themselves with a login check.

## Depends on
- **Step 1 — Database setup** (complete): `get_db()`, `init_db()`, `seed_db()`, `users` table, and `werkzeug.security` imports are all in place.
- **Step 2 — Registration** (complete): `create_user()` and `get_user_by_email()` already exist in `database/db.py`; `app.secret_key` is already set; `session["user_id"]` convention is established in the registration flow.

## Routes
- `POST /login` — accept the login form, look up the user, verify the password, write the session, redirect to landing — public (no login required).
- `GET /login` — already implemented (renders `login.html`); the decorator gains `methods=["GET", "POST"]` to accept the POST submission.
- `GET /logout` — pop `user_id` from the session, redirect to landing — no login guard needed (safe to call even when already logged out).

## Database changes
No schema changes — the `users` table already has every needed column.

One new helper function must be added to `database/db.py`:
- `get_user_by_id(user_id)` — parameterized `SELECT * FROM users WHERE id = ?`, returns the row or `None`. Needed so templates and future routes can retrieve the current user's name without re-querying by email.

No other DB changes. `get_user_by_email()` and `check_password_hash` are already present.

## Templates
- **Create:** none — `login.html` already exists.
- **Modify:**
  - `templates/login.html` — change the hardcoded `action="/login"` to `action="{{ url_for('login') }}"` (CLAUDE.md requires `url_for()` for every internal link).
  - `templates/base.html` — make the `<nav>` session-aware:
    - When **logged out** (`session.user_id` is absent): show current "Sign in" and "Get started" links unchanged.
    - When **logged in** (`session.user_id` is present): replace those two links with a single "Sign out" link pointing to `url_for('logout')`.
    - Use `{% if session.get('user_id') %}` — no new template variables needed.

## Files to change
- `app.py` — expand the `/login` route to `methods=["GET", "POST"]` and add POST handling (strip inputs → call `get_user_by_email` → call `check_password_hash` → set `session["user_id"]` → redirect to landing; on failure re-render `login.html` with `error`). Implement `/logout` (pop session key → redirect to landing). Import `get_user_by_id` alongside existing DB imports.
- `database/db.py` — add `get_user_by_id(user_id)`.
- `templates/login.html` — swap hardcoded action for `url_for('login')`.
- `templates/base.html` — add session-conditional nav links.

## Files to create
None.

## New dependencies
No new dependencies. `werkzeug.security.check_password_hash` is already imported in `database/db.py`; `session` is already imported in `app.py`.

## Rules for implementation
- No SQLAlchemy or ORMs — raw `sqlite3` via the existing `get_db()` only.
- Parameterised queries only (`?` placeholders) — never f-strings in SQL.
- Passwords verified with `werkzeug.security.check_password_hash` — never compare plaintext.
- DB logic belongs in `database/db.py`; never inline in routes.
- Use `url_for()` for every internal link — no hardcoded URLs in templates or redirects.
- All templates extend `base.html`; no inline `<style>` tags; use CSS variables, never hardcoded hex values.
- Error handling: re-render `login.html` with `error="..."` on bad credentials — do not reveal which field (email vs password) is wrong; use a generic message such as "Invalid email or password."
- Use `abort()` for unexpected HTTP errors — never bare string returns.
- Logout must use `session.pop('user_id', None)` (or `session.clear()`) — not a conditional check — so it is safe to call whether or not the user is logged in.
- Do **not** implement any login-required guard (`@login_required` decorator or redirect) for other routes in this step — that belongs to the route that owns the page.
- Do **not** implement `/profile` or any expense route — those are out of scope.
- Flask only, SQLite only, vanilla JS only. App stays on port 5001.

## Definition of done
Each item is verifiable by running the app (`python app.py`, port 5001) and `pytest`:
- [ ] `GET /login` still renders the form with a 200.
- [ ] Submitting the correct credentials for an existing user sets `session["user_id"]` to that user's id and redirects (302) to the landing page.
- [ ] The demo seed account (`demo@spendly.com` / `demo123`) can log in successfully.
- [ ] Submitting an unknown email re-renders `login.html` with a visible error in `.auth-error` and does **not** set a session.
- [ ] Submitting a correct email but wrong password re-renders `login.html` with the same generic error and does **not** set a session.
- [ ] Submitting empty fields re-renders `login.html` with an error and does **not** set a session.
- [ ] `GET /logout` clears `user_id` from the session and redirects (302) to the landing page.
- [ ] Visiting `GET /logout` when already logged out does not raise an error (safe no-op).
- [ ] `login.html` uses `url_for('login')` for its form action — no hardcoded URL remains.
- [ ] `base.html` navbar shows "Sign out" when logged in and "Sign in" / "Get started" when logged out.
- [ ] `get_user_by_id()` exists in `database/db.py` and returns `None` for a non-existent id.
- [ ] No new pip packages were added; `requirements.txt` is unchanged.
