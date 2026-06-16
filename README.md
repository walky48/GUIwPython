# Recipe Manager

Desktop recipe manager built with Python `tkinter` and `sqlite3` for a GUI Programming course project.

## Run in your browser — no setup (GitHub Codespaces)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/walky48/GUIwPython)

1. Click the badge above (a free GitHub account is enough). A cloud dev
   environment builds automatically — this takes ~2–3 minutes the first time.
2. When it's ready a **Desktop (noVNC)** tab opens in the browser. If it asks
   for a password, type `vscode`. (You can also open it manually from the
   **Ports** tab → port `6080`.)
3. In the VS Code terminal at the bottom, run:
   ```
   python3 main.py
   ```
4. The Recipe Manager window appears inside the browser desktop. 🎉

## Run locally

Requires Python 3 with `tkinter` (bundled with most Python installs;
on Debian/Ubuntu: `sudo apt-get install python3-tk`).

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
