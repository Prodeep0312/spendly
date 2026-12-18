# Spec: Add Expense

## Overview
Step 7 upgrades the `/expenses/add` stub into a working form that lets a
logged-in user record a new expense. A GET request renders the form; a POST
request validates the input, inserts a row into the `expenses` table, and
redirects to the profile page. This is the first write path for user-generated
data in Spendly and establishes the validation and insert pattern that the
edit route (Step 8) will reuse.

## Depends on
- Step 1: Database setup (`expenses` table and `get_db()` exist)
- Step 3: Login / Logout (`session["user_id"]` is set on login)
- Step 4 / 5: Profile page (the redirect destination after a successful add, and
  the transaction list that must reflect the new expense)

## Routes
- `GET /expenses/add` — renders the add-expense form — logged-in only
- `POST /expenses/add` — processes the form; inserts the expense and redirects
  to `/profile` on success, or re-renders the form with an error message and
  sticky field values on failure — logged-in only

## Database changes
No schema changes. The `expenses` table already has every required column:
`user_id`, `amount`, `category`, `date`, `description`.

One new helper function must be added to **`database/db.py`**:

```python
def add_expense(user_id, amount, category, date, description):
    """Insert one expense row. Returns the new row's id."""
```

- Uses a parameterized `INSERT INTO expenses (user_id, amount, category, date, description) VALUES (?, ?, ?, ?, ?)`
- Opens a connection via `get_db()`, commits, closes, and returns `cur.lastrowid`

## Templates
- **Create:** `templates/expense_add.html`
  - Extends `base.html`
  - `{% block title %}Add Expense – Spendly{% endblock %}`
  - Form fields: `amount` (number, step 0.01, min 0.01), `category` (select),
    `date` (date input), `description` (text input, optional)
  - Category `<select>` lists exactly: Food, Transport, Bills, Health,
    Entertainment, Shopping, Other
  - On re-render after a POST error: repopulate all fields with previously
    submitted values (`{{ amount }}`, `{{ category }}`, `{{ date }}`,
    `{{ description }}`)
  - Display `{{ error }}` prominently when present
  - "Cancel" link back to `{{ url_for('profile') }}`
  - Use ₹ symbol in the amount label

## Files to change
- `app.py`
  - Import `add_expense` from `database.db`
  - Replace the existing one-line stub for `GET /expenses/add` with a full
    GET + POST route

## Files to create
- `templates/expense_add.html` — the add-expense form
- `static/css/expense_add.css` — page-specific styles (linked via
  `{% block head %}` in the template, following the `landing.css` pattern)

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs — raw `sqlite3` only via `get_db()`
- Parameterized queries only — never f-strings or `.format()` in SQL
- Use CSS variables (`--accent`, `--danger`, `--border`, etc.) — never hardcode hex values
- All templates extend `base.html`
- Unauthenticated access to either method must redirect to `url_for('login')` —
  never return a bare string or use `abort()`
- **Amount validation:** must be a parseable positive float greater than 0;
  reject empty string, non-numeric input, 0, and negative values
- **Category validation:** must be one of the 7 fixed values — reject anything
  else, including an empty selection
- **Date validation:** reuse the existing `_parse_date()` helper already in
  `app.py`; reject empty or malformed dates
- **Description:** optional — treat missing or empty string as `None` before
  passing to `add_expense()`
- On POST **success:** `return redirect(url_for('profile'))` — do not render a template
- On POST **error:** re-render `expense_add.html` passing `error=`, `amount=`,
  `category=`, `date=`, `description=` so all fields stay populated
- Currency displays as ₹ (Indian Rupee) — not £ or $

## Definition of done
- [ ] Visiting `GET /expenses/add` while logged out redirects to `/login`
- [ ] Visiting `GET /expenses/add` while logged in renders a form with amount,
  category (select with 7 options), date, and description fields
- [ ] Submitting the form with valid data (e.g. ₹25.00 / Food / today / "Lunch")
  inserts the expense and redirects to `/profile`
- [ ] The newly added expense appears in the transaction list on the profile page
- [ ] Submitting with an empty amount shows an inline error; all other fields
  retain their submitted values
- [ ] Submitting with amount `0` or a negative number shows a validation error
- [ ] Submitting with a non-numeric amount shows a validation error
- [ ] Submitting without selecting a category shows a validation error
- [ ] Submitting with an empty or invalid date shows a validation error
- [ ] Submitting with no description succeeds (description is optional)
- [ ] The form page uses `base.html` layout (navbar and footer are present)
- [ ] All styles use CSS variables — no hardcoded colour values
