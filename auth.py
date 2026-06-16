"""Authentication helpers: salted SHA-256 password hashing, signup, login.

Salts and hashes are stored as hex strings to keep them text-friendly in SQLite.
SHA-256 is fast — for a course project this is fine; in production you would use
something deliberately slow like bcrypt or Argon2.
"""
import hashlib
import secrets


def make_salt():
    """Return a 16-byte cryptographically random salt as a hex string (32 chars)."""
    return secrets.token_hex(16)


def hash_password(password, salt):
    """Return SHA-256 hex digest of (salt + password)."""
    h = hashlib.sha256()
    h.update(salt.encode("utf-8"))
    h.update(password.encode("utf-8"))
    return h.hexdigest()


import db


class AuthError(Exception):
    """Raised on signup or login failure."""
    pass


def signup(conn, username, password):
    """Register a new user, create their default collection, copy starter recipes.

    Returns the new user's id.
    Raises AuthError on validation failure or duplicate username.
    """
    if not username or not username.strip():
        raise AuthError("Username cannot be empty.")
    if not password or not password.strip():
        raise AuthError("Password cannot be empty.")

    username = username.strip()

    if db.get_user_by_username(conn, username) is not None:
        raise AuthError(f"Username '{username}' is already taken.")

    salt = make_salt()
    pw_hash = hash_password(password, salt)
    user_id = db.create_user(conn, username, pw_hash, salt)
    db.create_default_collection(conn, user_id)
    db.clone_starter_recipes_for_user(conn, user_id)
    return user_id


def login(conn, username, password):
    """Verify credentials and return the user id, or raise AuthError."""
    if not username or not password:
        raise AuthError("Username and password are required.")

    row = db.get_user_by_username(conn, username.strip())
    if row is None:
        raise AuthError("Invalid username or password.")

    expected = row["password_hash"]
    actual = hash_password(password, row["password_salt"])
    if actual != expected:
        raise AuthError("Invalid username or password.")
    return row["id"]
