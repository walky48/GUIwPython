"""Home tab — three stacked cards.

1. On the menu today  — what (if anything) the user has scheduled for today
2. Pick of the day    — a stable random recipe seeded by today's date
3. Upcoming celebrations — next ~5 (holidays + user events) sorted by date
"""
import datetime as dt
import random
import tkinter as tk
from tkinter import ttk

import db
import dateutil_dmy
import holidays as holidays_helper


def build_home_tab(parent, conn, user_id, username):
    """Populate the Home tab. Returns a refresh_all() callable."""
    container = ttk.Frame(parent, padding=12)
    container.pack(fill="both", expand=True)

    state = {
        "menu_card": _build_menu_today_card(container, conn, user_id),
        "pick_card": _build_pick_of_day_card(container, conn, user_id),
        "celeb_card": _build_celebrations_card(container, conn, user_id),
    }

    def refresh_all():
        state["menu_card"]()
        state["pick_card"]()
        state["celeb_card"]()

    return refresh_all



def _build_menu_today_card(parent, conn, user_id):
    card = ttk.LabelFrame(parent, text="On the menu today", padding=10)
    card.pack(fill="x", pady=(0, 8))

    date_lbl = ttk.Label(card, text="", foreground="gray")
    date_lbl.pack(anchor="w")

    summary_lbl = ttk.Label(card, text="", wraplength=900,
                            font=("TkDefaultFont", 11), justify="left")
    summary_lbl.pack(anchor="w", pady=(4, 6))

    btn_row = ttk.Frame(card)
    btn_row.pack(anchor="w")
    plan_btn = ttk.Button(btn_row, text="📅 Plan a meal")
    edit_btn = ttk.Button(btn_row, text="✏ Edit plan", state="disabled")
    shop_btn = ttk.Button(btn_row, text="📋 Shopping list", state="disabled")
    plan_btn.pack(side="left", padx=(0, 4))
    edit_btn.pack(side="left", padx=4)
    shop_btn.pack(side="left", padx=4)

    def refresh():
        from calendar_view import open_schedule_dialog, open_shopping_list_dialog
        today = dt.date.today()
        date_lbl.config(text=today.strftime("%A, %d-%m-%Y"))
        plan = db.get_plan_for_date(conn, user_id, today.isoformat())
        if plan is None:
            summary_lbl.config(text="Nothing planned for today. Want a suggestion?")
            plan_btn.config(state="normal",
                            command=lambda: open_schedule_dialog(
                                parent.winfo_toplevel(), conn, user_id,
                                date_iso=today.isoformat(),
                                on_changed=refresh))
            edit_btn.config(state="disabled")
            shop_btn.config(state="disabled")
            return
        summary_lbl.config(text=_format_plan(conn, plan))
        plan_btn.config(state="disabled")
        edit_btn.config(state="normal",
                        command=lambda: open_schedule_dialog(
                            parent.winfo_toplevel(), conn, user_id,
                            date_iso=today.isoformat(),
                            existing_plan=plan,
                            on_changed=refresh))
        if plan["collection_id"] is not None:
            shop_btn.config(state="normal",
                            command=lambda cid=plan["collection_id"]:
                                open_shopping_list_dialog(
                                    parent.winfo_toplevel(), conn, cid))
        else:
            shop_btn.config(state="disabled")

    refresh()
    return refresh


def _format_plan(conn, plan):
    if plan["recipe_id"] is not None:
        r = conn.execute(
            "SELECT title, category, rating FROM recipes WHERE id = ?",
            (plan["recipe_id"],)).fetchone()
        stars = "⭐" * (r["rating"] or 0) if r else ""
        return f"Cooking: {r['title'] if r else '?'}    {stars}"
    if plan["collection_id"] is not None:
        c = conn.execute(
            "SELECT name FROM collections WHERE id = ?",
            (plan["collection_id"],)).fetchone()
        recipes = db.list_recipes_in_collection(conn, plan["collection_id"])
        head = f"From collection: {c['name'] if c else '?'}"
        body = ", ".join(r["title"] for r in recipes[:6]) or "(empty)"
        more = f" + {len(recipes) - 6} more" if len(recipes) > 6 else ""
        return f"{head}\n{body}{more}"
    return ""



def _build_pick_of_day_card(parent, conn, user_id):
    card = ttk.LabelFrame(parent, text="Pick of the day", padding=10)
    card.pack(fill="x", pady=(0, 8))

    title_lbl = ttk.Label(card, text="", font=("TkDefaultFont", 12, "bold"))
    title_lbl.pack(anchor="w")
    meta_lbl = ttk.Label(card, text="", foreground="gray")
    meta_lbl.pack(anchor="w", pady=(2, 6))

    btn_row = ttk.Frame(card)
    btn_row.pack(anchor="w")
    view_btn = ttk.Button(btn_row, text="View recipe")
    schedule_btn = ttk.Button(btn_row, text="📅 Schedule for today")
    view_btn.pack(side="left", padx=(0, 4))
    schedule_btn.pack(side="left", padx=4)

    def refresh():
        rows = db.list_visible_recipes_for_user(conn, user_id)
        if not rows:
            title_lbl.config(text="(no recipes in your library yet)")
            meta_lbl.config(text="")
            view_btn.config(state="disabled")
            schedule_btn.config(state="disabled")
            return
        rng = random.Random(dt.date.today().toordinal())
        pick = rng.choice(rows)
        title_lbl.config(text=pick["title"])
        stars = "⭐" * (pick["rating"] or 0) or "(unrated)"
        meta_lbl.config(text=f"Category: {pick['category']}    {stars}")

        def view():
            _open_quick_recipe_dialog(parent.winfo_toplevel(), conn, user_id,
                                      pick["id"])

        def schedule():
            from calendar_view import open_schedule_dialog
            today = dt.date.today()
            existing = db.get_plan_for_date(conn, user_id, today.isoformat())
            open_schedule_dialog(parent.winfo_toplevel(), conn, user_id,
                                 date_iso=today.isoformat(),
                                 existing_plan=existing,
                                 on_changed=refresh)

        view_btn.config(command=view, state="normal")
        schedule_btn.config(command=schedule, state="normal")

    refresh()
    return refresh


def _open_quick_recipe_dialog(root, conn, user_id, recipe_id):
    detail = db.get_recipe_detail(conn, recipe_id, user_id=user_id)
    win = tk.Toplevel(root)
    win.title(detail["recipe"]["title"])
    win.geometry("500x500")
    win.transient(root)
    win.grab_set()

    body = ttk.Frame(win, padding=12)
    body.pack(fill="both", expand=True)

    ttk.Label(body, text=detail["recipe"]["title"],
              font=("TkDefaultFont", 13, "bold")).pack(anchor="w")
    stars = "⭐" * (detail["recipe"]["rating"] or 0)
    ttk.Label(body,
              text=f"Category: {detail['recipe']['category']}    {stars}",
              foreground="gray").pack(anchor="w", pady=(0, 6))

    ttk.Label(body, text="Ingredients:",
              font=("TkDefaultFont", 10, "bold")).pack(anchor="w")
    ing_text = tk.Text(body, height=8, wrap="word")
    ing_text.pack(fill="both", expand=False, pady=(0, 6))
    for ing in detail["ingredients"]:
        if ing["quantity"] is None:
            line = f"  • to taste  {ing['name']}\n"
        else:
            qty = ing["quantity"]
            qty_str = str(int(qty)) if qty == int(qty) else f"{qty:g}"
            unit = (" " + ing["unit"]) if ing["unit"] else ""
            line = f"  • {qty_str}{unit}  {ing['name']}\n"
        ing_text.insert(tk.END, line)
    ing_text.config(state="disabled")

    ttk.Label(body, text="Instructions:",
              font=("TkDefaultFont", 10, "bold")).pack(anchor="w")
    instr_text = tk.Text(body, height=10, wrap="word")
    instr_text.pack(fill="both", expand=True, pady=(0, 6))
    instr_text.insert("1.0", detail["recipe"]["instructions"] or "")
    instr_text.config(state="disabled")

    ttk.Button(body, text="Close", command=win.destroy).pack(pady=(4, 0))



def _build_celebrations_card(parent, conn, user_id):
    card = ttk.LabelFrame(parent, text="Upcoming celebrations", padding=10)
    card.pack(fill="both", expand=True)

    rows_frame = ttk.Frame(card)
    rows_frame.pack(fill="both", expand=True)

    def refresh():
        from calendar_view import open_schedule_dialog, open_event_dialog
        for child in rows_frame.winfo_children():
            child.destroy()
        today = dt.date.today()
        upcoming = _gather_upcoming(conn, user_id, today, limit=5)
        if not upcoming:
            ttk.Label(rows_frame,
                      text="(no upcoming holidays or events)",
                      foreground="gray").pack(anchor="w")
            return
        for item in upcoming:
            row = ttk.Frame(rows_frame, padding=4)
            row.pack(fill="x")
            days = holidays_helper.days_until(today, item["date"])
            distance = "today!" if days == 0 else f"in {days} day{'s' if days != 1 else ''}"
            icon = item["icon"]
            ttk.Label(row, text=f"{icon} {item['name']} — {distance}",
                      font=("TkDefaultFont", 10, "bold")).pack(anchor="w")
            ttk.Label(row, text=dateutil_dmy.format_date_dmy(item["date"]),
                      foreground="gray").pack(anchor="w")
            existing = db.get_plan_for_date(conn, user_id, item["date"])
            if existing:
                ttk.Label(row, text="✓ Planned: " + _short_plan_summary(conn, existing),
                          foreground="seagreen").pack(anchor="w")
                ttk.Button(row, text="✏ Edit your plan",
                           command=lambda it=item, p=existing:
                               open_schedule_dialog(
                                   parent.winfo_toplevel(), conn, user_id,
                                   date_iso=it["date"],
                                   existing_plan=p,
                                   suggested_tag=it.get("suggested_tag"),
                                   on_changed=refresh)) \
                    .pack(anchor="w", pady=(2, 6))
            else:
                ttk.Button(row, text="📅 Plan your meal",
                           command=lambda it=item:
                               open_schedule_dialog(
                                   parent.winfo_toplevel(), conn, user_id,
                                   date_iso=it["date"],
                                   suggested_tag=it.get("suggested_tag"),
                                   on_changed=refresh)) \
                    .pack(anchor="w", pady=(2, 6))
            ttk.Separator(rows_frame, orient="horizontal").pack(fill="x", pady=2)

    refresh()
    return refresh


def _gather_upcoming(conn, user_id, today, limit=5):
    """Merge upcoming holidays and event occurrences into one sorted list of length<=limit.

    Each item: {"icon", "name", "date" (ISO), "kind" ('holiday'|'event'), "suggested_tag"|None}
    """
    out = []
    holidays_list = holidays_helper.list_upcoming_holidays(conn, today, limit=20)
    for h in holidays_list:
        out.append({
            "icon": "🎉",
            "name": h["name"],
            "date": h["holiday_date"],
            "kind": "holiday",
            "suggested_tag": h.get("suggested_tag"),
        })
    end = (today + dt.timedelta(days=365)).isoformat()
    events_list = db.list_events_in_range(conn, user_id, today.isoformat(), end)
    for ev in events_list:
        out.append({
            "icon": "🎂",
            "name": ev["name"],
            "date": ev["occurrence_date"],
            "kind": "event",
            "suggested_tag": None,
        })
    out.sort(key=lambda x: x["date"])
    return out[:limit]


def _short_plan_summary(conn, plan):
    if plan["recipe_id"] is not None:
        r = conn.execute("SELECT title FROM recipes WHERE id = ?",
                         (plan["recipe_id"],)).fetchone()
        return r["title"] if r else "(deleted)"
    if plan["collection_id"] is not None:
        c = conn.execute("SELECT name FROM collections WHERE id = ?",
                         (plan["collection_id"],)).fetchone()
        return f"{c['name']} (collection)" if c else "(deleted)"
    return "(unknown)"
