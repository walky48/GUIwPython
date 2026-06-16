"""Calendar tab — Month / Week / Today views inside a nested ttk.Notebook.

Built without any third-party calendar library. The Month and Week views
are grids of tk.Labels coloured by precedence:
   today (blue) > scheduled meal (green) > event (purple) > holiday (red) > default.
"""
import calendar as cal
import datetime as dt
import tkinter as tk
from tkinter import ttk, messagebox

import db
import dateutil_dmy
import holidays as holidays_helper


COLOR_TODAY     = "#5dade2"
COLOR_SCHEDULED = "#c8f0c8"
COLOR_HOLIDAY   = "#ffd0d0"
COLOR_DEFAULT   = "#ffffff"
COLOR_EVENT     = "#e8d3ff"

WEEK_HEADERS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def build_calendar_tab(parent, conn, user_id):
    """Populate the Calendar tab with a 'Today is ...' label + nested Notebook (Month/Week/Today)."""
    state = {
        "current_month": dt.date.today().replace(day=1),
        "month_refresh": None,
        "week_refresh": None,
        "today_refresh": None,
    }

    today = dt.date.today()
    today_lbl = ttk.Label(
        parent,
        text=f"Today is {today.strftime('%d-%m-%Y')} ({today.strftime('%A')})",
        font=("TkDefaultFont", 12, "bold"),
        foreground=COLOR_TODAY,
    )
    today_lbl.pack(anchor="w", padx=8, pady=(8, 0))

    notebook = ttk.Notebook(parent)
    notebook.pack(fill="both", expand=True, padx=8, pady=8)

    month_frame = ttk.Frame(notebook, padding=8)
    week_frame = ttk.Frame(notebook, padding=8)
    today_frame = ttk.Frame(notebook, padding=8)
    notebook.add(month_frame, text="Month")
    notebook.add(week_frame, text="Week")
    notebook.add(today_frame, text="Today")

    state["month_refresh"] = _build_month_view(month_frame, conn, user_id, state)
    state["week_refresh"] = _build_week_view(week_frame, conn, user_id, state)
    state["today_refresh"] = _build_today_view(today_frame, conn, user_id, state)

    return state


def _build_month_view(parent, conn, user_id, state):
    """Header row (◀ Month YYYY ▶) + 7-column grid of day buttons."""
    header = ttk.Frame(parent)
    header.pack(fill="x", pady=(0, 6))

    title_var = tk.StringVar()

    def step(months):
        d = state["current_month"]
        m = d.month + months
        y = d.year + (m - 1) // 12
        m = ((m - 1) % 12) + 1
        state["current_month"] = dt.date(y, m, 1)
        refresh()

    ttk.Button(header, text="◀", width=3, command=lambda: step(-1)).pack(side="left")
    ttk.Label(header, textvariable=title_var,
              font=("TkDefaultFont", 13, "bold")).pack(side="left", padx=14)
    ttk.Button(header, text="▶", width=3, command=lambda: step(1)).pack(side="left")
    ttk.Button(header, text="Manage events",
               command=lambda: open_manage_events_dialog(
                   parent.winfo_toplevel(), conn, user_id,
                   on_changed=refresh)) \
        .pack(side="right", padx=(4, 0))
    ttk.Button(header, text="+ Add event",
               command=lambda: open_event_dialog(
                   parent.winfo_toplevel(), conn, user_id,
                   on_saved=refresh)) \
        .pack(side="right", padx=(4, 0))
    ttk.Button(header, text="Today",
               command=lambda: (state.update(current_month=dt.date.today().replace(day=1)),
                                refresh())) \
        .pack(side="right", padx=(4, 0))

    legend = ttk.Frame(parent)
    legend.pack(fill="x", pady=(0, 6))
    for label, color in [("Today", COLOR_TODAY),
                         ("Scheduled", COLOR_SCHEDULED),
                         ("Event", COLOR_EVENT),
                         ("Holiday", COLOR_HOLIDAY)]:
        sw = tk.Frame(legend, width=14, height=14, bg=color, relief="solid", bd=1)
        sw.pack(side="left", padx=(0, 4))
        sw.pack_propagate(False)
        ttk.Label(legend, text=label).pack(side="left", padx=(0, 14))

    grid_frame = ttk.Frame(parent)
    grid_frame.pack(fill="both", expand=True)

    for i, h in enumerate(WEEK_HEADERS):
        ttk.Label(grid_frame, text=h,
                  anchor="center",
                  font=("TkDefaultFont", 9, "bold")) \
            .grid(row=0, column=i, sticky="nsew", padx=1, pady=1)

    day_cells = [[None] * 7 for _ in range(6)]
    for r in range(6):
        grid_frame.rowconfigure(r + 1, weight=1)
        for c in range(7):
            grid_frame.columnconfigure(c, weight=1)
            cell = tk.Label(grid_frame, text="", relief="solid", bd=1,
                            anchor="nw", justify="left", padx=4, pady=2,
                            wraplength=120, bg=COLOR_DEFAULT, fg="black")
            cell.grid(row=r + 1, column=c, sticky="nsew", padx=1, pady=1)
            day_cells[r][c] = cell

    def refresh():
        d = state["current_month"]
        title_var.set(d.strftime("%B %Y"))
        weeks = cal.monthcalendar(d.year, d.month)

        first = d.replace(day=1).isoformat()
        last_day = cal.monthrange(d.year, d.month)[1]
        last = d.replace(day=last_day).isoformat()
        plans_by_date = {p["plan_date"]: p
                         for p in db.list_meal_plans_in_range(conn, user_id, first, last)}
        holidays_by_date = {}
        rows = conn.execute(
            "SELECT name, holiday_date, suggested_tag FROM holidays "
            "WHERE holiday_date BETWEEN ? AND ?",
            (first, last),
        ).fetchall()
        for h in rows:
            holidays_by_date[h["holiday_date"]] = h

        events_by_date = {}
        for ev in db.list_events_in_range(conn, user_id, first, last):
            events_by_date.setdefault(ev["occurrence_date"], []).append(ev)

        today_iso = dt.date.today().isoformat()

        for r in range(6):
            for c in range(7):
                cell = day_cells[r][c]
                cell.unbind("<Button-1>")
                if r >= len(weeks) or weeks[r][c] == 0:
                    cell.config(text="", bg=COLOR_DEFAULT, cursor="", fg="black")
                    continue
                day = weeks[r][c]
                date_iso = d.replace(day=day).isoformat()

                if date_iso == today_iso:
                    color = COLOR_TODAY
                elif date_iso in plans_by_date:
                    color = COLOR_SCHEDULED
                elif date_iso in events_by_date:
                    color = COLOR_EVENT
                elif date_iso in holidays_by_date:
                    color = COLOR_HOLIDAY
                else:
                    color = COLOR_DEFAULT

                lines = [str(day)]
                if date_iso in holidays_by_date:
                    lines.append("🎉 " + holidays_by_date[date_iso]["name"])
                if date_iso in events_by_date:
                    for ev in events_by_date[date_iso]:
                        lines.append("🎂 " + ev["name"])
                if date_iso in plans_by_date:
                    plan = plans_by_date[date_iso]
                    lines.append(_plan_short_label(conn, plan))
                cell.config(text="\n".join(lines), bg=color, cursor="hand2", fg="black")
                cell.bind("<Button-1>",
                          lambda _e, iso=date_iso: _on_day_click(
                              parent.winfo_toplevel(), conn, user_id, iso, refresh))

    refresh()
    return refresh


def _plan_short_label(conn, plan):
    if plan["recipe_id"] is not None:
        r = conn.execute("SELECT title FROM recipes WHERE id = ?",
                         (plan["recipe_id"],)).fetchone()
        return f"🍽 {r['title'] if r else '?'}"
    if plan["collection_id"] is not None:
        c = conn.execute("SELECT name FROM collections WHERE id = ?",
                         (plan["collection_id"],)).fetchone()
        return f"📒 {c['name'] if c else '?'}"
    return ""


def _on_day_click(root, conn, user_id, date_iso, on_changed):
    """Open the Schedule Meal Toplevel (insert mode if no plan, edit mode if exists)."""
    existing = db.get_plan_for_date(conn, user_id, date_iso)
    open_schedule_dialog(root, conn, user_id, date_iso=date_iso,
                         existing_plan=existing, on_changed=on_changed)


def open_schedule_dialog(root, conn, user_id, date_iso=None,
                         existing_plan=None, suggested_tag=None,
                         on_changed=None):
    """Schedule, edit, or delete a meal plan for a given date.

    - date_iso: pre-fill the date entry.
    - existing_plan: if provided, dialog opens in edit mode with Delete button.
    - suggested_tag: shown as a hint when opened from a holiday button.
    """
    win = tk.Toplevel(root)
    win.title("Edit plan" if existing_plan else "Schedule a meal")
    win.geometry("440x520")
    win.transient(root)
    win.grab_set()

    pad = ttk.Frame(win, padding=12)
    pad.pack(fill="both", expand=True)

    ttk.Label(pad, text="Date (DD-MM-YYYY):").grid(row=0, column=0, sticky="w", pady=4)
    initial_iso = date_iso or dt.date.today().isoformat()
    date_var = tk.StringVar(value=dateutil_dmy.format_date_dmy(initial_iso))
    ttk.Entry(pad, textvariable=date_var, width=18) \
        .grid(row=0, column=1, sticky="w", pady=4)

    if suggested_tag:
        ttk.Label(pad,
                  text=f"Tip: try recipes tagged #{suggested_tag}",
                  foreground="gray") \
            .grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 6))

    mode_var = tk.StringVar(value="recipe")
    radio_frame = ttk.LabelFrame(pad, text="What are you cooking?", padding=6)
    radio_frame.grid(row=2, column=0, columnspan=2, sticky="ew", pady=4)
    ttk.Radiobutton(radio_frame, text="A single recipe",
                    variable=mode_var, value="recipe") \
        .pack(anchor="w")
    ttk.Radiobutton(radio_frame, text="A whole collection",
                    variable=mode_var, value="collection") \
        .pack(anchor="w")

    recipes = db.list_visible_recipes_for_user(conn, user_id)
    recipe_label_to_id = {f"{r['title']}{' (built-in)' if r['is_builtin'] else ''}": r["id"]
                         for r in recipes}
    recipe_var = tk.StringVar()
    ttk.Label(pad, text="Recipe:").grid(row=3, column=0, sticky="w", pady=4)
    recipe_combo = ttk.Combobox(pad, textvariable=recipe_var,
                                values=list(recipe_label_to_id.keys()),
                                state="readonly", width=36)
    recipe_combo.grid(row=3, column=1, sticky="w", pady=4)

    collections = db.list_user_collections(conn, user_id)
    coll_label_to_id = {c["name"]: c["id"] for c in collections}
    coll_var = tk.StringVar()
    ttk.Label(pad, text="Collection:").grid(row=4, column=0, sticky="w", pady=4)
    coll_combo = ttk.Combobox(pad, textvariable=coll_var,
                              values=list(coll_label_to_id.keys()),
                              state="readonly", width=36)
    coll_combo.grid(row=4, column=1, sticky="w", pady=4)

    ttk.Label(pad, text="Recipes that will be scheduled:") \
        .grid(row=5, column=0, columnspan=2, sticky="w", pady=(8, 2))
    preview = tk.Listbox(pad, height=6)
    preview.grid(row=6, column=0, columnspan=2, sticky="ew", pady=2)

    def refresh_preview(*_):
        preview.delete(0, tk.END)
        if mode_var.get() == "recipe":
            label = recipe_var.get()
            if label:
                preview.insert(tk.END, label)
            return
        cname = coll_var.get()
        cid = coll_label_to_id.get(cname)
        if not cid:
            return
        for r in db.list_recipes_in_collection(conn, cid):
            preview.insert(tk.END, r["title"])

    recipe_var.trace_add("write", refresh_preview)
    coll_var.trace_add("write", refresh_preview)
    mode_var.trace_add("write", refresh_preview)

    ttk.Label(pad, text="Notes (optional):") \
        .grid(row=7, column=0, columnspan=2, sticky="w", pady=(8, 2))
    notes_var = tk.StringVar()
    ttk.Entry(pad, textvariable=notes_var, width=46) \
        .grid(row=8, column=0, columnspan=2, sticky="ew", pady=2)

    if existing_plan:
        date_var.set(dateutil_dmy.format_date_dmy(existing_plan["plan_date"]))
        if existing_plan["recipe_id"] is not None:
            mode_var.set("recipe")
            for label, rid in recipe_label_to_id.items():
                if rid == existing_plan["recipe_id"]:
                    recipe_var.set(label)
                    break
        else:
            mode_var.set("collection")
            for name, cid in coll_label_to_id.items():
                if cid == existing_plan["collection_id"]:
                    coll_var.set(name)
                    break
        notes_var.set(existing_plan["notes"] or "")
        refresh_preview()

    btn_row = ttk.Frame(pad)
    btn_row.grid(row=9, column=0, columnspan=2, sticky="e", pady=(10, 0))

    def do_save():
        try:
            date = dateutil_dmy.parse_date_dmy(date_var.get())
        except ValueError:
            messagebox.showerror("Bad date",
                                 "Use DD-MM-YYYY format (e.g. 27-05-2026).",
                                 parent=win)
            return
        recipe_id = collection_id = None
        if mode_var.get() == "recipe":
            label = recipe_var.get()
            if not label:
                messagebox.showerror("Pick a recipe",
                                     "Select a recipe before saving.",
                                     parent=win)
                return
            recipe_id = recipe_label_to_id[label]
        else:
            name = coll_var.get()
            if not name:
                messagebox.showerror("Pick a collection",
                                     "Select a collection before saving.",
                                     parent=win)
                return
            collection_id = coll_label_to_id[name]
        notes = notes_var.get().strip() or None
        try:
            if existing_plan:
                db.update_meal_plan(conn, existing_plan["id"], plan_date=date,
                                    recipe_id=recipe_id, collection_id=collection_id,
                                    notes=notes)
            else:
                db.insert_meal_plan(conn, user_id, date,
                                    recipe_id=recipe_id, collection_id=collection_id,
                                    notes=notes)
        except Exception as e:
            messagebox.showerror("Save failed", str(e), parent=win)
            return
        win.destroy()
        if on_changed:
            on_changed()

    def do_delete():
        if not messagebox.askyesno("Delete plan",
                                   "Delete this meal plan?",
                                   parent=win):
            return
        db.delete_meal_plan(conn, existing_plan["id"])
        win.destroy()
        if on_changed:
            on_changed()

    if existing_plan:
        ttk.Button(btn_row, text="Delete plan", command=do_delete) \
            .pack(side="left", padx=(0, 30))
    ttk.Button(btn_row, text="Cancel", command=win.destroy).pack(side="right", padx=4)
    ttk.Button(btn_row, text="Schedule", command=do_save).pack(side="right")

    pad.columnconfigure(1, weight=1)


def _build_week_view(parent, conn, user_id, state):
    """7-column week grid styled like the Month view. Each cell is a clickable tk.Label."""
    header = ttk.Frame(parent)
    header.pack(fill="x", pady=(0, 6))

    title_var = tk.StringVar()
    week_offset = {"value": 0}

    def step(weeks):
        week_offset["value"] += weeks
        refresh()

    ttk.Button(header, text="◀", width=3, command=lambda: step(-1)).pack(side="left")
    ttk.Label(header, textvariable=title_var,
              font=("TkDefaultFont", 13, "bold")).pack(side="left", padx=14)
    ttk.Button(header, text="▶", width=3, command=lambda: step(1)).pack(side="left")
    ttk.Button(header, text="This week",
               command=lambda: (week_offset.update(value=0), refresh())) \
        .pack(side="right")

    legend = ttk.Frame(parent)
    legend.pack(fill="x", pady=(0, 6))
    for label, color in [("Today", COLOR_TODAY),
                         ("Scheduled", COLOR_SCHEDULED),
                         ("Event", COLOR_EVENT),
                         ("Holiday", COLOR_HOLIDAY)]:
        sw = tk.Frame(legend, width=14, height=14, bg=color, relief="solid", bd=1)
        sw.pack(side="left", padx=(0, 4))
        sw.pack_propagate(False)
        ttk.Label(legend, text=label).pack(side="left", padx=(0, 14))

    grid_frame = ttk.Frame(parent)
    grid_frame.pack(fill="both", expand=True)

    for c, h in enumerate(WEEK_HEADERS):
        ttk.Label(grid_frame, text=h, anchor="center",
                  font=("TkDefaultFont", 10, "bold")) \
            .grid(row=0, column=c, sticky="nsew", padx=1, pady=1)

    day_cells = [None] * 7
    grid_frame.rowconfigure(1, weight=1)
    for c in range(7):
        grid_frame.columnconfigure(c, weight=1)
        cell = tk.Label(grid_frame, text="", relief="solid", bd=1,
                        anchor="nw", justify="left", padx=6, pady=4,
                        wraplength=160, bg=COLOR_DEFAULT, fg="black")
        cell.grid(row=1, column=c, sticky="nsew", padx=1, pady=1)
        day_cells[c] = cell

    def refresh():
        today = dt.date.today()
        days_back = today.weekday()
        monday = today - dt.timedelta(days=days_back) \
                       + dt.timedelta(weeks=week_offset["value"])
        sunday = monday + dt.timedelta(days=6)
        title_var.set(
            f"Week of {dateutil_dmy.format_date_dmy(monday.isoformat())}  →  "
            f"{dateutil_dmy.format_date_dmy(sunday.isoformat())}"
        )

        plans = db.list_meal_plans_in_range(conn, user_id,
                                            monday.isoformat(),
                                            sunday.isoformat())
        plans_by_date = {p["plan_date"]: p for p in plans}

        events_by_date = {}
        for ev in db.list_events_in_range(conn, user_id,
                                          monday.isoformat(),
                                          sunday.isoformat()):
            events_by_date.setdefault(ev["occurrence_date"], []).append(ev)

        holidays_rows = conn.execute(
            "SELECT name, holiday_date, suggested_tag FROM holidays "
            "WHERE holiday_date BETWEEN ? AND ?",
            (monday.isoformat(), sunday.isoformat()),
        ).fetchall()
        holidays_by_date = {h["holiday_date"]: h for h in holidays_rows}

        today_iso = today.isoformat()

        for i in range(7):
            cell = day_cells[i]
            cell.unbind("<Button-1>")
            day = monday + dt.timedelta(days=i)
            iso = day.isoformat()

            if iso == today_iso:
                color = COLOR_TODAY
            elif iso in plans_by_date:
                color = COLOR_SCHEDULED
            elif iso in events_by_date:
                color = COLOR_EVENT
            elif iso in holidays_by_date:
                color = COLOR_HOLIDAY
            else:
                color = COLOR_DEFAULT

            lines = [day.strftime("%a %d %b")]
            if iso in holidays_by_date:
                lines.append("🎉 " + holidays_by_date[iso]["name"])
            if iso in events_by_date:
                for ev in events_by_date[iso]:
                    lines.append("🎂 " + ev["name"])
            if iso in plans_by_date:
                lines.append(_plan_short_label(conn, plans_by_date[iso]))
            else:
                lines.append("(nothing planned)")

            cell.config(text="\n".join(lines), bg=color, cursor="hand2", fg="black")
            cell.bind("<Button-1>",
                      lambda _e, iso=iso: _on_day_click(
                          parent.winfo_toplevel(), conn, user_id, iso,
                          lambda: (refresh(), state["month_refresh"]())))

    refresh()
    return refresh


def _build_today_view(parent, conn, user_id, state):
    """Big card for today: meal plan, holiday + event banner, action buttons."""
    container = ttk.Frame(parent)
    container.pack(fill="both", expand=True)

    title_lbl = ttk.Label(container, text="", font=("TkDefaultFont", 16, "bold"))
    title_lbl.pack(anchor="w", pady=(0, 8))

    holiday_lbl = ttk.Label(container, text="", foreground="firebrick",
                            font=("TkDefaultFont", 11, "bold"))
    holiday_lbl.pack(anchor="w", pady=(0, 2))

    events_lbl = ttk.Label(container, text="", foreground="purple",
                           font=("TkDefaultFont", 11, "bold"),
                           justify="left")
    events_lbl.pack(anchor="w", pady=(0, 8))

    plan_frame = ttk.LabelFrame(container, text="Today's plan", padding=8)
    plan_frame.pack(fill="x", pady=(0, 8))

    plan_summary = ttk.Label(plan_frame, text="", wraplength=600, justify="left")
    plan_summary.pack(anchor="w")

    btn_row = ttk.Frame(container)
    btn_row.pack(anchor="w", pady=(8, 0))
    plan_btn = ttk.Button(btn_row, text="Plan today's meal")
    edit_btn = ttk.Button(btn_row, text="Edit today's plan", state="disabled")
    shop_btn = ttk.Button(btn_row, text="📋 Shopping list",
                          state="disabled")
    plan_btn.pack(side="left", padx=4)
    edit_btn.pack(side="left", padx=4)
    shop_btn.pack(side="left", padx=4)

    def refresh():
        today = dt.date.today()
        title_lbl.config(text=today.strftime("Today — %A, %d-%m-%Y"))

        holiday = holidays_helper.get_holiday_for_date(conn, today.isoformat())
        holiday_lbl.config(text=("🎉 " + holiday["name"]) if holiday else "")

        events = db.list_events_in_range(conn, user_id,
                                         today.isoformat(),
                                         today.isoformat())
        if events:
            events_lbl.config(
                text="\n".join("🎂 " + ev["name"] for ev in events)
            )
        else:
            events_lbl.config(text="")

        plan = db.get_plan_for_date(conn, user_id, today.isoformat())
        if plan is None:
            plan_summary.config(text="No plan for today.")
            edit_btn.config(state="disabled")
            shop_btn.config(state="disabled")
            plan_btn.config(state="normal",
                            command=lambda: _on_day_click(
                                parent.winfo_toplevel(), conn, user_id,
                                today.isoformat(),
                                lambda: (state["month_refresh"](),
                                         state["week_refresh"](),
                                         refresh())))
        else:
            plan_summary.config(text=_plan_long_label(conn, plan))
            edit_btn.config(state="normal",
                            command=lambda: _on_day_click(
                                parent.winfo_toplevel(), conn, user_id,
                                today.isoformat(),
                                lambda: (state["month_refresh"](),
                                         state["week_refresh"](),
                                         refresh())))
            plan_btn.config(state="disabled")
            if plan["collection_id"] is not None:
                shop_btn.config(
                    state="normal",
                    command=lambda cid=plan["collection_id"]:
                        open_shopping_list_dialog(
                            parent.winfo_toplevel(), conn, cid))
            else:
                shop_btn.config(state="disabled")

    refresh()
    return refresh


def _plan_long_label(conn, plan):
    if plan["recipe_id"] is not None:
        r = conn.execute(
            "SELECT title, category, rating FROM recipes WHERE id = ?",
            (plan["recipe_id"],)).fetchone()
        if r is None:
            return "(recipe deleted)"
        stars = "⭐" * (r["rating"] or 0)
        notes = f"\nNotes: {plan['notes']}" if plan["notes"] else ""
        return f"Cooking: {r['title']}\nCategory: {r['category']}    {stars}{notes}"
    if plan["collection_id"] is not None:
        c = conn.execute(
            "SELECT name FROM collections WHERE id = ?",
            (plan["collection_id"],)).fetchone()
        if c is None:
            return "(collection deleted)"
        recipes = db.list_recipes_in_collection(conn, plan["collection_id"])
        rec_lines = "\n".join(f"  • {r['title']}" for r in recipes) or "  (empty)"
        notes = f"\nNotes: {plan['notes']}" if plan["notes"] else ""
        return f"Cooking from collection: {c['name']}\n{rec_lines}{notes}"
    return ""


def open_shopping_list_dialog(root, conn, collection_id):
    """Toplevel showing merged shopping list for a collection."""
    win = tk.Toplevel(root)
    win.title("Combined shopping list")
    win.geometry("440x520")
    win.transient(root)
    win.grab_set()

    summed, to_taste = db.merged_ingredients_for_collection(conn, collection_id)

    body = ttk.Frame(win, padding=12)
    body.pack(fill="both", expand=True)

    text = tk.Text(body, wrap="word", height=24, width=50)
    text.pack(fill="both", expand=True)

    lines = ["SHOPPING LIST", "=" * 30, ""]
    for item in sorted(summed.values(), key=lambda x: x["name"].lower()):
        qty = item["qty"]
        qty_str = str(int(qty)) if qty == int(qty) else f"{qty:g}"
        unit = (" " + item["unit"]) if item["unit"] else ""
        lines.append(f"  • {qty_str}{unit}  {item['name']}")

    if to_taste:
        lines.extend(["", "To taste:"])
        for t in to_taste:
            unit = (" " + t["unit"]) if t["unit"] else ""
            lines.append(f"  • {t['name']}{unit}  (in {t['recipe_title']})")

    text.insert("1.0", "\n".join(lines))
    text.config(state="disabled")

    ttk.Button(body, text="Close", command=win.destroy).pack(pady=(8, 0))


def open_event_dialog(root, conn, user_id, existing=None, on_saved=None):
    """Add/edit a personal event. existing=None for add, dict-like row for edit."""
    is_edit = existing is not None
    win = tk.Toplevel(root)
    win.title("Edit event" if is_edit else "Add event")
    win.geometry("440x320")
    win.transient(root)
    win.grab_set()

    pad = ttk.Frame(win, padding=12)
    pad.pack(fill="both", expand=True)

    ttk.Label(pad, text="Name:").grid(row=0, column=0, sticky="w", pady=4)
    name_var = tk.StringVar()
    ttk.Entry(pad, textvariable=name_var, width=34) \
        .grid(row=0, column=1, sticky="ew", pady=4)

    ttk.Label(pad, text="Date (DD-MM-YYYY):").grid(row=1, column=0, sticky="w", pady=4)
    date_var = tk.StringVar(value=dateutil_dmy.today_dmy())
    ttk.Entry(pad, textvariable=date_var, width=18) \
        .grid(row=1, column=1, sticky="w", pady=4)

    repeat_var = tk.BooleanVar(value=False)
    ttk.Checkbutton(pad, text="Repeats yearly (e.g. birthday)",
                    variable=repeat_var) \
        .grid(row=2, column=0, columnspan=2, sticky="w", pady=4)

    ttk.Label(pad, text="Notes (optional):") \
        .grid(row=3, column=0, columnspan=2, sticky="w", pady=(8, 2))
    notes_text = tk.Text(pad, height=5, width=40, wrap="word")
    notes_text.grid(row=4, column=0, columnspan=2, sticky="ew", pady=2)

    if is_edit:
        name_var.set(existing["name"])
        date_var.set(dateutil_dmy.format_date_dmy(existing["event_date"]))
        repeat_var.set(bool(existing["repeat_yearly"]))
        notes_text.insert("1.0", existing["notes"] or "")

    btn_row = ttk.Frame(pad)
    btn_row.grid(row=5, column=0, columnspan=2, sticky="e", pady=(10, 0))

    def do_save():
        name = name_var.get().strip()
        if not name:
            messagebox.showerror("Missing name",
                                 "Please give the event a name.", parent=win)
            return
        try:
            iso = dateutil_dmy.parse_date_dmy(date_var.get())
        except ValueError:
            messagebox.showerror("Bad date",
                                 "Use DD-MM-YYYY format (e.g. 27-05-2026).",
                                 parent=win)
            return
        notes = notes_text.get("1.0", tk.END).strip() or None
        try:
            if is_edit:
                db.update_event(conn, existing["id"],
                                name=name, event_date=iso,
                                repeat_yearly=repeat_var.get(),
                                notes=notes)
            else:
                db.insert_event(conn, user_id, name, iso,
                                repeat_yearly=repeat_var.get(),
                                notes=notes)
        except Exception as e:
            messagebox.showerror("Save failed", str(e), parent=win)
            return
        win.destroy()
        if on_saved:
            on_saved()

    ttk.Button(btn_row, text="Cancel", command=win.destroy).pack(side="right", padx=4)
    ttk.Button(btn_row, text="Save", command=do_save).pack(side="right")

    pad.columnconfigure(1, weight=1)


def open_manage_events_dialog(root, conn, user_id, on_changed=None):
    """List the user's events with edit/delete buttons."""
    win = tk.Toplevel(root)
    win.title("Manage events")
    win.geometry("520x440")
    win.transient(root)
    win.grab_set()

    body = ttk.Frame(win, padding=12)
    body.pack(fill="both", expand=True)

    ttk.Label(body, text="Your events", font=("TkDefaultFont", 11, "bold")) \
        .pack(anchor="w")

    listbox = tk.Listbox(body, height=14)
    listbox.pack(fill="both", expand=True, pady=(4, 6))

    state = {"event_ids": []}

    def refresh():
        rows = db.list_user_events(conn, user_id)
        listbox.delete(0, tk.END)
        state["event_ids"] = []
        for r in rows:
            display = dateutil_dmy.format_date_dmy(r["event_date"])
            repeat = "  ↻ yearly" if r["repeat_yearly"] else ""
            listbox.insert(tk.END, f"{display}    🎂 {r['name']}{repeat}")
            state["event_ids"].append(r["id"])
        if not rows:
            listbox.insert(tk.END, "(no events yet — use + Add event on the calendar)")

    def selected_event():
        sel = listbox.curselection()
        if not sel:
            return None
        idx = sel[0]
        if idx >= len(state["event_ids"]):
            return None
        eid = state["event_ids"][idx]
        return db.get_event(conn, eid)

    def do_edit():
        ev = selected_event()
        if ev is None:
            return
        open_event_dialog(win, conn, user_id, existing=ev,
                          on_saved=lambda: (refresh(),
                                            on_changed and on_changed()))

    def do_delete():
        ev = selected_event()
        if ev is None:
            return
        if not messagebox.askyesno("Delete event",
                                   f"Delete '{ev['name']}'?", parent=win):
            return
        db.delete_event(conn, ev["id"])
        refresh()
        if on_changed:
            on_changed()

    def do_add():
        open_event_dialog(win, conn, user_id,
                          on_saved=lambda: (refresh(),
                                            on_changed and on_changed()))

    btn_row = ttk.Frame(body)
    btn_row.pack(fill="x")
    ttk.Button(btn_row, text="+ Add event", command=do_add).pack(side="left", padx=(0, 4))
    ttk.Button(btn_row, text="Edit", command=do_edit).pack(side="left", padx=4)
    ttk.Button(btn_row, text="Delete", command=do_delete).pack(side="left", padx=4)
    ttk.Button(btn_row, text="Close", command=win.destroy).pack(side="right")

    refresh()
