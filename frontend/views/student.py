"""
views/student.py - The Student page.

Left box:  New Student form (POST /create), or Update Student (PUT /update/{id}) and Delete (DELETE /delete/{id}).
Right box: All Students table with search, "Show N entries", paging and an Update button per row.
"""

import html
import math

import streamlit as st

import api_client
from api_client import ApiError
from config import COURSE_OPTIONS, ENTRY_OPTIONS, NO_COURSE
from helpers import EMAIL_PATTERN, ID_PATTERN, NAME_PATTERN, grade_for, join_name, normalize_students, split_name
from ui import box_title, page_heading

# Table columns: header text and width ratio (the last column holds the buttons)
TABLE_HEADERS = ["Student ID", "Full Name", "Age", "Course", "Marks", "Email", "Actions"]
TABLE_WIDTHS = [1.1, 1.5, 0.6, 1.6, 0.7, 1.9, 0.9]

# Form fields (widget keys) and the empty value each one starts with
FORM_DEFAULTS = {
    "f_id": "",
    "f_first": "",
    "f_last": "",
    "f_age": None,
    "f_course": NO_COURSE,
    "f_marks": None,
    "f_email": "",
}


def _reset_form():
    """Empty the form and leave edit mode. Used by Clear and after a save or delete."""
    st.session_state["editing_id"] = None
    st.session_state["f_confirm_delete"] = False
    for key, value in FORM_DEFAULTS.items():
        st.session_state[key] = value


def _load_into_form(student):
    """Fill the form with one student's values (called by the Update button)."""
    first, last = split_name(student.get("name"))
    st.session_state["editing_id"] = student["id"]
    st.session_state["f_confirm_delete"] = False
    st.session_state["f_id"] = student["id"]
    st.session_state["f_first"] = first
    st.session_state["f_last"] = last
    st.session_state["f_age"] = student.get("age")
    st.session_state["f_course"] = student.get("course") or NO_COURSE
    st.session_state["f_marks"] = student.get("marks")
    st.session_state["f_email"] = student.get("email") or ""


def _reset_page():
    st.session_state["stu_page"] = 1


def _change_page(step):
    st.session_state["stu_page"] = st.session_state.get("stu_page", 1) + step


def _finish(message):
    """Show a message and clear the form on the next run (widgets can't change after they are drawn)."""
    st.session_state["flash"] = message
    st.session_state["pending_reset"] = True
    st.rerun()


def _save(editing_id):
    """Check the form, then create or update the student. Problems are shown next to the form."""
    student_id = editing_id or st.session_state["f_id"].strip()
    name = join_name(st.session_state["f_first"], st.session_state["f_last"])
    email = st.session_state["f_email"].strip()
    age = st.session_state["f_age"]
    course = st.session_state["f_course"]
    marks = st.session_state["f_marks"]

    # The same rules as the backend (main.py), so most mistakes are caught before sending
    problems = []
    if not editing_id and not ID_PATTERN.match(student_id):
        problems.append("Student ID: use letters, numbers, _ or - (up to 20 characters).")
    if not NAME_PATTERN.match(name):
        problems.append("Name: first and last name together must be 2 to 50 letters and spaces.")
    if age is None or not 1 <= int(age) <= 99:
        problems.append("Age: enter a number from 1 to 99.")
    if course == NO_COURSE:
        problems.append("Course: choose a course.")
    if marks is None or not 0 <= int(marks) <= 100:
        problems.append("Marks: enter a number from 0 to 100.")
    if not EMAIL_PATTERN.match(email):
        problems.append("Email: enter a valid email address.")
    for problem in problems:
        st.error(problem)
    if problems:
        return

    payload = {
        "id": student_id,
        "name": name,
        "age": int(age),
        "course": course,
        "marks": int(marks),
        "email": email,
    }

    try:
        if editing_id:
            changes = {key: value for key, value in payload.items() if key != "id"}
            api_client.update_student(editing_id, changes)
            _finish(f"Student {editing_id} updated.")
        else:
            api_client.create_student(payload)
            _finish(f"Student {student_id} created.")
    except ApiError as error:
        st.error(error.message)


def _delete(editing_id):
    try:
        api_client.delete_student(editing_id)
    except ApiError as error:
        st.error(error.message)
        return
    _finish(f"Student {editing_id} deleted.")


def _render_form():
    editing_id = st.session_state["editing_id"]
    save_clicked = delete_clicked = False

    with st.container(key="box_form"):
        st.markdown(box_title("Update Student" if editing_id else "New Student"), unsafe_allow_html=True)

        flash = st.session_state.pop("flash", None)
        if flash:
            st.success(flash)

        st.text_input(
            "Student ID", key="f_id", placeholder="Enter Student ID No", disabled=bool(editing_id)
        )
        st.text_input("First Name", key="f_first", placeholder="Enter Student First Name")
        st.text_input("Last Name", key="f_last", placeholder="Enter Student Last Name")
        st.number_input("Age", key="f_age", min_value=1, max_value=99, step=1, placeholder="Enter age")

        # A course saved earlier may not be in the list, so add it to keep the value
        course_options = list(COURSE_OPTIONS)
        if st.session_state["f_course"] not in course_options:
            course_options.append(st.session_state["f_course"])
        st.selectbox("Course", course_options, key="f_course")

        st.number_input("Marks", key="f_marks", min_value=0, max_value=100, step=1, placeholder="Enter marks")
        st.text_input("Email", key="f_email", placeholder="Enter Student email")

        save_col, clear_col = st.columns(2)
        with save_col:
            save_clicked = st.button(
                "Update Student" if editing_id else "Save Student",
                type="primary", width="stretch", key="btn_save",
            )
        with clear_col:
            st.button("Clear", width="stretch", key="btn_clear", on_click=_reset_form)

        # Delete is only offered when a student is loaded into the form
        if editing_id:
            st.checkbox("I want to delete this student", key="f_confirm_delete")
            delete_clicked = st.button(
                "Delete Student", width="stretch", key="btn_delete",
                disabled=not st.session_state["f_confirm_delete"],
            )

    if save_clicked:
        _save(editing_id)
    if delete_clicked:
        _delete(editing_id)


def _render_table(students):
    with st.container(key="box_table"):
        st.markdown(box_title("All Students"), unsafe_allow_html=True)

        # Top row: "Show [10] entries" on the left, "Search:" on the right
        show_col, _, search_col = st.columns([1.6, 2.2, 2.2], vertical_alignment="center")
        with show_col:
            label_col, entries_col = st.columns([0.8, 1.4], vertical_alignment="center")
            with label_col:
                st.markdown('<div class="tbl-label">Show</div>', unsafe_allow_html=True)
            with entries_col:
                st.selectbox(
                    "Entries", ENTRY_OPTIONS, key="stu_entries", on_change=_reset_page,
                    label_visibility="collapsed",
                )
        with search_col:
            search_label_col, search_box_col = st.columns([0.8, 2], vertical_alignment="center")
            with search_label_col:
                st.markdown('<div class="tbl-label">Search:</div>', unsafe_allow_html=True)
            with search_box_col:
                st.text_input(
                    "Search", key="stu_search", on_change=_reset_page, label_visibility="collapsed"
                )

        # Filter (search looks at every visible column), then sort by Student ID
        query = st.session_state["stu_search"].strip().lower()
        rows = []
        for s in students:
            searchable = " ".join(str(s.get(k) or "") for k in ("id", "name", "course", "email")).lower()
            if not query or query in searchable:
                rows.append(s)
        rows.sort(key=lambda s: s["id"])

        # Pages of rows
        per_page = st.session_state["stu_entries"]
        total_pages = max(1, math.ceil(len(rows) / per_page))
        page = min(max(1, st.session_state.get("stu_page", 1)), total_pages)
        st.session_state["stu_page"] = page
        start = (page - 1) * per_page
        visible = rows[start:start + per_page]

        # Table header
        head_cols = st.columns(TABLE_WIDTHS, vertical_alignment="center")
        for col, title in zip(head_cols, TABLE_HEADERS):
            col.markdown(f'<div class="tbl-head">{html.escape(title)}</div>', unsafe_allow_html=True)

        if not visible:
            st.markdown('<div class="tbl-empty">No students to show.</div>', unsafe_allow_html=True)

        # One row per student, with an Update button
        for s in visible:
            cols = st.columns(TABLE_WIDTHS, vertical_alignment="center")
            cells = [
                s["id"],
                s.get("name") or "-",
                s.get("age", "-"),
                s.get("course") or "-",
                s.get("marks", "-"),
                s.get("email") or "-",
            ]
            for col, value in zip(cols, cells):
                col.markdown(f'<div class="tbl-cell">{html.escape(str(value))}</div>', unsafe_allow_html=True)
            cols[-1].button("Update", key=f"upd_{s['id']}", on_click=_load_into_form, args=(s,))

        # Footer: "Showing x to y of z entries" and Previous / Next
        first_shown = start + 1 if visible else 0
        last_shown = start + len(visible)
        foot_text, foot_prev, foot_next = st.columns([3, 0.7, 0.7], vertical_alignment="center")
        with foot_text:
            st.markdown(
                f'<div class="tbl-footer">Showing {first_shown} to {last_shown} of {len(rows)} entries</div>',
                unsafe_allow_html=True,
            )
        with foot_prev:
            st.button("Previous", key="stu_prev", disabled=page <= 1,
                      on_click=_change_page, args=(-1,), width="stretch")
        with foot_next:
            st.button("Next", key="stu_next", disabled=page >= total_pages,
                      on_click=_change_page, args=(1,), width="stretch")


def render():
    page_heading("Student", "Student Details", ["Student", "Details"])

    # Set defaults the first time this page runs
    for key, value in FORM_DEFAULTS.items():
        st.session_state.setdefault(key, value)
    st.session_state.setdefault("editing_id", None)
    st.session_state.setdefault("f_confirm_delete", False)
    st.session_state.setdefault("stu_page", 1)
    st.session_state.setdefault("stu_entries", ENTRY_OPTIONS[0])
    st.session_state.setdefault("stu_search", "")

    # A save or delete finished on the last run: clear the form before any widget is drawn
    if st.session_state.pop("pending_reset", False):
        _reset_form()

    try:
        students = normalize_students(api_client.get_all_students())
    except ApiError as error:
        st.error(error.message)
        students = None

    left, right = st.columns([1, 2.4], gap="medium")
    with left:
        _render_form()
    with right:
        if students is None:
            st.info("The student list is not available until the backend is running.")
        else:
            _render_table(students)
