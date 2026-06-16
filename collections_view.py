"""Collections tab: collections list (left) + recipes-in-this-collection (right).

Provides New / Rename / Delete collection actions, and Add / Remove recipe
to/from the selected collection.
"""
import tkinter as tk
from tkinter import ttk, messagebox

import db


def build_collections_tab(parent, conn, user_id):
    state = {
        "collection_ids": [],
        "selected_collection_id": None,
        "recipe_ids": [],
        "selected_recipe_id": None,
    }

    body = ttk.Frame(parent)
    body.pack(fill="both", expand=True, padx=8, pady=8)
    body.columnconfigure(0, weight=1)
    body.columnconfigure(1, weight=2)
    body.rowconfigure(0, weight=1)

    left = ttk.LabelFrame(body, text="Your collections", padding=4)
    left.grid(row=0, column=0, sticky="nsew", padx=(0, 4))
    left.rowconfigure(0, weight=1)
    left.columnconfigure(0, weight=1)

    coll_listbox = tk.Listbox(left, exportselection=False, height=22)
    coll_listbox.grid(row=0, column=0, sticky="nsew")

    coll_btn_row = ttk.Frame(left)
    coll_btn_row.grid(row=1, column=0, sticky="ew", pady=(4, 0))
    new_coll_btn = ttk.Button(coll_btn_row, text="+ New")
    rename_coll_btn = ttk.Button(coll_btn_row, text="Rename", state="disabled")
    delete_coll_btn = ttk.Button(coll_btn_row, text="Delete", state="disabled")
    new_coll_btn.pack(side="left", padx=(0, 2))
    rename_coll_btn.pack(side="left", padx=2)
    delete_coll_btn.pack(side="left", padx=2)

    right = ttk.LabelFrame(body, text="Recipes in collection", padding=4)
    right.grid(row=0, column=1, sticky="nsew")
    right.rowconfigure(0, weight=1)
    right.columnconfigure(0, weight=1)

    recipes_listbox = tk.Listbox(right, exportselection=False, height=22)
    recipes_listbox.grid(row=0, column=0, sticky="nsew")

    rec_btn_row = ttk.Frame(right)
    rec_btn_row.grid(row=1, column=0, sticky="ew", pady=(4, 0))
    add_rec_btn = ttk.Button(rec_btn_row, text="+ Add recipe", state="disabled")
    remove_rec_btn = ttk.Button(rec_btn_row, text="Remove from collection", state="disabled")
    add_rec_btn.pack(side="left", padx=(0, 2))
    remove_rec_btn.pack(side="left", padx=2)

    def refresh_collections():
        cols = db.list_user_collections(conn, user_id)
        coll_listbox.delete(0, tk.END)
        state["collection_ids"] = []
        for c in cols:
            label = c["name"] + ("  (default)" if c["is_default"] else "")
            coll_listbox.insert(tk.END, label)
            state["collection_ids"].append(c["id"])
        recipes_listbox.delete(0, tk.END)
        state["recipe_ids"] = []
        right.config(text="Recipes in collection")
        rename_coll_btn.config(state="disabled")
        delete_coll_btn.config(state="disabled")
        add_rec_btn.config(state="disabled")
        remove_rec_btn.config(state="disabled")
        state["selected_collection_id"] = None

    def refresh_recipes():
        cid = state["selected_collection_id"]
        recipes_listbox.delete(0, tk.END)
        state["recipe_ids"] = []
        if cid is None:
            return
        for r in db.list_recipes_in_collection(conn, cid):
            stars = "⭐" * (r["rating"] or 0)
            recipes_listbox.insert(tk.END, f"{stars:<5} {r['title']}")
            state["recipe_ids"].append(r["id"])

    def on_collection_select(event=None):
        sel = coll_listbox.curselection()
        if not sel:
            return
        cid = state["collection_ids"][sel[0]]
        state["selected_collection_id"] = cid
        col = db.get_collection(conn, cid)
        right.config(text=f"Recipes in '{col['name']}'")
        if col["is_default"]:
            rename_coll_btn.config(state="disabled")
            delete_coll_btn.config(state="disabled")
        else:
            rename_coll_btn.config(state="normal")
            delete_coll_btn.config(state="normal")
        add_rec_btn.config(state="normal")
        refresh_recipes()

    def on_recipe_select(event=None):
        sel = recipes_listbox.curselection()
        if not sel:
            remove_rec_btn.config(state="disabled")
            state["selected_recipe_id"] = None
            return
        state["selected_recipe_id"] = state["recipe_ids"][sel[0]]
        remove_rec_btn.config(state="normal")

    def do_new_collection():
        _open_new_collection_dialog(parent.winfo_toplevel(), conn, user_id,
                                    on_done=refresh_collections)

    def do_rename():
        cid = state["selected_collection_id"]
        if cid is None:
            return
        col = db.get_collection(conn, cid)
        new_name = _prompt_text(parent.winfo_toplevel(), "Rename collection",
                                "New name:", initial=col["name"])
        if new_name and new_name.strip() and new_name != col["name"]:
            try:
                db.rename_collection(conn, cid, new_name.strip())
                refresh_collections()
            except Exception as e:
                messagebox.showerror("Rename failed", str(e),
                                     parent=parent.winfo_toplevel())

    def do_delete():
        cid = state["selected_collection_id"]
        if cid is None:
            return
        col = db.get_collection(conn, cid)
        if not messagebox.askyesno(
                "Delete collection",
                f"Delete collection '{col['name']}'? "
                "Recipes themselves are NOT deleted.",
                parent=parent.winfo_toplevel()):
            return
        try:
            db.delete_collection(conn, cid)
            refresh_collections()
        except db.DefaultCollectionError as e:
            messagebox.showerror("Cannot delete", str(e),
                                 parent=parent.winfo_toplevel())

    def do_add_recipe():
        cid = state["selected_collection_id"]
        if cid is None:
            return
        _open_pick_recipe_dialog(parent.winfo_toplevel(), conn, user_id,
                                 collection_id=cid,
                                 on_done=refresh_recipes)

    def do_remove_recipe():
        cid = state["selected_collection_id"]
        rid = state["selected_recipe_id"]
        if cid is None or rid is None:
            return
        db.remove_recipe_from_collection(conn, rid, cid)
        refresh_recipes()

    coll_listbox.bind("<<ListboxSelect>>", on_collection_select)
    recipes_listbox.bind("<<ListboxSelect>>", on_recipe_select)
    new_coll_btn.config(command=do_new_collection)
    rename_coll_btn.config(command=do_rename)
    delete_coll_btn.config(command=do_delete)
    add_rec_btn.config(command=do_add_recipe)
    remove_rec_btn.config(command=do_remove_recipe)

    refresh_collections()


def _open_new_collection_dialog(root, conn, user_id, on_done):
    win = tk.Toplevel(root)
    win.title("New Collection")
    win.geometry("400x260")
    win.transient(root)
    win.grab_set()

    pad = ttk.Frame(win, padding=12)
    pad.pack(fill="both", expand=True)

    ttk.Label(pad, text="Name:").grid(row=0, column=0, sticky="w", pady=4)
    name_var = tk.StringVar()
    ttk.Entry(pad, textvariable=name_var, width=30).grid(row=0, column=1, pady=4)

    ttk.Label(pad, text="Description (optional):") \
        .grid(row=1, column=0, columnspan=2, sticky="w", pady=(8, 2))
    desc_text = tk.Text(pad, height=6, width=40, wrap="word")
    desc_text.grid(row=2, column=0, columnspan=2, pady=4)

    err = ttk.Label(pad, text="", foreground="red")
    err.grid(row=3, column=0, columnspan=2, sticky="w", pady=(4, 0))

    btn_row = ttk.Frame(pad)
    btn_row.grid(row=4, column=0, columnspan=2, sticky="e", pady=(8, 0))

    def do_create():
        name = name_var.get().strip()
        if not name:
            err.config(text="Name cannot be empty.")
            return
        try:
            db.create_collection(conn, user_id, name,
                                 desc_text.get("1.0", tk.END).strip())
        except Exception as e:
            err.config(text=str(e))
            return
        win.destroy()
        on_done()

    ttk.Button(btn_row, text="Cancel", command=win.destroy).pack(side="right", padx=4)
    ttk.Button(btn_row, text="Create", command=do_create).pack(side="right")


def _open_pick_recipe_dialog(root, conn, user_id, collection_id, on_done):
    win = tk.Toplevel(root)
    win.title("Add recipe to collection")
    win.geometry("420x460")
    win.transient(root)
    win.grab_set()

    ttk.Label(win, text="Pick a recipe to add:", padding=8).pack(anchor="w")

    listbox = tk.Listbox(win)
    listbox.pack(fill="both", expand=True, padx=8, pady=4)

    rows = db.list_visible_recipes_for_user(conn, user_id)
    ids = []
    for r in rows:
        listbox.insert(tk.END, r["title"])
        ids.append(r["id"])

    def do_add():
        sel = listbox.curselection()
        if not sel:
            return
        rid = ids[sel[0]]
        db.add_recipe_to_collection(conn, rid, collection_id)
        win.destroy()
        on_done()

    btn_row = ttk.Frame(win, padding=8)
    btn_row.pack(fill="x")
    ttk.Button(btn_row, text="Cancel", command=win.destroy).pack(side="right", padx=4)
    ttk.Button(btn_row, text="Add", command=do_add).pack(side="right")


def _prompt_text(root, title, label, initial=""):
    """Tiny synchronous text prompt. Returns the entered string or None on cancel."""
    win = tk.Toplevel(root)
    win.title(title)
    win.geometry("360x140")
    win.transient(root)
    win.grab_set()

    ttk.Label(win, text=label, padding=8).pack(anchor="w")
    var = tk.StringVar(value=initial)
    ttk.Entry(win, textvariable=var, width=40).pack(padx=8, fill="x")

    result = {"value": None}

    def ok():
        result["value"] = var.get()
        win.destroy()

    btn_row = ttk.Frame(win, padding=8)
    btn_row.pack(fill="x")
    ttk.Button(btn_row, text="Cancel", command=win.destroy).pack(side="right", padx=4)
    ttk.Button(btn_row, text="OK", command=ok).pack(side="right")
    win.wait_window()
    return result["value"]
