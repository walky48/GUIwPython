"""Login Toplevel for the Recipe Manager.

A ttk.Notebook with two tabs — 'Sign In' and 'Sign Up'.
On success, calls on_success(user_id, username) and destroys itself.
"""
import tkinter as tk
from tkinter import ttk

import auth


def open_login_window(root, conn, on_success):
    """Build and show the login Toplevel attached to `root`."""
    win = tk.Toplevel(root)
    win.title("Recipe Manager — Login")
    win.geometry("420x360")
    win.resizable(False, False)

    win.protocol("WM_DELETE_WINDOW", root.destroy)

    notebook = ttk.Notebook(win)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

    sign_in_tab = ttk.Frame(notebook, padding=20)
    sign_up_tab = ttk.Frame(notebook, padding=20)
    notebook.add(sign_in_tab, text="Sign In")
    notebook.add(sign_up_tab, text="Sign Up")

    _build_sign_in_tab(sign_in_tab, conn, win, on_success)
    _build_sign_up_tab(sign_up_tab, conn, win, on_success)


def _build_sign_in_tab(parent, conn, win, on_success):
    ttk.Label(parent, text="Welcome back!", font=("TkDefaultFont", 12, "bold")) \
        .grid(row=0, column=0, columnspan=2, pady=(0, 15), sticky="w")

    ttk.Label(parent, text="Username:").grid(row=1, column=0, sticky="w", pady=6)
    username_var = tk.StringVar()
    ttk.Entry(parent, textvariable=username_var, width=28) \
        .grid(row=1, column=1, pady=6)

    ttk.Label(parent, text="Password:").grid(row=2, column=0, sticky="w", pady=6)
    password_var = tk.StringVar()
    ttk.Entry(parent, textvariable=password_var, show="*", width=28) \
        .grid(row=2, column=1, pady=6)

    error_label = ttk.Label(parent, text="", foreground="red", wraplength=300)
    error_label.grid(row=3, column=0, columnspan=2, pady=(8, 0))

    def do_login():
        try:
            user_id = auth.login(conn, username_var.get(), password_var.get())
            win.destroy()
            on_success(user_id, username_var.get().strip())
        except auth.AuthError as e:
            error_label.config(text=str(e))

    ttk.Button(parent, text="Sign In", command=do_login) \
        .grid(row=4, column=0, columnspan=2, pady=20)


def _build_sign_up_tab(parent, conn, win, on_success):
    from tkinter import messagebox

    ttk.Label(parent, text="Create a new account",
              font=("TkDefaultFont", 12, "bold")) \
        .grid(row=0, column=0, columnspan=2, pady=(0, 15), sticky="w")

    ttk.Label(parent, text="Username:").grid(row=1, column=0, sticky="w", pady=6)
    username_var = tk.StringVar()
    ttk.Entry(parent, textvariable=username_var, width=28) \
        .grid(row=1, column=1, pady=6)

    ttk.Label(parent, text="Password:").grid(row=2, column=0, sticky="w", pady=6)
    password_var = tk.StringVar()
    ttk.Entry(parent, textvariable=password_var, show="*", width=28) \
        .grid(row=2, column=1, pady=6)

    ttk.Label(parent, text="Confirm:").grid(row=3, column=0, sticky="w", pady=6)
    confirm_var = tk.StringVar()
    ttk.Entry(parent, textvariable=confirm_var, show="*", width=28) \
        .grid(row=3, column=1, pady=6)

    error_label = ttk.Label(parent, text="", foreground="red", wraplength=300)
    error_label.grid(row=4, column=0, columnspan=2, pady=(8, 0))

    def do_signup():
        if password_var.get() != confirm_var.get():
            error_label.config(text="Passwords do not match.")
            return
        try:
            user_id = auth.signup(conn, username_var.get(), password_var.get())
            messagebox.showinfo(
                "Welcome",
                f"Account created. Welcome, {username_var.get().strip()}!",
                parent=win,
            )
            win.destroy()
            on_success(user_id, username_var.get().strip())
        except auth.AuthError as e:
            error_label.config(text=str(e))

    ttk.Button(parent, text="Sign Up", command=do_signup) \
        .grid(row=5, column=0, columnspan=2, pady=20)
