# Recipe Manager

Desktop recipe manager built with Python `tkinter` and `sqlite3` for a GUI Programming course project.

## Run

```
python3 main.py
```

## Files

- `main.py` — entry point (login flow, then main window)
- `db.py` — every SQL query lives here
- `auth.py` — signup, login, password hashing
- `session.py` — current user state
- `seed_data.py` — starter recipes + holidays + default tags
- `dateutil_dmy.py` — ISO ↔ DD-MM-YYYY date helpers
- `holidays.py` — holiday lookups
- `login_view.py` — Sign In / Sign Up Toplevel
- `main_window.py` — main 4-tab window
- `home_view.py` — Home tab
- `recipes_view.py` — Recipes tab + filter bar + detail pane
- `recipe_form.py` — Add / Edit Recipe Toplevel
- `collections_view.py` — Collections tab + dialogs
- `calendar_view.py` — Calendar tab (Month / Week / Today) + Schedule + Events + Shopping List
- `recipes.db` — generated on first launch
- `ELEMENTS_USED.md` — every widget, SQL feature, and Python concept used (presentation reference)
- `SCHEMA.md` — final database schema
- `presentation_plan.md` — demo flow + slide outline
