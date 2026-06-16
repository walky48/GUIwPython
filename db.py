"""SQLite layer for the recipe manager.

All SQL lives here. UI modules import functions from this module — they never
write SQL directly. This keeps a clean separation between data and presentation.
"""
import os
import sqlite3

DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "recipes.db")


def connect(db_path=DEFAULT_DB_PATH):
    """Open (or create) the SQLite database and return a connection.

    Foreign keys are enabled on every connection (SQLite has them off by default).
    Row factory is set to sqlite3.Row so query results behave like dictionaries.
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    username        TEXT NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    password_salt   TEXT NOT NULL,
    created_at      TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS recipes (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    title           TEXT NOT NULL,
    category        TEXT NOT NULL,
    instructions    TEXT NOT NULL,
    rating          INTEGER DEFAULT 0,
    is_builtin      INTEGER NOT NULL DEFAULT 0,
    user_id         INTEGER,
    created_at      TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS ingredients (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    recipe_id       INTEGER NOT NULL,
    name            TEXT NOT NULL,
    quantity        REAL,
    unit            TEXT,
    sort_order      INTEGER DEFAULT 0,
    FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tags (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS recipe_tags (
    recipe_id       INTEGER NOT NULL,
    tag_id          INTEGER NOT NULL,
    PRIMARY KEY (recipe_id, tag_id),
    FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id)    REFERENCES tags(id)    ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS collections (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    name            TEXT NOT NULL,
    description     TEXT,
    is_default      INTEGER NOT NULL DEFAULT 0,
    UNIQUE (user_id, name),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS recipe_collections (
    recipe_id       INTEGER NOT NULL,
    collection_id   INTEGER NOT NULL,
    PRIMARY KEY (recipe_id, collection_id),
    FOREIGN KEY (recipe_id)     REFERENCES recipes(id)     ON DELETE CASCADE,
    FOREIGN KEY (collection_id) REFERENCES collections(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS meal_plans (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    plan_date       TEXT NOT NULL,
    recipe_id       INTEGER,
    collection_id   INTEGER,
    notes           TEXT,
    FOREIGN KEY (user_id)       REFERENCES users(id)       ON DELETE CASCADE,
    FOREIGN KEY (recipe_id)     REFERENCES recipes(id)     ON DELETE SET NULL,
    FOREIGN KEY (collection_id) REFERENCES collections(id) ON DELETE SET NULL,
    CHECK (
        (recipe_id IS NOT NULL AND collection_id IS NULL) OR
        (recipe_id IS NULL AND collection_id IS NOT NULL)
    )
);

CREATE TABLE IF NOT EXISTS holidays (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL,
    holiday_date    TEXT NOT NULL,
    suggested_tag   TEXT
);

CREATE TABLE IF NOT EXISTS user_events (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    name            TEXT NOT NULL,
    event_date      TEXT NOT NULL,
    repeat_yearly   INTEGER NOT NULL DEFAULT 0,
    notes           TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
"""


def init_schema(conn):
    """Create all tables (idempotent — safe to call on every launch)."""
    conn.executescript(SCHEMA_SQL)
    conn.commit()


def create_user(conn, username, password_hash, password_salt):
    """Insert a new user. Returns the new user's id."""
    cursor = conn.execute(
        "INSERT INTO users (username, password_hash, password_salt) VALUES (?, ?, ?)",
        (username, password_hash, password_salt),
    )
    conn.commit()
    return cursor.lastrowid


def get_user_by_username(conn, username):
    """Return the user row or None if not found."""
    return conn.execute(
        "SELECT id, username, password_hash, password_salt, created_at "
        "FROM users WHERE username = ?",
        (username,),
    ).fetchone()


def create_default_collection(conn, user_id):
    """Create the user's default 'My Collection'. Returns the new collection id."""
    cursor = conn.execute(
        "INSERT INTO collections (user_id, name, description, is_default) "
        "VALUES (?, 'My Collection', 'Recipes you have created or saved.', 1)",
        (user_id,),
    )
    conn.commit()
    return cursor.lastrowid


def recipe_count(conn):
    return conn.execute("SELECT COUNT(*) AS c FROM recipes").fetchone()["c"]


def insert_builtin_recipe(conn, title, category, instructions, rating):
    """Insert a built-in recipe (user_id NULL, is_builtin=1). Returns new id."""
    cursor = conn.execute(
        "INSERT INTO recipes (title, category, instructions, rating, is_builtin, user_id) "
        "VALUES (?, ?, ?, ?, 1, NULL)",
        (title, category, instructions, rating),
    )
    return cursor.lastrowid


def insert_ingredient(conn, recipe_id, name, quantity, unit, sort_order):
    conn.execute(
        "INSERT INTO ingredients (recipe_id, name, quantity, unit, sort_order) "
        "VALUES (?, ?, ?, ?, ?)",
        (recipe_id, name, quantity, unit, sort_order),
    )


def insert_or_get_tag(conn, name):
    """Idempotently get-or-create a tag. Returns its id."""
    conn.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (name,))
    row = conn.execute("SELECT id FROM tags WHERE name = ?", (name,)).fetchone()
    return row["id"]


def link_recipe_tag(conn, recipe_id, tag_id):
    conn.execute(
        "INSERT OR IGNORE INTO recipe_tags (recipe_id, tag_id) VALUES (?, ?)",
        (recipe_id, tag_id),
    )


def holiday_count(conn):
    return conn.execute("SELECT COUNT(*) AS c FROM holidays").fetchone()["c"]


def insert_holiday(conn, name, holiday_date, suggested_tag):
    conn.execute(
        "INSERT INTO holidays (name, holiday_date, suggested_tag) VALUES (?, ?, ?)",
        (name, holiday_date, suggested_tag),
    )


class DefaultCollectionError(Exception):
    """Raised when trying to mutate the default collection in disallowed ways."""
    pass


def list_user_collections(conn, user_id):
    """Return all collections for a user, default first then alphabetical."""
    return conn.execute(
        "SELECT id, name, description, is_default "
        "FROM collections WHERE user_id = ? "
        "ORDER BY is_default DESC, name COLLATE NOCASE ASC",
        (user_id,),
    ).fetchall()


def get_collection(conn, collection_id):
    return conn.execute(
        "SELECT id, user_id, name, description, is_default "
        "FROM collections WHERE id = ?",
        (collection_id,),
    ).fetchone()


def create_collection(conn, user_id, name, description=""):
    cursor = conn.execute(
        "INSERT INTO collections (user_id, name, description, is_default) "
        "VALUES (?, ?, ?, 0)",
        (user_id, name.strip(), description.strip() or None),
    )
    conn.commit()
    return cursor.lastrowid


def rename_collection(conn, collection_id, new_name):
    row = get_collection(conn, collection_id)
    if row is None:
        return
    if row["is_default"]:
        raise DefaultCollectionError("The default collection cannot be renamed.")
    conn.execute(
        "UPDATE collections SET name = ? WHERE id = ?",
        (new_name.strip(), collection_id),
    )
    conn.commit()


def delete_collection(conn, collection_id):
    row = get_collection(conn, collection_id)
    if row is None:
        return
    if row["is_default"]:
        raise DefaultCollectionError("The default collection cannot be deleted.")
    conn.execute("DELETE FROM collections WHERE id = ?", (collection_id,))
    conn.commit()


def list_all_tags(conn):
    return conn.execute(
        "SELECT id, name FROM tags ORDER BY name COLLATE NOCASE"
    ).fetchall()


def list_tags_for_recipe(conn, recipe_id):
    return conn.execute(
        "SELECT t.id, t.name FROM tags t "
        "JOIN recipe_tags rt ON rt.tag_id = t.id "
        "WHERE rt.recipe_id = ? "
        "ORDER BY t.name",
        (recipe_id,),
    ).fetchall()


def list_ingredients_for_recipe(conn, recipe_id):
    return conn.execute(
        "SELECT id, name, quantity, unit, sort_order "
        "FROM ingredients WHERE recipe_id = ? "
        "ORDER BY sort_order, id",
        (recipe_id,),
    ).fetchall()


def list_collections_for_recipe(conn, recipe_id, user_id):
    """Only returns user-owned collections containing the recipe."""
    return conn.execute(
        "SELECT c.id, c.name, c.is_default FROM collections c "
        "JOIN recipe_collections rc ON rc.collection_id = c.id "
        "WHERE rc.recipe_id = ? AND c.user_id = ? "
        "ORDER BY c.is_default DESC, c.name",
        (recipe_id, user_id),
    ).fetchall()


def list_visible_recipes_for_user(conn, user_id, search=None, category=None,
                                  min_rating=None, tag=None):
    """Recipes the user owns. Filters compose with AND."""
    sql = (
        "SELECT DISTINCT r.id, r.title, r.category, r.rating, r.is_builtin "
        "FROM recipes r "
    )
    where = ["r.user_id = ?"]
    params = [user_id]

    if tag:
        sql += "JOIN recipe_tags rt ON rt.recipe_id = r.id JOIN tags t ON t.id = rt.tag_id "
        where.append("t.name = ?")
        params.append(tag)
    if search:
        where.append("LOWER(r.title) LIKE ?")
        params.append(f"%{search.lower().strip()}%")
    if category:
        where.append("r.category = ?")
        params.append(category)
    if min_rating is not None:
        where.append("r.rating >= ?")
        params.append(int(min_rating))

    sql += "WHERE " + " AND ".join(where) + " ORDER BY r.title COLLATE NOCASE"
    return conn.execute(sql, params).fetchall()


def get_recipe_detail(conn, recipe_id, user_id=None):
    """Return a dict with keys: recipe, ingredients, tags, collections.

    `collections` is filtered to the user's own collections when user_id is given,
    and an empty list otherwise.
    """
    recipe = conn.execute(
        "SELECT id, title, category, instructions, rating, is_builtin, user_id, created_at "
        "FROM recipes WHERE id = ?",
        (recipe_id,),
    ).fetchone()
    if recipe is None:
        return None
    return {
        "recipe": recipe,
        "ingredients": list_ingredients_for_recipe(conn, recipe_id),
        "tags": list_tags_for_recipe(conn, recipe_id),
        "collections": list_collections_for_recipe(conn, recipe_id, user_id) if user_id else [],
    }


def _replace_relations_for_recipe(conn, recipe_id, ingredients, tag_names, collection_ids):
    """Helper: clear all dependent rows for a recipe and re-insert the new lists.

    Caller wraps this in a transaction.
    """
    conn.execute("DELETE FROM ingredients WHERE recipe_id = ?", (recipe_id,))
    conn.execute("DELETE FROM recipe_tags WHERE recipe_id = ?", (recipe_id,))
    conn.execute("DELETE FROM recipe_collections WHERE recipe_id = ?", (recipe_id,))

    for i, (name, qty, unit) in enumerate(ingredients):
        if not name or not name.strip():
            continue
        insert_ingredient(conn, recipe_id, name.strip(), qty, (unit or "").strip(), i)

    for tname in tag_names:
        tname = (tname or "").strip()
        if not tname:
            continue
        tag_id = insert_or_get_tag(conn, tname)
        link_recipe_tag(conn, recipe_id, tag_id)

    for cid in collection_ids:
        conn.execute(
            "INSERT OR IGNORE INTO recipe_collections (recipe_id, collection_id) VALUES (?, ?)",
            (recipe_id, cid),
        )


def create_user_recipe(conn, user_id, recipe, ingredients, tag_names, collection_ids):
    """Insert a user recipe with all relations atomically. Returns the new id.

    `recipe` is a dict with keys: title, category, instructions, rating.
    """
    try:
        cur = conn.execute(
            "INSERT INTO recipes (title, category, instructions, rating, "
            "                     is_builtin, user_id) "
            "VALUES (?, ?, ?, ?, 0, ?)",
            (recipe["title"].strip(), recipe["category"], recipe["instructions"],
             int(recipe.get("rating") or 0), user_id),
        )
        recipe_id = cur.lastrowid
        _replace_relations_for_recipe(conn, recipe_id, ingredients, tag_names, collection_ids)
        conn.commit()
        return recipe_id
    except Exception:
        conn.rollback()
        raise


def update_user_recipe(conn, recipe_id, recipe, ingredients, tag_names, collection_ids):
    """Replace a user recipe's fields and all its relations atomically."""
    try:
        conn.execute(
            "UPDATE recipes SET title = ?, category = ?, instructions = ?, rating = ? "
            "WHERE id = ?",
            (recipe["title"].strip(), recipe["category"], recipe["instructions"],
             int(recipe.get("rating") or 0), recipe_id),
        )
        _replace_relations_for_recipe(conn, recipe_id, ingredients, tag_names, collection_ids)
        conn.commit()
    except Exception:
        conn.rollback()
        raise


def delete_user_recipe(conn, recipe_id):
    conn.execute("DELETE FROM recipes WHERE id = ? AND is_builtin = 0", (recipe_id,))
    conn.commit()


def add_recipe_to_collection(conn, recipe_id, collection_id):
    """Idempotent."""
    conn.execute(
        "INSERT OR IGNORE INTO recipe_collections (recipe_id, collection_id) "
        "VALUES (?, ?)",
        (recipe_id, collection_id),
    )
    conn.commit()


def remove_recipe_from_collection(conn, recipe_id, collection_id):
    conn.execute(
        "DELETE FROM recipe_collections "
        "WHERE recipe_id = ? AND collection_id = ?",
        (recipe_id, collection_id),
    )
    conn.commit()


def list_recipes_in_collection(conn, collection_id):
    return conn.execute(
        "SELECT r.id, r.title, r.category, r.rating, r.is_builtin "
        "FROM recipes r "
        "JOIN recipe_collections rc ON rc.recipe_id = r.id "
        "WHERE rc.collection_id = ? "
        "ORDER BY r.title COLLATE NOCASE",
        (collection_id,),
    ).fetchall()


class MealPlanError(Exception):
    """Raised when a meal_plan row is invalid (e.g. both or neither targets set)."""
    pass


def _validate_plan_target(recipe_id, collection_id):
    if (recipe_id is None) == (collection_id is None):
        raise MealPlanError(
            "exactly one of recipe_id / collection_id must be set "
            f"(got recipe_id={recipe_id!r}, collection_id={collection_id!r})"
        )


def insert_meal_plan(conn, user_id, plan_date,
                     recipe_id=None, collection_id=None, notes=None):
    _validate_plan_target(recipe_id, collection_id)
    cur = conn.execute(
        "INSERT INTO meal_plans (user_id, plan_date, recipe_id, collection_id, notes) "
        "VALUES (?, ?, ?, ?, ?)",
        (user_id, plan_date, recipe_id, collection_id, notes),
    )
    conn.commit()
    return cur.lastrowid


def update_meal_plan(conn, plan_id, plan_date,
                     recipe_id=None, collection_id=None, notes=None):
    _validate_plan_target(recipe_id, collection_id)
    conn.execute(
        "UPDATE meal_plans SET plan_date = ?, recipe_id = ?, collection_id = ?, notes = ? "
        "WHERE id = ?",
        (plan_date, recipe_id, collection_id, notes, plan_id),
    )
    conn.commit()


def delete_meal_plan(conn, plan_id):
    conn.execute("DELETE FROM meal_plans WHERE id = ?", (plan_id,))
    conn.commit()


def get_meal_plan(conn, plan_id):
    return conn.execute(
        "SELECT id, user_id, plan_date, recipe_id, collection_id, notes "
        "FROM meal_plans WHERE id = ?",
        (plan_id,),
    ).fetchone()


def get_plan_for_date(conn, user_id, plan_date):
    """Return the most recently created plan for that day, or None."""
    return conn.execute(
        "SELECT id, plan_date, recipe_id, collection_id, notes "
        "FROM meal_plans WHERE user_id = ? AND plan_date = ? "
        "ORDER BY id DESC LIMIT 1",
        (user_id, plan_date),
    ).fetchone()


def list_meal_plans_in_range(conn, user_id, start_date, end_date):
    return conn.execute(
        "SELECT id, plan_date, recipe_id, collection_id, notes "
        "FROM meal_plans "
        "WHERE user_id = ? AND plan_date BETWEEN ? AND ? "
        "ORDER BY plan_date",
        (user_id, start_date, end_date),
    ).fetchall()


def merged_ingredients_for_collection(conn, collection_id):
    """Return (summed, to_taste) for printable shopping lists.

    summed   -- dict keyed by (lowercase name, unit) -> {"name", "unit", "qty"}.
                Only entries with non-NULL quantity. Same key sums across recipes.
    to_taste -- list of dicts {"name", "unit", "recipe_title"} for NULL-quantity
                items. One entry per appearance in a recipe.
    """
    rows = conn.execute(
        "SELECT i.name, i.unit, i.quantity, r.title AS recipe_title "
        "FROM ingredients i "
        "JOIN recipes r ON r.id = i.recipe_id "
        "JOIN recipe_collections rc ON rc.recipe_id = r.id "
        "WHERE rc.collection_id = ? "
        "ORDER BY LOWER(i.name), i.unit",
        (collection_id,),
    ).fetchall()

    summed = {}
    to_taste = []

    for r in rows:
        unit = r["unit"] or ""
        if r["quantity"] is None:
            to_taste.append({
                "name": r["name"],
                "unit": unit,
                "recipe_title": r["recipe_title"],
            })
            continue
        key = (r["name"].lower(), unit)
        if key not in summed:
            summed[key] = {"name": r["name"], "unit": unit, "qty": 0.0}
        summed[key]["qty"] += float(r["quantity"])

    return summed, to_taste


def clone_starter_recipes_for_user(conn, user_id):
    """Copy every built-in (is_builtin=1) recipe into the user's library.

    Each clone gets is_builtin=0 + user_id set. Ingredients and tags are
    carried over, but the clones are NOT auto-added to any collection — the
    user picks what to organise into their collections themselves.
    """
    builtin_rows = conn.execute(
        "SELECT id, title, category, instructions, rating "
        "FROM recipes WHERE is_builtin = 1"
    ).fetchall()
    for src in builtin_rows:
        cur = conn.execute(
            "INSERT INTO recipes (title, category, instructions, rating, "
            "                     is_builtin, user_id) "
            "VALUES (?, ?, ?, ?, 0, ?)",
            (src["title"], src["category"], src["instructions"],
             src["rating"], user_id),
        )
        new_id = cur.lastrowid
        for ing in list_ingredients_for_recipe(conn, src["id"]):
            insert_ingredient(conn, new_id, ing["name"], ing["quantity"],
                              ing["unit"], ing["sort_order"])
        for t in list_tags_for_recipe(conn, src["id"]):
            link_recipe_tag(conn, new_id, t["id"])
    conn.commit()


def insert_event(conn, user_id, name, event_date, repeat_yearly=False, notes=None):
    """Insert a new user event. event_date is ISO 'YYYY-MM-DD'."""
    cur = conn.execute(
        "INSERT INTO user_events (user_id, name, event_date, repeat_yearly, notes) "
        "VALUES (?, ?, ?, ?, ?)",
        (user_id, name.strip(), event_date, 1 if repeat_yearly else 0, notes),
    )
    conn.commit()
    return cur.lastrowid


def update_event(conn, event_id, name, event_date, repeat_yearly=False, notes=None):
    conn.execute(
        "UPDATE user_events SET name = ?, event_date = ?, "
        "repeat_yearly = ?, notes = ? WHERE id = ?",
        (name.strip(), event_date, 1 if repeat_yearly else 0, notes, event_id),
    )
    conn.commit()


def delete_event(conn, event_id):
    conn.execute("DELETE FROM user_events WHERE id = ?", (event_id,))
    conn.commit()


def get_event(conn, event_id):
    return conn.execute(
        "SELECT id, user_id, name, event_date, repeat_yearly, notes "
        "FROM user_events WHERE id = ?",
        (event_id,),
    ).fetchone()


def list_user_events(conn, user_id):
    """All events for a user, ordered by date."""
    return conn.execute(
        "SELECT id, user_id, name, event_date, repeat_yearly, notes "
        "FROM user_events WHERE user_id = ? "
        "ORDER BY event_date",
        (user_id,),
    ).fetchall()


def list_events_in_range(conn, user_id, start_iso, end_iso):
    """Return events occurring in the inclusive [start, end] date range.

    For repeat_yearly events, generates the matching date in each year that
    overlaps the range. The returned shape mirrors a regular event row but with
    a synthetic 'occurrence_date' field that is the actual date in the range.
    """
    import datetime as dt
    start = dt.date.fromisoformat(start_iso)
    end = dt.date.fromisoformat(end_iso)
    rows = conn.execute(
        "SELECT id, user_id, name, event_date, repeat_yearly, notes "
        "FROM user_events WHERE user_id = ?",
        (user_id,),
    ).fetchall()

    occurrences = []
    for r in rows:
        original = dt.date.fromisoformat(r["event_date"])
        if not r["repeat_yearly"]:
            if start <= original <= end:
                occurrences.append({
                    **dict(r),
                    "occurrence_date": original.isoformat(),
                })
            continue
        for year in range(start.year, end.year + 1):
            try:
                candidate = original.replace(year=year)
            except ValueError:
                continue
            if start <= candidate <= end:
                occurrences.append({
                    **dict(r),
                    "occurrence_date": candidate.isoformat(),
                })
    occurrences.sort(key=lambda o: o["occurrence_date"])
    return occurrences
