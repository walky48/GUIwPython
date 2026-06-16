"""Recipes tab: list (left) + detail pane (right) + search/filter (top).

Public entry point: build_recipes_tab(parent, conn, user_id).
The CATEGORIES constant is the single source of truth for the filter
combobox and the recipe form.
"""
import tkinter as tk
from tkinter import ttk

import db


CATEGORIES = ["Breakfast", "Soup", "Salad", "Lunch", "Dinner",
              "Dessert", "Snack", "Drink", "Other"]


def build_recipes_tab(parent, conn, user_id):
    """Populate the given parent frame with the entire Recipes UI."""
    state = {
        "recipe_ids": [],
        "selected_id": None,
    }

    filter_bar = ttk.LabelFrame(parent, text="Search & filter", padding=8)
    filter_bar.pack(fill="x", padx=8, pady=(8, 4))

    ttk.Label(filter_bar, text="Search:").grid(row=0, column=0, sticky="w", padx=(0, 4))
    search_var = tk.StringVar()
    ttk.Entry(filter_bar, textvariable=search_var, width=22) \
        .grid(row=0, column=1, padx=(0, 12))

    ttk.Label(filter_bar, text="Category:").grid(row=0, column=2, sticky="w", padx=(0, 4))
    category_var = tk.StringVar(value="All")
    ttk.Combobox(filter_bar, textvariable=category_var,
                 values=["All"] + CATEGORIES, state="readonly", width=12) \
        .grid(row=0, column=3, padx=(0, 12))

    ttk.Label(filter_bar, text="Min rating:").grid(row=0, column=4, sticky="w", padx=(0, 4))
    rating_var = tk.IntVar(value=0)
    ttk.Combobox(filter_bar, textvariable=rating_var,
                 values=[0, 1, 2, 3, 4, 5], state="readonly", width=4) \
        .grid(row=0, column=5, padx=(0, 12))

    ttk.Label(filter_bar, text="Tag:").grid(row=0, column=6, sticky="w", padx=(0, 4))
    tag_var = tk.StringVar(value="All")
    tag_combo = ttk.Combobox(filter_bar, textvariable=tag_var, state="readonly", width=14)
    tag_combo.grid(row=0, column=7, padx=(0, 12))

    apply_btn = ttk.Button(filter_bar, text="Apply")
    apply_btn.grid(row=0, column=8, padx=(0, 4))
    reset_btn = ttk.Button(filter_bar, text="Reset")
    reset_btn.grid(row=0, column=9)

    body = ttk.Frame(parent)
    body.pack(fill="both", expand=True, padx=8, pady=(0, 8))
    body.columnconfigure(0, weight=1)
    body.columnconfigure(1, weight=2)
    body.rowconfigure(0, weight=1)

    list_frame = ttk.LabelFrame(body, text="Recipes", padding=4)
    list_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 4))
    list_frame.rowconfigure(0, weight=1)
    list_frame.columnconfigure(0, weight=1)

    listbox = tk.Listbox(list_frame, exportselection=False, height=20)
    listbox.grid(row=0, column=0, sticky="nsew")
    list_scroll = ttk.Scrollbar(list_frame, orient="vertical", command=listbox.yview)
    list_scroll.grid(row=0, column=1, sticky="ns")
    listbox.configure(yscrollcommand=list_scroll.set)

    new_btn = ttk.Button(list_frame, text="+ New recipe")
    new_btn.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(4, 0))

    detail_frame = ttk.LabelFrame(body, text="Detail", padding=8)
    detail_frame.grid(row=0, column=1, sticky="nsew")

    detail_widgets = _build_detail_pane(detail_frame)

    def refresh_tag_dropdown():
        tags = ["All"] + [t["name"] for t in db.list_all_tags(conn)]
        tag_combo["values"] = tags

    def refresh_list():
        cat = category_var.get()
        tag = tag_var.get()
        rows = db.list_visible_recipes_for_user(
            conn, user_id,
            search=search_var.get().strip() or None,
            category=cat if cat and cat != "All" else None,
            min_rating=rating_var.get() or None,
            tag=tag if tag and tag != "All" else None,
        )
        listbox.delete(0, tk.END)
        state["recipe_ids"] = []
        for r in rows:
            label = f"{'⭐' * (r['rating'] or 0):<5}  {r['title']}"
            listbox.insert(tk.END, label)
            state["recipe_ids"].append(r["id"])
        list_frame.config(text=f"Recipes ({len(rows)})")
        _clear_detail(detail_widgets)
        state["selected_id"] = None

    def on_select(event=None):
        sel = listbox.curselection()
        if not sel:
            return
        rid = state["recipe_ids"][sel[0]]
        state["selected_id"] = rid
        detail = db.get_recipe_detail(conn, rid, user_id=user_id)
        if detail:
            _show_detail(detail_widgets, detail)
            _wire_detail_buttons(parent, conn, user_id, detail,
                                 detail_widgets, refresh_tag_dropdown, refresh_list)

    def reset_filters():
        search_var.set("")
        category_var.set("All")
        rating_var.set(0)
        tag_var.set("All")
        refresh_list()

    listbox.bind("<<ListboxSelect>>", on_select)
    apply_btn.config(command=refresh_list)
    reset_btn.config(command=reset_filters)
    def open_new_form():
        from recipe_form import open_recipe_form
        open_recipe_form(parent.winfo_toplevel(), conn, user_id,
                         recipe_id=None,
                         on_saved=lambda: (refresh_tag_dropdown(), refresh_list()))

    new_btn.config(command=open_new_form)

    refresh_tag_dropdown()
    refresh_list()

    return {
        "refresh_list": refresh_list,
        "refresh_tag_dropdown": refresh_tag_dropdown,
        "state": state,
        "new_btn": new_btn,
        "detail_widgets": detail_widgets,
    }


def _build_detail_pane(parent):
    parent.columnconfigure(0, weight=1)
    parent.rowconfigure(4, weight=1)

    title_lbl = ttk.Label(parent, text="(select a recipe)",
                          font=("TkDefaultFont", 13, "bold"), wraplength=400)
    title_lbl.grid(row=0, column=0, sticky="w")

    meta_lbl = ttk.Label(parent, text="", foreground="gray")
    meta_lbl.grid(row=1, column=0, sticky="w", pady=(2, 6))

    tags_lbl = ttk.Label(parent, text="", wraplength=400)
    tags_lbl.grid(row=2, column=0, sticky="w", pady=(0, 6))

    ttk.Label(parent, text="Ingredients:", font=("TkDefaultFont", 10, "bold")) \
        .grid(row=3, column=0, sticky="w")
    ing_text = tk.Text(parent, height=8, width=50, wrap="word", state="disabled")
    ing_text.grid(row=4, column=0, sticky="nsew", pady=(2, 6))

    ttk.Label(parent, text="Instructions:", font=("TkDefaultFont", 10, "bold")) \
        .grid(row=5, column=0, sticky="w")
    instr_text = tk.Text(parent, height=10, width=50, wrap="word", state="disabled")
    instr_text.grid(row=6, column=0, sticky="nsew", pady=(2, 6))

    btn_row = ttk.Frame(parent)
    btn_row.grid(row=7, column=0, sticky="ew", pady=(2, 0))
    edit_btn = ttk.Button(btn_row, text="Edit", state="disabled")
    edit_btn.pack(side="left", padx=(0, 4))
    delete_btn = ttk.Button(btn_row, text="Delete", state="disabled")
    delete_btn.pack(side="left", padx=(0, 4))

    return {
        "title_lbl": title_lbl, "meta_lbl": meta_lbl, "tags_lbl": tags_lbl,
        "ing_text": ing_text, "instr_text": instr_text,
        "edit_btn": edit_btn, "delete_btn": delete_btn,
    }


def _show_detail(w, detail):
    r = detail["recipe"]
    w["title_lbl"].config(text=r["title"])
    rating = "⭐" * (r["rating"] or 0) or "(unrated)"
    w["meta_lbl"].config(text=f"Category: {r['category']}    Rating: {rating}")
    tag_text = "Tags: " + (", ".join("#" + t["name"] for t in detail["tags"]) or "(none)")
    w["tags_lbl"].config(text=tag_text)
    _set_text(w["ing_text"], _format_ingredients(detail["ingredients"]))
    _set_text(w["instr_text"], r["instructions"])
    w["edit_btn"].config(state="normal")
    w["delete_btn"].config(state="normal")


def _format_ingredients(rows):
    lines = []
    for ing in rows:
        qty = ing["quantity"]
        unit = ing["unit"] or ""
        if qty is None:
            prefix = "to taste"
        elif qty == int(qty):
            prefix = f"{int(qty)} {unit}".strip()
        else:
            prefix = f"{qty:g} {unit}".strip()
        lines.append(f"  • {prefix}  {ing['name']}")
    return "\n".join(lines) if lines else "(none)"


def _set_text(text_widget, content):
    text_widget.config(state="normal")
    text_widget.delete("1.0", tk.END)
    text_widget.insert("1.0", content or "")
    text_widget.config(state="disabled")


def _clear_detail(w):
    w["title_lbl"].config(text="(select a recipe)")
    w["meta_lbl"].config(text="")
    w["tags_lbl"].config(text="")
    _set_text(w["ing_text"], "")
    _set_text(w["instr_text"], "")
    w["edit_btn"].config(state="disabled")
    w["delete_btn"].config(state="disabled")


def _wire_detail_buttons(parent, conn, user_id, detail, w,
                         refresh_tag_dropdown, refresh_list):
    """Bind Edit / Delete buttons for the currently-selected recipe."""
    from tkinter import messagebox
    rid = detail["recipe"]["id"]

    def do_edit():
        from recipe_form import open_recipe_form
        open_recipe_form(parent.winfo_toplevel(), conn, user_id,
                         recipe_id=rid,
                         on_saved=lambda: (refresh_tag_dropdown(), refresh_list()))

    def do_delete():
        if not messagebox.askyesno(
                "Delete recipe?",
                f"Permanently delete '{detail['recipe']['title']}'?",
                parent=parent.winfo_toplevel()):
            return
        db.delete_user_recipe(conn, rid)
        refresh_list()

    w["edit_btn"].config(command=do_edit)
    w["delete_btn"].config(command=do_delete)
