# Recipe Manager — Final Database Schema

Auto-extracted from a freshly-initialised SQLite database.

## collections

```sql
CREATE TABLE collections (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    name            TEXT NOT NULL,
    description     TEXT,
    is_default      INTEGER NOT NULL DEFAULT 0,
    UNIQUE (user_id, name),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

## holidays

```sql
CREATE TABLE holidays (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL,
    holiday_date    TEXT NOT NULL,
    suggested_tag   TEXT
);
```

## ingredients

```sql
CREATE TABLE ingredients (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    recipe_id       INTEGER NOT NULL,
    name            TEXT NOT NULL,
    quantity        REAL,
    unit            TEXT,
    sort_order      INTEGER DEFAULT 0,
    FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE
);
```

## meal_plans

```sql
CREATE TABLE meal_plans (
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
```

## recipe_collections

```sql
CREATE TABLE recipe_collections (
    recipe_id       INTEGER NOT NULL,
    collection_id   INTEGER NOT NULL,
    PRIMARY KEY (recipe_id, collection_id),
    FOREIGN KEY (recipe_id)     REFERENCES recipes(id)     ON DELETE CASCADE,
    FOREIGN KEY (collection_id) REFERENCES collections(id) ON DELETE CASCADE
);
```

## recipe_tags

```sql
CREATE TABLE recipe_tags (
    recipe_id       INTEGER NOT NULL,
    tag_id          INTEGER NOT NULL,
    PRIMARY KEY (recipe_id, tag_id),
    FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id)    REFERENCES tags(id)    ON DELETE CASCADE
);
```

## recipes

```sql
CREATE TABLE recipes (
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
```

## tags

```sql
CREATE TABLE tags (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL UNIQUE
);
```

## user_events

```sql
CREATE TABLE user_events (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    name            TEXT NOT NULL,
    event_date      TEXT NOT NULL,
    repeat_yearly   INTEGER NOT NULL DEFAULT 0,
    notes           TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

## users

```sql
CREATE TABLE users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    username        TEXT NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    password_salt   TEXT NOT NULL,
    created_at      TEXT DEFAULT CURRENT_TIMESTAMP
);
```


---

## Relationships

- **users → recipes** (1:N) via `recipes.user_id`. NULL on the original built-in template rows; set on every user-owned recipe (every recipe a user sees in the app).
- **users → collections** (1:N) via `collections.user_id`.
- **users → meal_plans** (1:N) via `meal_plans.user_id`.
- **users → user_events** (1:N) via `user_events.user_id`.
- **recipes → ingredients** (1:N) via `ingredients.recipe_id` — ON DELETE CASCADE.
- **recipes ↔ tags** (M:N) via `recipe_tags`.
- **recipes ↔ collections** (M:N) via `recipe_collections`.
- **meal_plans → recipe / collection** — exactly one of `recipe_id` / `collection_id` is non-null (CHECK constraint).
- **holidays** — independent table, used for date-based lookups; not joined into transactional flows.

## SQL relationships demonstrated (for the course)

| Pattern | Example |
|---------|---------|
| One-to-many | `recipes` → `ingredients`, `users` → `recipes` |
| Many-to-many (junction) | `recipes` ↔ `tags`, `recipes` ↔ `collections` |
| Mutually-exclusive optional FK | `meal_plans` (recipe XOR collection) |
| Composite primary key | `recipe_tags`, `recipe_collections` |
| ON DELETE CASCADE | every user-scoped table |
| ON DELETE SET NULL | `meal_plans.recipe_id`, `meal_plans.collection_id` |
| UNIQUE constraint | `users.username`, `tags.name`, composite on `collections (user_id, name)` |
| CHECK constraint | `meal_plans` (recipe_id XOR collection_id) |
| AUTOINCREMENT | every table with surrogate key |
| Foreign key with named target | every FK |

## Why these choices

- **`is_builtin` column on `recipes`**: distinguishes the original template rows (seeded once on first launch) from each user's owned copies. Templates have `is_builtin=1, user_id=NULL` and are never shown directly. On signup, `auth.signup` clones every template into the new user's library so the user starts with 16 starter recipes they fully own.
- **Default collection (`is_default=1`)**: auto-created on signup. Application-layer guard (`db.DefaultCollectionError`) prevents rename/delete.
- **`meal_plans` CHECK constraint**: enforces the "schedule a recipe XOR a collection" invariant at the DB level. We additionally validate in `db._validate_plan_target` because some older SQLite builds don't enforce CHECK on UPDATE.
- **`user_events.repeat_yearly`**: the row stores a single anchor date; `db.list_events_in_range` expands occurrences in Python by replacing the year. February 29 in non-leap years is skipped.
- **ISO YYYY-MM-DD date storage everywhere**: text-sort = chronological-sort, range queries (`BETWEEN`) work, `ORDER BY date` works. The UI converts to DD-MM-YYYY for display via `dateutil_dmy.format_date_dmy` / `parse_date_dmy`.
