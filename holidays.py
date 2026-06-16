"""Holiday-related helper functions.

Reads the seeded `holidays` table and provides convenience lookups for the
home page and the calendar.
"""
import datetime as dt


def days_until(today, target_iso):
    """Whole days from `today` (date) to `target_iso` (YYYY-MM-DD string)."""
    target = dt.date.fromisoformat(target_iso)
    return (target - today).days


def get_holiday_for_date(conn, date_iso):
    """Return the holiday row matching this exact date, or None."""
    return conn.execute(
        "SELECT id, name, holiday_date, suggested_tag "
        "FROM holidays WHERE holiday_date = ?",
        (date_iso,),
    ).fetchone()


def list_upcoming_holidays(conn, today, limit=5):
    """Return the next `limit` holidays on or after today, ordered by date."""
    rows = conn.execute(
        "SELECT id, name, holiday_date, suggested_tag "
        "FROM holidays "
        "WHERE holiday_date >= ? "
        "ORDER BY holiday_date "
        "LIMIT ?",
        (today.isoformat(), limit),
    ).fetchall()
    return [dict(row) for row in rows]
