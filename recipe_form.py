"""Recipe Form Toplevel — Add and Edit a user recipe.

Public entry: open_recipe_form(root, conn, user_id, recipe_id=None, on_saved=None)
- recipe_id=None means "Add new"; otherwise "Edit existing".
- on_saved() is called after a successful save so callers can refresh their UI.
"""
import tkinter as tk
from tkinter import ttk, messagebox

import db
from recipes_view import CATEGORIES


def open_recipe_form(root, conn, user_id, recipe_id=None, on_saved=None):
    is_edit = recipe_id is not None
    win = tk.Toplevel(root)
    win.title("Edit Recipe" if is_edit else "Add Recipe")
    win.geometry("560x720")
    win.transient(root)
    win.grab_set()

    container = ttk.Frame(win, padding=12)
    container.pack(fill="both", expand=True)

    ttk.Label(container, text="Title:").grid(row=0, column=0, sticky="w", pady=4)
    title_var = tk.StringVar()
    ttk.Entry(container, textvariable=title_var, width=44) \
        .grid(row=0, column=1, columnspan=3, sticky="ew", pady=4)

    ttk.Label(container, text="Category:").grid(row=1, column=0, sticky="w", pady=4)
    category_var = tk.StringVar(value=CATEGORIES[0])
    ttk.Combobox(container, textvariable=category_var, values=CATEGORIES,
                 state="readonly", width=18) \
        .grid(row=1, column=1, sticky="w", pady=4)

    ttk.Label(container, text="Rating:").grid(row=1, column=2, sticky="e", pady=4)
    rating_var = tk.IntVar(value=0)
    tk.Spinbox(container, from_=0, to=5, textvariable=rating_var, width=4) \
        .grid(row=1, column=3, sticky="w", pady=4)

    ttk.Label(container,
              text="Tags (comma-separated; new tags will be created):") \
        .grid(row=2, column=0, columnspan=4, sticky="w", pady=(8, 0))
    tags_var = tk.StringVar()
    ttk.Entry(container, textvariable=tags_var, width=60) \
        .grid(row=3, column=0, columnspan=4, sticky="ew", pady=4)

    ing_frame = ttk.LabelFrame(container, text="Ingredients", padding=6)
    ing_frame.grid(row=4, column=0, columnspan=4, sticky="ew", pady=(8, 4))

    ttk.Label(ing_frame, text="Qty").grid(row=0, column=0, padx=2)
    ttk.Label(ing_frame, text="Unit").grid(row=0, column=1, padx=2)
    ttk.Label(ing_frame, text="Name").grid(row=0, column=2, padx=2)

    ingredient_rows = []

    def add_ingredient_row(name="", qty="", unit=""):
        row_index = len(ingredient_rows) + 1
        qty_var = tk.StringVar(value="" if qty in (None, "") else str(qty))
        unit_var = tk.StringVar(value=unit or "")
        name_var = tk.StringVar(value=name)

        qty_entry = ttk.Entry(ing_frame, textvariable=qty_var, width=8)
        unit_entry = ttk.Entry(ing_frame, textvariable=unit_var, width=8)
        name_entry = ttk.Entry(ing_frame, textvariable=name_var, width=30)

        qty_entry.grid(row=row_index, column=0, padx=2, pady=2)
        unit_entry.grid(row=row_index, column=1, padx=2, pady=2)
        name_entry.grid(row=row_index, column=2, padx=2, pady=2)

        row_obj = {"qty_var": qty_var, "unit_var": unit_var, "name_var": name_var,
                   "qty_entry": qty_entry, "unit_entry": unit_entry, "name_entry": name_entry}

        def remove_row():
            for w in (qty_entry, unit_entry, name_entry, remove_btn):
                w.destroy()
            ingredient_rows.remove(row_obj)

        remove_btn = ttk.Button(ing_frame, text="✕", width=2, command=remove_row)
        remove_btn.grid(row=row_index, column=3, padx=2)
        row_obj["remove_btn"] = remove_btn

        ingredient_rows.append(row_obj)

    add_btn = ttk.Button(ing_frame, text="+ Add ingredient row",
                         command=add_ingredient_row)
    add_btn.grid(row=99, column=0, columnspan=4, pady=(4, 0))

    ttk.Label(container, text="Instructions:") \
        .grid(row=5, column=0, columnspan=4, sticky="w", pady=(8, 0))
    instr_text = tk.Text(container, height=8, width=60, wrap="word")
    instr_text.grid(row=6, column=0, columnspan=4, sticky="ew", pady=4)

    coll_frame = ttk.LabelFrame(container, text="Add to collections", padding=6)
    coll_frame.grid(row=7, column=0, columnspan=4, sticky="ew", pady=(8, 4))

    collection_vars = {}
    for c in db.list_user_collections(conn, user_id):
        var = tk.BooleanVar(value=bool(c["is_default"]))
        ttk.Checkbutton(coll_frame, variable=var,
                        text=c["name"] + (" (default)" if c["is_default"] else "")) \
            .pack(anchor="w")
        collection_vars[c["id"]] = var

    btn_row = ttk.Frame(container)
    btn_row.grid(row=8, column=0, columnspan=4, sticky="e", pady=(10, 0))

    def gather_form():
        title = title_var.get().strip()
        category = category_var.get()
        try:
            rating = int(rating_var.get())
        except (tk.TclError, ValueError):
            rating = 0
        instr = instr_text.get("1.0", tk.END).strip()
        ingredients = []
        for r in ingredient_rows:
            name = r["name_var"].get().strip()
            if not name:
                continue
            qty_str = r["qty_var"].get().strip()
            try:
                qty = float(qty_str) if qty_str else None
            except ValueError:
                qty = None
            unit = r["unit_var"].get().strip()
            ingredients.append((name, qty, unit))
        tag_names = [t.strip() for t in tags_var.get().split(",") if t.strip()]
        collection_ids = [cid for cid, v in collection_vars.items() if v.get()]
        return {
            "recipe": {"title": title, "category": category,
                       "instructions": instr, "rating": rating},
            "ingredients": ingredients,
            "tag_names": tag_names,
            "collection_ids": collection_ids,
        }

    def do_save():
        form = gather_form()
        if not form["recipe"]["title"]:
            messagebox.showerror("Missing title", "Please give the recipe a title.",
                                 parent=win)
            return
        if not form["recipe"]["category"]:
            messagebox.showerror("Missing category", "Please pick a category.",
                                 parent=win)
            return
        try:
            if is_edit:
                db.update_user_recipe(conn, recipe_id, **form)
            else:
                db.create_user_recipe(conn, user_id, **form)
        except Exception as e:
            messagebox.showerror("Save failed", str(e), parent=win)
            return
        win.destroy()
        if on_saved:
            on_saved()

    ttk.Button(btn_row, text="Cancel", command=win.destroy).pack(side="right", padx=4)
    ttk.Button(btn_row, text="Save", command=do_save).pack(side="right")

    if is_edit:
        detail = db.get_recipe_detail(conn, recipe_id, user_id=user_id)
        r = detail["recipe"]
        title_var.set(r["title"])
        category_var.set(r["category"])
        rating_var.set(r["rating"] or 0)
        tags_var.set(", ".join(t["name"] for t in detail["tags"]))
        instr_text.insert("1.0", r["instructions"] or "")
        for ing in detail["ingredients"]:
            add_ingredient_row(name=ing["name"],
                               qty=ing["quantity"],
                               unit=ing["unit"] or "")
        chosen = {c["id"] for c in detail["collections"]}
        for cid, var in collection_vars.items():
            var.set(cid in chosen)
    else:
        add_ingredient_row()

    container.columnconfigure(1, weight=1)
    container.columnconfigure(2, weight=1)
    container.columnconfigure(3, weight=1)
