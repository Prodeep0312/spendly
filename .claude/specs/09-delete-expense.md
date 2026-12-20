# Spec: Delete Expense

## Overview
Replaces the `GET /expenses/<id>/delete` stub with a working delete flow. A logged-in user can remove any of their own expenses from the profile page by submitting a small inline POST form next to each transaction row. The route verifies ownership, calls a new `delete_expense()` DB helper, and redirects back to `/profile`. Because deletion is irreversible, the route is POST-only — no bare GET link — which also prevents accidental deletion via link prefetch or history replay.

## Depends on
- Step 01 — Database setup (`expenses` table, `get_db()`)
- Step 03 — Session authentication
- Step 04/05 — Profile page with transaction list (where the Delete button lives)
- Step 08 — `get_expense_by_id()` helper (already in `database/db.py`; reused here)

## Routes
- `POST /expenses/<int:id>/delete` — auth-guard → 404-guard → ownership check → delete → redirect to `/profile` — logged-in only

> The existing stub is `GET`; this spec replaces it with `POST` and removes the GET handler entirely. No confirmation page is needed — the inline form acts as the confirmation step.

## Database changes
No new tables or columns. One new helper in `database/db.py`:

```python
def delete_expense(expense_id):
    """Delete the expense row with the given id."""
```

Runs `DELETE FROM expenses WHERE id = ?` via a parameterized query; opens `get_db()`, commits, closes. Returns nothing.

## Templates
- **Modify:** `templates/profile.html` — add a Delete `<form>` per transaction row alongside the existing Edit link:
  ```html
  <form method="post" action="{{ url_for('delete_expense', id=txn['id']) }}"
        style="display:inline">
    <button type="submit" class="btn-delete">Delete</button>
  </form>
  ```
  Button styled via a new CSS class — no inline styles.

## Files to change
- `app.py` — replace the GET stub with a POST-only `delete_expense` route; import `delete_expense` from `database.db`
- `database/db.py` — add `delete_expense(expense_id)` helper
- `templates/profile.html` — add Delete form per transaction row

## Files to create
No new files required.

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only — `DELETE FROM expenses WHERE id = ?`
- Passwords hashed with werkzeug (unchanged, no password logic here)
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Auth guard first: `session.get("user_id")` missing → `redirect(url_for("login"))`
- 404 guard second: `get_expense_by_id(id)` returns `None` → `abort(404)`
- Ownership check third: `expense["user_id"] != session["user_id"]` → `abort(403)`
- Route must be `methods=["POST"]` only — no GET handler; a bare GET to this URL should return 405
- DB logic stays in `database/db.py` — no inline SQL in `app.py`
- After successful delete: `redirect(url_for("profile"))`

## Definition of done
- [ ] `POST /expenses/<id>/delete` while logged out → redirects to `/login`
- [ ] `POST /expenses/<id>/delete` for a non-existent id → HTTP 404
- [ ] `POST /expenses/<id>/delete` for another user's expense → HTTP 403
- [ ] Valid `POST` deletes the row from the `expenses` table and redirects to `/profile`
- [ ] Deleted expense no longer appears in the transaction list on `/profile`
- [ ] Summary stats on `/profile` update correctly after deletion (count decreases, total changes)
- [ ] Each transaction row on `/profile` has a working Delete button alongside the Edit link
- [ ] `GET /expenses/<id>/delete` returns HTTP 405 (method not allowed)
- [ ] `delete_expense()` in `database/db.py` uses a parameterized query
- [ ] No new pip packages added; `requirements.txt` unchanged
