import streamlit as st


def apply_professional_theme():

    st.markdown("""
<style>

/* ==========================================================
   SMARTREGION COLOR SYSTEM
   ========================================================== */

:root {
    --sr-navy: #123047;
    --sr-navy-light: #183f5b;
    --sr-blue: #1976d2;
    --sr-blue-soft: #eaf4ff;
    --sr-teal: #009688;
    --sr-green: #22a06b;
    --sr-bg: #f4f8fb;
    --sr-card: #ffffff;
    --sr-border: #dbe5ec;
    --sr-text: #172b3a;
    --sr-muted: #607789;
}


/* ==========================================================
   PAGE
   ========================================================== */

.stApp {
    background: #f4f8fb;
}

.block-container {
    max-width: 1450px;
    padding-top: 4.5rem;
    padding-bottom: 4rem;
}


/* ==========================================================
   TYPOGRAPHY
   ========================================================== */

h1, h2, h3 {
    color: #172b3a !important;
}

h1 {
    font-weight: 760 !important;
    letter-spacing: -0.035em !important;
}

h2 {
    font-weight: 720 !important;
    letter-spacing: -0.025em !important;
}

h3 {
    font-weight: 680 !important;
}


/* ==========================================================
   SIDEBAR
   ========================================================== */

section[data-testid="stSidebar"] {
    background:
        linear-gradient(
            180deg,
            #123047 0%,
            #163b54 55%,
            #102a3d 100%
        ) !important;

    border-right: none !important;
}

section[data-testid="stSidebar"] > div {
    padding-top: 1rem;
}

section[data-testid="stSidebar"] * {
    color: #f8fbfd;
}


/* Sidebar captions */

section[data-testid="stSidebar"]
[data-testid="stCaptionContainer"] {
    color: #b9cfdd !important;
}


/* Navigation radio */

section[data-testid="stSidebar"]
div[role="radiogroup"] {
    gap: 0.20rem;
}

section[data-testid="stSidebar"]
div[role="radiogroup"] label {

    border-radius: 9px;
    padding: 0.55rem 0.65rem;
    transition: all 0.15s ease;
}


/* Navigation hover */

section[data-testid="stSidebar"]
div[role="radiogroup"] label:hover {

    background: rgba(
        255,255,255,0.10
    );
}


/* Radio circle */

section[data-testid="stSidebar"]
div[role="radiogroup"]
[data-testid="stMarkdownContainer"] p {

    font-weight: 560;
}


/* Sidebar separator */

section[data-testid="stSidebar"] hr {
    border-color:
        rgba(255,255,255,0.13);
}


/* Sidebar button */

section[data-testid="stSidebar"]
button {

    background:
        rgba(255,255,255,0.08)
        !important;

    border:
        1px solid
        rgba(255,255,255,0.25)
        !important;

    color: white !important;

    border-radius: 9px !important;
}

section[data-testid="stSidebar"]
button:hover {

    background:
        rgba(255,255,255,0.15)
        !important;

    border-color:
        rgba(255,255,255,0.45)
        !important;
}


/* ==========================================================
   METRICS
   ========================================================== */

div[data-testid="stMetric"] {

    background: white;

    border:
        1px solid #dbe5ec;

    border-radius: 14px;

    padding:
        1.1rem 1.25rem;

    box-shadow:
        0 4px 16px
        rgba(18,48,71,0.045);
}

div[data-testid="stMetricLabel"] {
    color: #607789;
    font-weight: 650;
}

div[data-testid="stMetricValue"] {
    color: #123047;
    font-weight: 760;
}


/* ==========================================================
   FORMS
   ========================================================== */

div[data-testid="stForm"] {

    background: white;

    border:
        1px solid #dbe5ec;

    border-radius: 14px;

    padding: 1.25rem;

    box-shadow:
        0 4px 18px
        rgba(18,48,71,0.035);
}


/* ==========================================================
   INPUTS
   ========================================================== */

div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div {

    background: #ffffff;

    border-color:
        #d5e1e8;
}


/* ==========================================================
   DATA TABLE
   ========================================================== */

div[data-testid="stDataFrame"] {

    border:
        1px solid #dbe5ec;

    border-radius: 12px;

    overflow: hidden;

    background: white;
}


/* ==========================================================
   EXPANDERS
   ========================================================== */

div[data-testid="stExpander"] {

    background: white;

    border:
        1px solid #dbe5ec !important;

    border-radius:
        10px !important;

    box-shadow:
        0 2px 8px
        rgba(18,48,71,0.025);
}


/* ==========================================================
   BUTTONS
   ========================================================== */

.stButton > button,
.stFormSubmitButton > button {

    border-radius: 9px;

    min-height: 2.7rem;

    font-weight: 650;
}


/* Primary buttons */

button[kind="primary"] {

    background: #1976d2 !important;

    border-color:
        #1976d2 !important;

    color: white !important;
}


/* ==========================================================
   ALERTS
   ========================================================== */

div[data-testid="stAlert"] {
    border-radius: 10px;
}


/* ==========================================================
   HIDE STREAMLIT CHROME
   ========================================================== */

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}


/* Hide decorative selection markers */
section[data-testid="stSidebar"]
div[role="radiogroup"]
label:has(input:checked)::after {
    display: none !important;
}

section[data-testid="stSidebar"]
label[data-baseweb="radio"] > div:first-child {
    display: none !important;
}

/* Consistent readable header */
header[data-testid="stHeader"] {
    background: #f4f8fb !important;
}

</style>
""", unsafe_allow_html=True)


def app_header(
    app_name="SmartRegion Logistics",
    subtitle=(
        "AAS-based logistics resource discovery, "
        "collaboration and intelligent partner matching"
    ),
    platform="Digital Logistics Collaboration Platform",
    project_name="SMARTREGION SACHSEN-ANHALT",
):

    html = f"""<div style="background:linear-gradient(120deg,#123047 0%,#176b87 55%,#009688 100%);padding:28px 32px;border-radius:18px;margin-bottom:28px;box-shadow:0 8px 26px rgba(18,48,71,0.12);">
<div style="font-size:12px;font-weight:750;letter-spacing:0.14em;color:#b9f5ed;margin-bottom:7px;">{project_name}</div>
<div style="font-size:38px;line-height:1.1;font-weight:780;letter-spacing:-0.035em;color:#ffffff;">{app_name}</div>
<div style="margin-top:9px;color:#d9edf3;font-size:16px;">{subtitle}</div>
<div style="margin-top:18px;display:inline-block;padding:6px 11px;border-radius:999px;background:rgba(255,255,255,0.12);border:1px solid rgba(255,255,255,0.18);color:#ffffff;font-size:12px;font-weight:600;">{platform}</div>
</div>"""

    st.markdown(
        html,
        unsafe_allow_html=True
    )

def status_badge(text="BaSyx Connected"):

    html = f"""<div style="display:inline-flex;align-items:center;gap:7px;background:rgba(34,197,94,0.16);color:#e8fff0;border:1px solid rgba(74,222,128,0.50);border-radius:999px;padding:6px 11px;font-size:12px;font-weight:700;margin:4px 0 10px 0;"><span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:#4ade80;"></span>{text}</div>"""

    st.markdown(
        html,
        unsafe_allow_html=True
    )

def section_intro(
    title,
    description=None
):

    description_html = ""

    if description:
        description_html = f"""
<div style="
    color:#607789;
    margin-top:4px;
    font-size:14px;
">
{description}
</div>
"""

    st.markdown(
        f"""
<div style="
    margin-bottom:18px;
">

<div style="
    font-size:26px;
    font-weight:730;
    letter-spacing:-0.025em;
    color:#172b3a;
">
{title}
</div>

{description_html}

</div>
""",
        unsafe_allow_html=True
    )


def match_badge(
    text="EXACT MATCH"
):

    return f"""
<span style="
    background:#dcfce7;
    color:#166534;
    padding:4px 9px;
    border-radius:999px;
    font-size:11px;
    font-weight:750;
">
{text}
</span>
"""

# Navigation styling is injected separately so Streamlit's
# native radio control remains functional.
def apply_navigation_theme():

    st.markdown("""
<style>

/* ==========================================================
   SMARTREGION SIDEBAR NAVIGATION
   ========================================================== */

/* Each navigation item */
section[data-testid="stSidebar"]
div[role="radiogroup"] label {

    position: relative;
    min-height: 42px;

    padding:
        9px 12px !important;

    margin:
        3px 0 !important;

    border-radius:
        9px !important;

    border:
        1px solid transparent;

    transition:
        background 0.15s ease,
        border-color 0.15s ease;
}


/* Hide Streamlit's normal radio circle */
section[data-testid="stSidebar"]
div[role="radiogroup"]
label > div:first-child {

    display: none !important;
}


/* Normal text */
section[data-testid="stSidebar"]
div[role="radiogroup"]
label p {

    color:
        #e6f1f6 !important;

    font-weight:
        570 !important;

    font-size:
        14px !important;

    margin: 0 !important;
}


/* Hover */
section[data-testid="stSidebar"]
div[role="radiogroup"]
label:hover {

    background:
        rgba(255,255,255,0.08);

    border-color:
        rgba(255,255,255,0.08);
}


/* Selected navigation row */
section[data-testid="stSidebar"]
div[role="radiogroup"]
label:has(input:checked) {

    background:
        linear-gradient(
            90deg,
            rgba(0,150,136,0.32),
            rgba(25,118,210,0.20)
        ) !important;

    border:
        1px solid
        rgba(94,234,212,0.28)
        !important;

    box-shadow:
        inset 3px 0 0 #2dd4bf;
}


/* Selected text */
section[data-testid="stSidebar"]
div[role="radiogroup"]
label:has(input:checked) p {

    color:
        #ffffff !important;

    font-weight:
        700 !important;
}


/* Small navigation marker */
section[data-testid="stSidebar"]
div[role="radiogroup"]
label:has(input:checked)::after {

    content: "";

    position: absolute;

    right: 12px;
    top: 50%;

    transform:
        translateY(-50%);

    width: 6px;
    height: 6px;

    border-radius:
        50%;

    background:
        #5eead4;

    box-shadow:
        0 0 7px
        rgba(94,234,212,0.65);
}


/* Navigation heading */
section[data-testid="stSidebar"]
div[data-testid="stRadio"] > label {

    color:
        #a9c4d3 !important;

    font-size:
        11px !important;

    font-weight:
        700 !important;

    text-transform:
        uppercase;

    letter-spacing:
        0.08em;
}


/* Improve sidebar title */
section[data-testid="stSidebar"] h2 {

    color:
        #ffffff !important;

    font-weight:
        750 !important;
}

</style>
""", unsafe_allow_html=True)
