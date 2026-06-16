"""Recipe Manager entry point.

Sets up the DB, then opens the login window. After login, opens the main
window. After logout, returns to the login window.
"""
import tkinter as tk

import db
import login_view
import main_window
import seed_data
import session

_root = None
_conn = None


def _on_login_success(user_id, username):
    session.set_current_user(user_id)
    main_window.open_main_window(_root, _conn, username, _on_logout)


def _on_logout():
    session.clear_current_user()
    login_view.open_login_window(_root, _conn, _on_login_success)


def main():
    global _root, _conn

    _conn = db.connect()
    db.init_schema(_conn)
    seed_data.seed_if_empty(_conn)

    _root = tk.Tk()
    _root.withdraw()

    login_view.open_login_window(_root, _conn, _on_login_success)

    _root.mainloop()


if __name__ == "__main__":
    main()
