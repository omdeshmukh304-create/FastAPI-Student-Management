"""
ui.py - Visual theme (CSS) and small reusable HTML pieces.

The look follows the Student Management reference design:
green top bar, dark left sidebar, light grey content area, boxes with a blue top border.

Note: every HTML string is written on ONE line. Streamlit's markdown treats lines
indented by 4 spaces as code blocks, which would print the HTML as plain text.
User-provided text is passed through html.escape() so it can't break the layout.
"""

import html

import streamlit as st

APP_CSS = """
<style>
:root {
    --green: #00a65a;
    --green-dark: #008d4c;
    --sidebar: #222d32;
    --sidebar-active: #1e282c;
    --nav-text: #b8c7ce;
    --page-bg: #ecf0f5;
    --blue: #3c8dbc;
    --orange: #f39c12;
    --text: #333333;
    --muted: #777777;
}

/* ---------- Hide Streamlit's own chrome ---------- */
header[data-testid="stHeader"], #MainMenu, footer, .stDeployButton,
[data-testid="stSidebarCollapseButton"], [data-testid="collapsedControl"] { display: none !important; }
.stApp { background: var(--page-bg); }
.block-container { padding: 72px 28px 40px 28px !important; max-width: none !important; }
html, body, [class*="st-"] { font-family: "Source Sans Pro", "Segoe UI", Arial, sans-serif; }

/* ---------- Green top bar ---------- */
.topbar {
    position: fixed; top: 0; left: 0; right: 0; height: 50px; z-index: 999999;
    background: var(--green); display: flex; align-items: center;
    box-shadow: 0 1px 3px rgba(0, 0, 0, .15);
}
.topbar .brand {
    width: 230px; height: 50px; background: var(--green-dark); color: #ffffff;
    display: flex; align-items: center; justify-content: center;
    font-size: 19px; letter-spacing: .2px;
}
.topbar .brand b { font-weight: 700; margin-left: 4px; }
.topbar .user {
    margin-left: auto; padding-right: 18px; color: #ffffff; font-size: 14px;
    display: flex; align-items: center; gap: 8px;
}
.topbar .avatar {
    width: 26px; height: 26px; border-radius: 50%; background: #ffffff; color: var(--green);
    display: inline-flex; align-items: center; justify-content: center; font-weight: 700; font-size: 13px;
}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] { background: var(--sidebar) !important; width: 230px !important; min-width: 230px !important; }
[data-testid="stSidebar"] > div:first-child { width: 230px !important; }
[data-testid="stSidebarUserContent"] { padding: 60px 0 0 0 !important; }
.sidebar-section {
    color: #4b646f; font-size: 12px; padding: 10px 15px 6px 15px; text-transform: none;
}
/* Menu items: each one is a stRadioOption label. The round radio circle is hidden. */
[data-testid="stSidebar"] [data-testid="stRadioOption"] {
    width: 100%; margin: 0 !important; padding: 11px 15px !important;
    border-left: 3px solid transparent; cursor: pointer;
}
[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover { background: var(--sidebar-active); }
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:not(:has(p)) { display: none !important; }
[data-testid="stSidebar"] [data-testid="stRadioOption"] p {
    color: var(--nav-text) !important; font-size: 14px !important; font-weight: 400 !important; margin: 0 !important;
}
[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) {
    background: var(--sidebar-active); border-left-color: var(--green);
}
[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) p { color: #ffffff !important; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] a { color: var(--nav-text) !important; font-size: 12px !important; }
[data-testid="stSidebar"] [data-testid="stAlert"] p { color: #5a1a1a !important; }

/* ---------- Page heading and breadcrumb ---------- */
.page-head { display: flex; align-items: baseline; justify-content: space-between; margin: 0 0 14px 0; }
.page-head h2 { font-size: 24px; font-weight: 500; color: var(--text); margin: 0; }
.page-head h2 small { font-size: 14px; color: var(--muted); margin-left: 6px; }
.crumbs { font-size: 13px; color: var(--muted); }
.crumbs a { color: var(--muted); text-decoration: none; }

/* ---------- Boxes (white cards with a blue top border) ---------- */
.box-title {
    font-size: 18px; color: #444444; padding: 12px 15px; border-bottom: 1px solid #f4f4f4;
    margin: -16px -16px 14px -16px;
}
[class*="st-key-box_"] {
    background: #ffffff !important; border-top: 3px solid var(--blue) !important;
    border-radius: 3px !important; box-shadow: 0 1px 1px rgba(0, 0, 0, .1);
}
[class*="st-key-box_"] > div { padding-top: 6px; }

/* ---------- Form controls ---------- */
label p { font-size: 14px !important; color: #444444 !important; font-weight: 600 !important; }
.stTextInput input, .stTextArea textarea, .stNumberInput input, .stDateInput input {
    border-radius: 3px !important; font-size: 14px !important;
}
div[data-baseweb="select"] > div { border-radius: 3px !important; font-size: 14px !important; }

/* Buttons */
.stButton > button, .stFormSubmitButton > button { border-radius: 3px; font-size: 14px; font-weight: 600; }
.stFormSubmitButton > button[kind="primary"], .stButton > button[kind="primary"] {
    background: var(--blue) !important; border: 1px solid var(--blue) !important; color: #ffffff !important;
}
.stFormSubmitButton > button[kind="secondary"], .stButton > button[kind="secondary"] {
    background: #ffffff; color: #444444;
}
/* "Update" buttons in the student table are orange, like the reference design */
[class*="st-key-upd_"] button {
    background: var(--orange) !important; border: 1px solid var(--orange) !important;
    color: #ffffff !important; padding: 2px 10px !important; min-height: 28px !important;
    font-size: 12px !important; font-weight: 600 !important; border-radius: 3px !important;
}
[class*="st-key-upd_"] button p { color: #ffffff !important; font-size: 12px !important; }

/* ---------- Student table ---------- */
.tbl-head {
    font-weight: 700; font-size: 13px; color: #333333; padding: 8px 4px;
    border-bottom: 2px solid #f4f4f4; line-height: 1.25;
}
.tbl-cell { font-size: 13px; color: #444444; padding: 8px 4px; line-height: 1.35; word-break: break-word; }
.tbl-row { border-bottom: 1px solid #f4f4f4; align-items: center; }
[class*="st-key-box_table"] div[data-testid="stHorizontalBlock"] { border-bottom: 1px solid #f4f4f4; padding: 2px 0; }
.tbl-label { font-size: 14px; color: #444444; padding-top: 6px; }
.tbl-empty { color: var(--muted); padding: 18px 4px; font-size: 14px; }
.tbl-footer { font-size: 13px; color: var(--muted); padding-top: 10px; }

/* ---------- Statistics info boxes ---------- */
.info-box {
    display: flex; background: #ffffff; border-radius: 3px; min-height: 90px;
    box-shadow: 0 1px 1px rgba(0, 0, 0, .1); margin-bottom: 15px; overflow: hidden;
}
.info-box .icon {
    width: 90px; display: flex; align-items: center; justify-content: center;
    color: #ffffff; font-size: 32px;
}
.info-box .body { padding: 10px 15px; }
.info-box .num { font-size: 24px; font-weight: 700; color: #333333; line-height: 1.2; }
.info-box .lbl { font-size: 13px; color: var(--muted); text-transform: uppercase; }

/* ---------- Notices ---------- */
.notice-box {
    background: #ffffff; border-top: 3px solid var(--blue); border-radius: 3px; padding: 30px;
    box-shadow: 0 1px 1px rgba(0, 0, 0, .1); color: var(--muted); font-size: 15px;
}
</style>
"""


def inject_css():
    """Add the theme to the page. Call once per run from app.py."""
    st.markdown(APP_CSS, unsafe_allow_html=True)


def topbar(title, user_name):
    """The green bar across the top of the page."""
    initial = html.escape(user_name[:1].upper()) if user_name else "?"
    st.markdown(
        f'<div class="topbar"><div class="brand">{html.escape(title)}</div>'
        f'<div class="user"><span class="avatar">{initial}</span>{html.escape(user_name)}</div></div>',
        unsafe_allow_html=True,
    )


def page_heading(title, subtitle, crumbs):
    """Big page title on the left, small breadcrumb on the right."""
    crumb_html = " &gt; ".join(html.escape(c) for c in crumbs)
    st.markdown(
        f'<div class="page-head"><h2>{html.escape(title)}<small>{html.escape(subtitle)}</small></h2>'
        f'<div class="crumbs">&#8962; {crumb_html}</div></div>',
        unsafe_allow_html=True,
    )


def box_title(text):
    """Heading inside a white box."""
    return f'<div class="box-title">{html.escape(text)}</div>'


def info_box(icon, color, number, label):
    """Coloured statistic tile, like the AdminLTE info boxes in the reference design."""
    return (
        f'<div class="info-box"><div class="icon" style="background:{color}">{icon}</div>'
        f'<div class="body"><div class="num">{html.escape(str(number))}</div>'
        f'<div class="lbl">{html.escape(str(label))}</div></div></div>'
    )
