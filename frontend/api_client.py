"""
api_client.py - The ONLY file that talks to the FastAPI backend.

Every page calls these functions. Streamlit never reads students.json directly,
so all data really comes from your FastAPI endpoints over HTTP.

Endpoints used (defined in ../main.py):
    GET    /                       -> health check
    GET    /students               -> all students (dict keyed by ID)
    GET    /student/{student_id}   -> one student
    GET    /filter?course=...      -> students of one course (dict keyed by ID)
    GET    /sort?sort_by=&order=   -> sorted list of students
    GET    /paginate?page=&limit=  -> one page of students
    POST   /create                 -> create a student
    PUT    /update/{student_id}    -> update some fields of a student
    DELETE /delete/{student_id}    -> delete a student
"""

from urllib.parse import quote

import requests
import streamlit as st

from config import BACKEND_URL, REQUEST_TIMEOUT


class ApiError(Exception):
    """Raised when the backend is unreachable or returns an error. The message is safe to show users."""

    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _extract_error_message(response):
    """Turn a FastAPI error response into one readable sentence."""
    try:
        body = response.json()
    except ValueError:
        return f"Backend error (HTTP {response.status_code})."

    detail = body.get("detail", body) if isinstance(body, dict) else body

    # 422 errors (bad input) come back as a list of problems
    if isinstance(detail, list):
        parts = []
        for item in detail:
            if isinstance(item, dict):
                # loc looks like ["body", "marks"] -> we show "marks"
                field = [str(p) for p in item.get("loc", []) if p not in ("body", "query", "path")]
                msg = item.get("msg", "Invalid value")
                parts.append(f"{'.'.join(field)}: {msg}" if field else msg)
            else:
                parts.append(str(item))
        return " | ".join(parts)

    return str(detail)


def _request(method, path, **kwargs):
    """Send one HTTP request to the backend and return the decoded JSON."""
    url = f"{BACKEND_URL}{path}"
    try:
        response = requests.request(method, url, timeout=REQUEST_TIMEOUT, **kwargs)
    except requests.ConnectionError:
        raise ApiError(
            f"Cannot reach the FastAPI backend at {BACKEND_URL}. "
            "Start it with: uvicorn main:app --reload"
        )
    except requests.Timeout:
        raise ApiError("The backend took too long to respond. Try again.")
    except requests.RequestException as error:
        raise ApiError(f"Request failed: {error}")

    if response.status_code >= 400:
        raise ApiError(_extract_error_message(response), response.status_code)

    try:
        return response.json()
    except ValueError:
        raise ApiError("The backend sent a response that is not JSON.")


def clear_cache():
    """Forget cached reads. Call this after every create, update or delete so the screens refresh."""
    st.cache_data.clear()


def check_backend():
    """Return (True, message) if the backend answers, otherwise (False, reason). Never raises."""
    try:
        _request("GET", "/")
        return True, "Backend online"
    except ApiError as error:
        return False, error.message


# ---------- READ (cached for 10 seconds to keep the app fast) ----------

@st.cache_data(ttl=10, show_spinner=False)
def get_all_students():
    """GET /students -> {"S001": {...}, "S002": {...}}"""
    return _request("GET", "/students")


@st.cache_data(ttl=10, show_spinner=False)
def get_student(student_id):
    """GET /student/{student_id} -> one student dict"""
    return _request("GET", f"/student/{quote(student_id, safe='')}")


@st.cache_data(ttl=10, show_spinner=False)
def filter_students(course):
    """GET /filter?course=... -> {"S002": {...}} for that course only"""
    return _request("GET", "/filter", params={"course": course})


@st.cache_data(ttl=10, show_spinner=False)
def sort_students(sort_by, order):
    """GET /sort?sort_by=...&order=... -> sorted list of students (each has an 'id')"""
    return _request("GET", "/sort", params={"sort_by": sort_by, "order": order})


@st.cache_data(ttl=10, show_spinner=False)
def paginate_students(page, limit):
    """GET /paginate?page=...&limit=... -> {"page", "limit", "total_students", "students": [...]}"""
    return _request("GET", "/paginate", params={"page": page, "limit": limit})


# ---------- WRITE (never cached) ----------

def create_student(payload):
    """POST /create -> {"message": ..., "student": {...}}"""
    result = _request("POST", "/create", json=payload)
    clear_cache()
    return result


def update_student(student_id, changes):
    """PUT /update/{student_id} -> {"message": ..., "student": {...}}. Only send the fields that changed."""
    result = _request("PUT", f"/update/{quote(student_id, safe='')}", json=changes)
    clear_cache()
    return result


def delete_student(student_id):
    """DELETE /delete/{student_id} -> {"message": ...}"""
    result = _request("DELETE", f"/delete/{quote(student_id, safe='')}")
    clear_cache()
    return result
