# Spec: Date Filter for Profile Page

## Overview
Adds a date range filter to the existing `/profile` page so users can narrow the
transaction table, summary stats, and category breakdown to a specific period.
The filter is submitted as a standard HTML GET form (`?start=YYYY-MM-DD&end=YYYY-MM-DD`),
keeping the URL bookmarkable and the implementation entirely server-side with no JS changes.
When no filter is active the page behaves exactly as today (last 10 transactions, lifetime
stats). When a filter is active all three data sections reflect only the selected range.

## Depends on
- Step 05 — Backend routes for profile page (live SQLite data, `get_summary_stats`,
  `get_recent_transactions`, `get_category_breakdown` all exist in `database/queries.py`)

## Routes
No new routes — the existing `GET /profile` route is extended to read optional
`start` and `end` query parameters.

## Database changes
No database changes. The `expenses.date` column already stores ISO-format `YYYY-MM-DD`
strings, which sort and compare correctly as text.

## Templates
- **Modify:** `templates/profile.html`
  - Replace hardcoded "Recent Transactions" heading with a dynamic `{{ filter_label }}`
  - Add a date filter `<form method="get">` above the transaction table with two
    `<input type="date">` fields (`name="start"`, `name="end"`) that repopulate on reload
  - Show a "Clear" link back to `/profile` when a filter is active

## Files to change
- `database/queries.py` — add optional `start_date`/`end_date` params to three helpers
- `app.py` — parse + validate query params; pass dates and `filter_label` to template
- `templates/profile.html` — add filter form and dynamic heading
- `static/css/profile.css` — add filter form styles

## Files to create
None.

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs — raw `sqlite3` only
- Parameterised queries only — `?` placeholders, never f-strings in SQL
- Passwords hashed with werkzeug (unchanged, no auth changes)
- Use CSS variables — never hardcode hex values in new CSS rules
- All templates extend `base.html`
- Date validation must use `datetime.strptime(value, "%Y-%m-%d")` in a try/except;
  an invalid or missing value silently falls back to `None` (unfiltered behaviour)
- DB logic stays in `database/queries.py` — the route only parses params and renders
- When both dates are `None`, `get_transactions_in_range` returns the 10 most recent
  rows (preserving existing behaviour); when either date is supplied, return all matching
  rows with no LIMIT
- Stats and breakdown helpers must also accept `start_date`/`end_date`; when supplied
  they filter the aggregation to that range

## Definition of done
- [ ] `GET /profile` with no params → heading "Recent Transactions", up to 10 rows,
      stats reflect all-time data
- [ ] `GET /profile?start=2026-12-01&end=2026-12-31` → heading "Transactions: 1 Dec – 31 Dec 2026",
      only December rows shown, stats and breakdown reflect December data only
- [ ] `GET /profile?start=2099-01-01&end=2099-01-31` → table is empty (no rows), stats show
      ₹0.00 / 0 transactions / top category "—"
- [ ] `GET /profile?start=not-a-date` → silently ignored, page loads as unfiltered
- [ ] Filter form `<input type="date">` fields repopulate with the submitted values after submit
- [ ] "Clear" link appears when a filter is active and returns to unfiltered view
- [ ] No inline `style=""` hex colour values anywhere in the rendered HTML
- [ ] All existing profile page tests (`tests/test_profile.py`, `tests/test_backend_connection.py`)
      still pass after the change
