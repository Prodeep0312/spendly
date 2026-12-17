# Spec: Registration

## Overview
This feature turns the existing `/register` page from a GET-only form into a working account-creation flow. A visitor submits their name, email, and password; the app validates the input, hashes the password with werkzeug, stores a new row in the `users` table, logs the user in by setting a session, and redirects them into the app. It exists at Step 2 of the Spendly roadmap because every later feature (profile, expenses, logout) depends on real user accounts and a working session — Step 1 built the database layer, and this step is the first to write real user data through it.

## Depends on
- **Step 1 — Database setup** (complete): `get_db()`, `init_db()`, `seed_db()` and the `users` table (`id`, `name`, `email UNIQUE`, `password_hash`, `created_at`) already exist in `database/db.py`.
- The `register.html` and `login.html` templates and the shared `base.html` already exist, as does the full auth CSS (`.auth-card`, `.auth-error`, `.form-input`, `.btn-submit`) in `static/css/style.css`.

## Routes
- `POST /register` — accept the registration form, validate, create the user, start a session, redirect — public (no login required).
- `GET /register` — already implemented; unchanged behaviour (renders the form). The route decorator gains `methods=["GET", "POST"]`.

No other new routes. Login (`POST /login`), logout, and profile are **out of scope** (Step 3 / Step 4) and must not be implemented here.

## Database changes
No schema changes — the `users` table already has every needed column.

New helper functions must be **added to `database/db.py`** (DB logic must never live in a route):
- `create_user(name, email, password)` — hashes `password` with `generate_password_hash`, inserts via a parameterized query, returns the new user's `id`. Lets `sqlite3.IntegrityError` propagate on duplicate email so the route can handle it.
- `get_user_by_email(email)` — parameterized `SELECT`, returns the row or `None` (used to detect duplicate emails before insert and reused by Step 3 login).

## Templates
- **Create:** none — `register.html` already exists and already renders an `{% if error %}...{% endif %}` block and the correct form fields (`name`, `email`, `password`).
- **Modify:**
  - `templates/register.html` — change the hardcoded `action="/register"` to `action="{{ url_for('register') }}"` (CLAUDE.md requires `url_for()` for every internal link). No other markup changes needed.

## Files to change
- `app.py` — add `request`, `redirect`, `url_for`, `session` to the Flask import; set `app.secret_key`; expand the `/register` route to `methods=["GET", "POST"]` and add the POST handling (validate → call `create_user` → set session → redirect; on error re-render `register.html` with an `error` string).
- `database/db.py` — add `create_user()` and `get_user_by_email()`.
- `templates/register.html` — swap hardcoded action for `url_for('register')`.

## Files to create
None.

## New dependencies
No new dependencies. `werkzeug` (3.1.6) is already in `requirements.txt` and `generate_password_hash` is already used in `database/db.py`.

## Rules for implementation
- No SQLAlchemy or ORMs — raw `sqlite3` via the existing `get_db()` only.
- Parameterised queries only (`?` placeholders) — never f-strings in SQL.
- Passwords hashed with `werkzeug.security.generate_password_hash` — never store plaintext.
- DB logic belongs in `database/db.py`, never inline in the route.
- Use `url_for()` for every internal link — no hardcoded URLs.
- All templates extend `base.html`; no inline `<style>` tags. Reuse the existing `.auth-error` class for errors; use CSS variables, never hardcoded hex values.
- Error handling uses the existing passed-in `error` template variable pattern (re-render `register.html` with `error="..."`), not Flask `flash()` — `base.html` has no flash loop, and this step should not add one.
- Flask only, SQLite only, vanilla JS only. App stays on port 5001.
- `app.secret_key` must be set (sessions require it); do not commit a real production secret — a dev-level constant or env-var read is acceptable for this step.
- Validate server-side: name/email/password non-empty, password minimum length (match the template's "Min. 8 characters" hint → 8), and reject duplicate emails by catching `sqlite3.IntegrityError` (and/or checking `get_user_by_email` first), re-rendering with a clear `error`.

## Definition of done
Each item is verifiable by running the app (`python app.py`, port 5001) and `pytest`:
- [ ] `GET /register` still renders the form with a 200.
- [ ] Submitting valid, unused credentials creates exactly one new row in `users` with a non-plaintext `password_hash`, and redirects (302) away from `/register`.
- [ ] After a successful registration the user is logged in — `session` carries the new user's id.
- [ ] Submitting an email that already exists re-renders `register.html` with a visible error in the `.auth-error` box and creates no new row.
- [ ] Submitting empty fields or a password shorter than 8 characters re-renders with an error and creates no row.
- [ ] `register.html` uses `url_for('register')` for the form action — no hardcoded URL remains.
- [ ] No new pip packages were added; `requirements.txt` is unchanged.
- [ ] Passwords are verifiable with `werkzeug.security.check_password_hash` (confirms correct hashing for Step 3 login).
