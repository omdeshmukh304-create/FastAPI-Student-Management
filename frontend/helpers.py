"""
helpers.py - Small pure functions shared by all pages. No API calls here.
"""

import re

# The same rules as the backend (main.py), so the form can warn before sending
ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,20}$")
NAME_PATTERN = re.compile(r"^[A-Za-z ]{2,50}$")
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def grade_for(marks):
    """Letter grade for a mark out of 100. Same rules as Student.grade in main.py."""
    if marks >= 90:
        return "A+"
    if marks >= 80:
        return "A"
    if marks >= 70:
        return "B"
    if marks >= 60:
        return "C"
    return "F"


def normalize_students(raw):
    """
    The backend returns the students as a dict keyed by ID:
      {"S001": {...}, "S002": {...}}
    This converts it into a list where every dict has an "id" key.
    """
    if isinstance(raw, dict):
        return [{**info, "id": student_id} for student_id, info in raw.items()]
    return [dict(item) for item in raw]


def split_name(full_name):
    """'Kasun Chamara Perera' -> ('Kasun', 'Chamara Perera'). The first word is the first name."""
    parts = (full_name or "").strip().split(" ", 1)
    first = parts[0]
    last = parts[1] if len(parts) > 1 else ""
    return first, last


def join_name(first, last):
    """('Kasun', 'Chamara') -> 'Kasun Chamara'. Extra spaces are removed."""
    return " ".join(f"{first or ''} {last or ''}".split())
