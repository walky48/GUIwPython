"""Module-level state for the currently logged-in user.

Functional style — no class. UI modules call set_current_user() after a
successful login and clear_current_user() on logout.
"""

_current_user_id = None


def set_current_user(user_id):
    global _current_user_id
    _current_user_id = user_id


def get_current_user_id():
    return _current_user_id


def is_logged_in():
    return _current_user_id is not None


def clear_current_user():
    global _current_user_id
    _current_user_id = None
