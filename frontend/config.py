"""
config.py - Settings for the Student Management frontend.

Change BACKEND_URL only if your FastAPI server runs on a different address or port.
You can also set an environment variable named BACKEND_URL instead of editing this file.
"""

import os

# Address of your FastAPI backend (uvicorn main:app --reload)
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")

# Seconds to wait for the backend before we show a friendly error
REQUEST_TIMEOUT = 10

APP_TITLE = "Student Management"
ADMIN_NAME = "Admin"

# Sidebar menu. Each entry is a page in views/.
MENU_ITEMS = ["Statistics", "Student"]

# Courses offered in the form. The first entry means "nothing selected".
NO_COURSE = "Select Course"
COURSE_OPTIONS = [
    NO_COURSE,
    "Information Technology",
    "Python",
    "Data Science",
    "Artificial Intelligence",
    "Machine Learning",
    "Web Development",
    "Cyber Security",
    "Cloud Computing",
]

# How many rows the student table shows per page
ENTRY_OPTIONS = [10, 25, 50]
