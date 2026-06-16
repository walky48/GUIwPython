"""Main application window — opened after login.

open_main_window() builds the menu bar and the four-tab Notebook (Home,
Recipes, Collections, Calendar). Each tab module owns its own contents.
"""
import tkinter as tk
from tkinter import ttk

import session
import recipes_view
import collections_view
import calendar_view
import home_view


def open_main_window(root, conn, username, on_logout):
    """Build and show the main window. Calls on_logout() when the user logs out."""
    win = tk.Toplevel(root)
    win.title(f"Recipe Manager — {username}")
    win.geometry("1100x700")

    _build_menu_bar(win, root, on_logout)
    _build_tabs(win, conn, username)

    win.protocol("WM_DELETE_WINDOW", root.destroy)


def _build_menu_bar(win, root, on_logout):
    menu_bar = tk.Menu(win)

    file_menu = tk.Menu(menu_bar, tearoff=0)

    def do_logout():
        win.destroy()
        on_logout()

    def do_exit():
        root.destroy()

    file_menu.add_command(label="Logout", command=do_logout)
    file_menu.add_separator()
    file_menu.add_command(label="Exit", command=do_exit)
    menu_bar.add_cascade(label="File", menu=file_menu)

    win.config(menu=menu_bar)


def _build_tabs(win, conn, username):
    notebook = ttk.Notebook(win)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

    user_id = session.get_current_user_id()

    home_frame = ttk.Frame(notebook)
    notebook.add(home_frame, text="Home")
    home_view.build_home_tab(home_frame, conn, user_id, username)

    recipes_frame = ttk.Frame(notebook)
    notebook.add(recipes_frame, text="Recipes")
    recipes_view.build_recipes_tab(recipes_frame, conn, user_id)

    collections_frame = ttk.Frame(notebook)
    notebook.add(collections_frame, text="Collections")
    collections_view.build_collections_tab(collections_frame, conn, user_id)

    cal_frame = ttk.Frame(notebook)
    notebook.add(cal_frame, text="Calendar")
    calendar_view.build_calendar_tab(cal_frame, conn, user_id)
