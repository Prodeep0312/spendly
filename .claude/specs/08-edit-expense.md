# Spec: Edit Expense

## Overview
This feature lets a logged-in user correct a previously recorded expense. Clicking an
edit link on the profile page opens a pre-filled form; submitting it updates the row
in the database and redirects back to the profile. It replaces the Step 8 stub route
(`GET /expenses/<int:id>/edit`) with a fully working GET + POST pair and adds the
necessary DB helpers.

## Depends on
- Step 01 — Database Setup (`init_db`, schema for `expenses` table)
- Step 03 — Login / Logout (session-based auth)
- Step 04 — Profile Page (transaction list where edit links live)
- Step 07 — Add Expense (establishes the `add_expense` DB helper pattern this step mirrors)

## Routes
- `GET  /expenses/<int:id>/edit` — render pre-filled edit form — logged-in only
- `POST /expenses/<int:id>/edit` — validate and persist updated expense — logged-in only

## Database changes
No new tables or columns required.

Two new helper functions must be added to `database/db.py`:

1. **`get_expense_by_id(expense_id)`** — returns the `expenses` row for the given id,
   or `None` if it does not exist.
2. **`update_expense(expense_id, amount, category, date, description)`** — issues an
   `UPDATE expenses SET … WHERE id = ?` using parameterised placeholders.

## Templates
- **Create:** `templates/expense_edit.html` — edit form pre-populated with existing
  values; reuses the same field set as `expense_add.html` (amount, category, date,
  description) plus a hidden or URL-driven expense id; extends `base.html`.
- **Modify:** `templates/profile.html` — add an "Edit" link/button next to each
  transaction row that points to `url_for('edit_expense', id=txn['id'])`.

## Files to change
- `app.py` — replace the stub `edit_expense` view with GET + POST logic; import
  `get_expense_by_id` and `update_expense` from `database.db`.
- `database/db.py` — add `get_expense_by_id()` and `update_expense()`.
- `templates/profile.html` — add edit link per transaction row.

## Files to create
- `templates/expense_edit.html`

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs — raw `sqlite3` only.
- Parameterised queries only — never f-strings in SQL.
- Passwords hashed with werkzeug — not relevant here but do not change auth code.
- Use CSS variables — never hardcode hex values in any template or stylesheet.
- All templates extend `base.html`.
- **Ownership check** — after fetching the expense with `get_expense_by_id`, verify
  `expense['user_id'] == session['user_id']`; call `abort(403)` if not.
- **404 guard** — if `get_expense_by_id` returns `None`, call `abort(404)`.
- **Auth guard** — redirect to login if `session.get('user_id')` is falsy (same
  pattern as `add_expense`).
- Validation rules are identical to Step 07:
  - Amount: positive float, > 0.
  - Category: must be one of the seven fixed `CATEGORIES`.
  - Date: valid `YYYY-MM-DD` via the existing `_parse_date()` helper.
- On validation failure, re-render `expense_edit.html` with an `error` message and
  preserve the submitted (invalid) values so the user does not lose their edits.
- On success, redirect to `url_for('profile')`.
- Route function has one responsibility: validate input, call DB helper, redirect or
  re-render. No inline SQL.

## Definition of done
- [ ] Visiting `/expenses/<id>/edit` while logged out redirects to `/login`.
- [ ] Visiting `/expenses/<id>/edit` for an expense that belongs to a different user
      returns HTTP 403.
- [ ] Visiting `/expenses/<id>/edit` for a non-existent id returns HTTP 404.
- [ ] `GET /expenses/<id>/edit` renders a form with all four fields pre-filled with the
      expense's current values.
- [ ] Submitting the form with an invalid amount re-renders the form with an error
      message and does not update the database.
- [ ] Submitting the form with an invalid category re-renders the form with an error
      message and does not update the database.
- [ ] Submitting the form with an invalid date re-renders the form with an error
      message and does not update the database.
- [ ] Submitting a valid form updates the expense row and redirects to `/profile`.
- [ ] The updated values (amount, category, date, description) are visible on the
      profile page after a successful edit.
- [ ] Each transaction row on the profile page has a working "Edit" link.
