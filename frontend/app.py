"""
app.py - Entry point of the Student Management frontend.

Run it with:   streamlit run app.py      (from inside the frontend folder)

This file sets up the page, the green top bar, the sidebar menu and the page routing.
Each page lives in views/ and gets its data from the FastAPI backend through api_client.py.
"""

import streamlit as st

import api_client
from config import ADMIN_NAME, APP_TITLE, BACKEND_URL, MENU_ITEMS
from ui import inject_css, topbar
from views import statistics, student

# Must be the first Streamlit command in the script
st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()
topbar(APP_TITLE, ADMIN_NAME)

with st.sidebar:
    page = st.radio("Menu", MENU_ITEMS, label_visibility="collapsed", key="menu")

    # Health check: is the FastAPI server answering at GET /?
    online, status_message = api_client.check_backend()
    st.caption(("Backend online" if online else "Backend offline") + f" · {BACKEND_URL}")
    if not online:
        st.error(status_message)

# ---------- Page routing ----------
if page == "Statistics":
    statistics.render()
elif page == "Student":
    student.render()
