# Elements Used — Recipe Manager

Inventory of every Python feature, tkinter widget, and SQLite construct used in this project. Useful as a reference for the course presentation.

---

## Python language features

| Feature | Where used |
|---------|------------|
| Functions (functional style throughout) | every module |
| Module-level globals | `session.py` (`_current_user_id`) |
| Tuples + list-of-tuples | `seed_data.BUILTIN_RECIPES` |
| Dictionaries | `seed_data.EID_AL_FITR_DATES`, `state = {...}` closures |
| Custom exceptions | `auth.AuthError`, `db.DefaultCollectionError`, `db.MealPlanError` |
| Closures + inner functions | view modules (refresh, on_select callbacks) |
| Default arguments | most `db.*` query helpers |
| `if __name__ == "__main__"` | `main.py` |
| F-strings | every label / message in the UI |

## Standard library

| Module | What for |
|--------|----------|
| `tkinter` / `tkinter.ttk` | the entire UI |
| `tkinter.messagebox` | confirmation dialogs and error popups |
| `sqlite3` | persistent storage (`db.py`) |
| `hashlib` | password hashing — SHA-256 (`auth.hash_password`) |
| `secrets` | cryptographic salt generation (`auth.make_salt`) |
| `datetime` | every date computation |
| `calendar.monthcalendar` / `calendar.monthrange` | month grid layout (no third-party calendar lib) |
| `random.Random(seed)` | stable daily Pick of the Day |
| `os` | locating the DB file relative to the script |

## tkinter / ttk widgets

| Widget / feature | Where used |
|------------------|------------|
| `tk.Tk` (with `withdraw()`) | `main.py` — implicit root, hidden so only Toplevels show |
| `tk.Toplevel` | login window, main window, every dialog |
| `tk.Menu` | main window File menu (Logout, Exit) |
| `tk.Listbox` | recipe list, collections list, picker dialogs, manage events list |
| `tk.Text` | recipe ingredients, instructions, shopping list, descriptions |
| `tk.Spinbox` | recipe rating |
| `tk.Label` | text labels and clickable calendar day cells |
| `tk.Frame` | colour swatches in calendar legend |
| `tk.StringVar` / `tk.IntVar` / `tk.BooleanVar` | every form field |
| `ttk.Notebook` | login (Sign In / Sign Up), main window (4 tabs), Calendar (Month / Week / Today) |
| `ttk.Frame` / `ttk.LabelFrame` | layout containers and card grouping |
| `ttk.Label` | every text label |
| `ttk.Entry` (incl. `show='*'`) | text inputs (passwords masked) |
| `ttk.Button` | actions, navigation, dialogs |
| `ttk.Combobox(state='readonly')` | category, min-rating, tag filters; recipe form category |
| `ttk.Radiobutton` | Schedule Meal — recipe vs collection |
| `ttk.Checkbutton` | recipe form collection assignment, event repeats-yearly |
| `ttk.Scrollbar` | recipes list scrollbar |
| `ttk.Separator` | celebrations card row dividers |
| `<<ListboxSelect>>` virtual event | listbox selection handlers |
| `<Button-1>` bind on labels | clickable calendar day cells |
| `Toplevel.transient(root)` + `grab_set()` | modal-feeling dialogs |
| `Toplevel.wait_window()` | synchronous prompt for rename input |
| `protocol("WM_DELETE_WINDOW", ...)` | clean app exit on window close |
| `pack()` + `grid()` layout managers | both used appropriately |
| `tk.StringVar.trace_add('write', ...)` | Schedule Meal preview list auto-update |
| `cursor='hand2'` | clickable calendar cells |

## SQLite features

| Feature | Where used |
|---------|------------|
| `PRAGMA foreign_keys = ON` | `db.connect` |
| `CREATE TABLE IF NOT EXISTS` | `db.SCHEMA_SQL` |
| `PRIMARY KEY AUTOINCREMENT` | every surrogate-key table |
| `FOREIGN KEY ... ON DELETE CASCADE` | `recipes.user_id`, `ingredients`, junctions, `user_events` |
| `FOREIGN KEY ... ON DELETE SET NULL` | `meal_plans.recipe_id`, `meal_plans.collection_id` |
| `UNIQUE` constraint | `users.username`, `tags.name`, composite on `collections (user_id, name)` |
| `CHECK` constraint | `meal_plans` (recipe_id XOR collection_id) |
| Composite primary key | `recipe_tags`, `recipe_collections` |
| `INSERT OR IGNORE` | tag get-or-create, idempotent junction inserts |
| `JOIN` on junction tables | filter recipes by tag, list recipes in a collection |
| `LEFT JOIN` | querying recipes with optional tag rows |
| Multi-table 3-way `JOIN` | combined shopping list (`ingredients ⨝ recipes ⨝ recipe_collections`) |
| Range query `BETWEEN ? AND ?` | meal plans, holidays, events in a month/week |
| `LIKE` with wildcards | recipe title search |
| `COLLATE NOCASE` | case-insensitive ordering |
| `ORDER BY ... LIMIT ?` | upcoming holidays |
| Multi-statement transaction (`try / commit / rollback`) | recipe writes atomic across `recipes` + `ingredients` + `recipe_tags` + `recipe_collections` |
| Parameterised queries (`?`) | every query — defends against SQL injection |
| `executescript()` | one-shot schema creation |
| Custom guard exception layer | `DefaultCollectionError`, `MealPlanError` |

## Database schema (relationships demonstrated)

| Pattern | Example |
|---------|---------|
| One-to-many | `users` → `recipes`, `recipes` → `ingredients` |
| Many-to-many (junction table) | `recipes` ↔ `tags`, `recipes` ↔ `collections` |
| Mutually-exclusive optional FK | `meal_plans` (recipe XOR collection, enforced by CHECK) |
| Application-side recurrence expansion | `db.list_events_in_range` expands `repeat_yearly` rows in Python |

## Architecture / Python patterns

| Pattern | Where used |
|---------|------------|
| Multi-file functional Python (no classes) | every module |
| Hidden Tk root with Toplevel-only UI | `main.py` |
| Function-style view modules with `build_*` / `open_*` entry points | every view file |
| Module-level callback wiring (closures) | login → main → logout cycle in `main.py` |
| Single source of truth for constants | `recipes_view.CATEGORIES` imported by `recipe_form` |
| Modal dialog pattern | Toplevel + `transient` + `grab_set` |
| Optional callback parameters (`on_saved`, `on_done`, `on_changed`) | every dialog |
| Cross-view refresh chain | scheduling a meal updates Home, Month, Week, Today |
| Lazy import inside callback | `from calendar_view import open_schedule_dialog` in `home_view` (avoids circular imports) |
| State carried via outer dict | `state = {...}` captured by closures for refresh() |
| Date-format boundary | `dateutil_dmy` module: ISO storage, DD-MM-YYYY display |
| Polymorphic merge (holidays + events into one list) | `home_view._gather_upcoming` |
| Color-precedence rendering | calendar: today > scheduled > event > holiday > default |
