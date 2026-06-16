# Recipe Manager — Presentation Plan

A reference document for the course presentation.

---

## Demo flow

1. **Sign up** as a new user → main window opens with 4 tabs.

2. **Home tab**
   - "On the menu today" — empty state ("Nothing planned for today").
   - "Pick of the day" — a date-seeded random recipe from the user's library.
   - "Upcoming celebrations" — holidays + personal events sorted by date.

3. **Recipes tab**
   - 26 starter recipes already in the new user's library.
   - Search by keyword, filter by category, minimum rating, and tag (filters compose with AND).
   - Click any recipe → detail pane shows ingredients (formatted with quantities & units), instructions, rating, tags.
   - **+ New recipe** → form Toplevel with title, category, rating spinbox, comma-separated tags, dynamic ingredient sub-form (add / remove rows), instructions, and collection assignment checkboxes.
   - Edit & Delete enabled on every recipe.

4. **Collections tab**
   - "My Collection (default)" exists from signup — empty until the user adds recipes.
   - Create a new collection ("Christmas Eve").
   - Add a recipe to it; remove it; rename and delete the collection.
   - Default collection is rename- and delete-protected at the application layer.

5. **Calendar tab**
   - "Today is DD-MM-YYYY (Weekday)" banner above the sub-tabs.
   - Three sub-tabs: **Month / Week / Today**, all hand-built — no third-party calendar widget.
   - Cells are colour-coded by precedence: today > scheduled > event > holiday > default.
   - Click any day → Schedule Meal Toplevel (single recipe XOR a whole collection).
   - **+ Add event** → personal events (birthdays etc.) with optional yearly recurrence; cells turn purple with a 🎂 marker.
   - **Manage events** → edit / delete events.
   - On a collection-day plan, "📋 Shopping list" Toplevel renders a merged ingredient list.

6. **Logout** → return to login. Sign in again — all data persists.

---

## Talking points

- **Multi-file functional Python**, no classes — matches the course style.
- **Every classic SQL relationship in one project**: one-to-many (`users` → `recipes`, `recipes` → `ingredients`), two many-to-many junctions (`tags`, `collections`), and a polymorphic `meal_plans` row pointing to either a recipe or a collection (enforced by a `CHECK` constraint).
- **The Calendar grid is hand-built from `tk.Label` + `bg=` + `<Button-1>` bind in a 7-column `grid()`** — no third-party calendar library. The `tk.Label` choice (over `tk.Button`) is what makes background colours render correctly on macOS.
- **Salted SHA-256 password hashing** for signup/login (stdlib `hashlib` + `secrets`).
- **All multi-table writes are wrapped in transactions** (`try / commit / rollback`) so a recipe + its ingredients + its tags + its collection links are atomic.
- **Date format separation**: ISO `YYYY-MM-DD` in the database (so range queries and sorting work), DD-MM-YYYY in the UI via `dateutil_dmy` helpers.
- **9 holidays seeded for 2026–2030** (50 rows total) including Eid al-Fitr, Eid al-Adha, Republic Day, Children's Day, Easter, Christmas, Thanksgiving, etc.
- **Personal events** can repeat yearly (birthdays); the recurrence is expanded in Python at query time, not stored as separate rows.

---

## Slide outline

1. **Title slide** — Recipe Manager · Python `tkinter` + `sqlite3`
2. **Problem & idea** — personal recipe library + meal planning + holiday awareness
3. **Architecture** — multi-file functional layout, separation between DB and UI
4. **Database schema** — diagram from `SCHEMA.md`, relationships called out
5. **Demo (live)** — walk the demo flow above
6. **GUI elements used** — refer to `ELEMENTS_USED.md`
7. **What I learned** — junction tables, transactions, building widgets from primitives, ISO/display date separation
8. **Q & A**

---

## Backup if live demo fails

- Keep screenshots of every screen.
- Pre-populate the SQLite file with realistic data so it doesn't look empty.

---

## Deliverables

- [x] `main.py` runs end-to-end
- [x] `recipes.db` is generated on first launch (26 starter recipes, 50 holiday rows, 15 default tags)
- [x] `ELEMENTS_USED.md` is complete
- [x] `SCHEMA.md` is complete (auto-extracted from the live DB + relationships notes)
- [x] All features in the demo flow actually work
