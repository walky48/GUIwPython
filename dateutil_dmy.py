"""Helpers to bridge between ISO YYYY-MM-DD storage and DD-MM-YYYY display.

Storage stays ISO so range queries and sort orders work correctly. The UI
calls these at the boundary.
"""
import datetime as dt


def format_date_dmy(iso):
    """Convert ISO 'YYYY-MM-DD' (str) to display 'DD-MM-YYYY' (str)."""
    return dt.date.fromisoformat(iso).strftime("%d-%m-%Y")


def parse_date_dmy(s):
    """Convert display 'DD-MM-YYYY' (str) to ISO 'YYYY-MM-DD' (str). Raises ValueError."""
    return dt.datetime.strptime(s.strip(), "%d-%m-%Y").date().isoformat()


def today_dmy():
    return dt.date.today().strftime("%d-%m-%Y")
