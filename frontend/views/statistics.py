"""
views/statistics.py - The Statistics page: four coloured info boxes built from the student list.
"""

import streamlit as st

import api_client
from api_client import ApiError
from helpers import normalize_students
from ui import info_box, page_heading


def render():
    page_heading("Statistics", "Overview", ["Dashboard", "Statistics"])

    try:
        students = normalize_students(api_client.get_all_students())
    except ApiError as error:
        st.error(error.message)
        return

    marks = [s["marks"] for s in students if s.get("marks") is not None]
    average = round(sum(marks) / len(marks), 1) if marks else 0
    courses = {s["course"] for s in students if s.get("course")}

    boxes = [
        ("👥", "#00c0ef", len(students), "Total Students"),
        ("📈", "#00a65a", average, "Average Marks"),
        ("📚", "#f39c12", len(courses), "Courses in Use"),
        ("🏆", "#dd4b39", max(marks) if marks else 0, "Highest Marks"),
    ]
    cols = st.columns(4)
    for col, (icon, color, number, label) in zip(cols, boxes):
        col.markdown(info_box(icon, color, number, label), unsafe_allow_html=True)
