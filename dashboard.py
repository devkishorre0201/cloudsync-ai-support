
import sqlite3
from datetime import datetime

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="CloudSync AI Support",
    layout="wide",
)

st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=Outfit:wght@400;500;600;700&display=swap');

    :root {
        --navy-950: #030C33;
        --navy-900: #041043;
        --navy-800: #0D2048;
        --card-top: #1C3C7C;
        --card-bottom: #0F2554;
        --card-border: rgba(96, 165, 250, 0.22);
        --blue-500: #1E6BFF;
        --blue-700: #0B3FD9;
        --text: #E5E7EB;
        --muted: #9FB1CC;
    }

    @keyframes fadeUp {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes floatGlow {
        0%, 100% { transform: translate(0, 0) scale(1); }
        50% { transform: translate(-30px, 20px) scale(1.08); }
    }

    @keyframes criticalGlow {
        0%, 100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.45); }
        50% { box-shadow: 0 0 0 12px rgba(239, 68, 68, 0); }
    }

    @keyframes clickPulse {
        0% { box-shadow: 0 0 0 0 rgba(30, 107, 255, 0.7); }
        100% { box-shadow: 0 0 0 16px rgba(30, 107, 255, 0); }
    }

    @keyframes ctaShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    .stApp {
        background-color: var(--navy-900);
        color: var(--text);
        font-family: 'Inter', sans-serif;
    }

    [data-testid="stHeader"] {
        background-color: transparent;
    }

    [data-testid="stMainBlockContainer"],
    .block-container {
        max-width: 100% !important;
        padding: 0 !important;
    }

    [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {
        gap: 0 !important;
    }

    .st-key-hero,
    .st-key-sec_overview,
    .st-key-sec_filters,
    .st-key-sec_analytics,
    .st-key-sec_tickets,
    .st-key-sec_manage,
    .st-key-sec_faq,
    .st-key-sec_cta,
    .st-key-sec_footer {
        padding: 64px 9% !important;
        gap: 1rem;
    }

    .st-key-hero {
        position: relative;
        overflow: hidden;
        padding-top: 32px !important;
        padding-bottom: 88px !important;
        background:
            radial-gradient(circle at 82% 18%, rgba(56, 189, 248, 0.35), transparent 42%),
            repeating-radial-gradient(circle at 88% 12%, rgba(255, 255, 255, 0.05) 0 1px, transparent 1px 46px),
            linear-gradient(135deg, #0B3FD0 0%, #082A85 45%, #041043 100%);
    }

    .st-key-hero::before {
        content: "";
        position: absolute;
        width: 420px;
        height: 420px;
        right: 6%;
        top: 8%;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(96, 165, 250, 0.35), transparent 65%);
        filter: blur(30px);
        animation: floatGlow 9s ease-in-out infinite;
        pointer-events: none;
    }

    .st-key-sec_overview { background: var(--navy-950); }
    .st-key-sec_filters { background: var(--navy-800); }
    .st-key-sec_analytics { background: var(--navy-950); }
    .st-key-sec_tickets { background: var(--navy-800); }
    .st-key-sec_manage { background: var(--navy-950); }
    .st-key-sec_faq { background: var(--navy-800); }
    .st-key-sec_cta { background: var(--navy-950); }
    .st-key-sec_footer {
        background: var(--navy-900);
        padding-top: 40px !important;
        padding-bottom: 28px !important;
    }

    .nav {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding-bottom: 72px;
        position: relative;
        z-index: 2;
    }

    .brand {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        font-size: 1.6rem;
        color: #FFFFFF !important;
        letter-spacing: 0.01em;
        text-decoration: none !important;
        cursor: pointer;
    }

    .brand:hover {
        color: #DCE7FF !important;
    }

    .nav-links {
        display: flex;
        gap: 34px;
    }

    .nav-links a {
        color: #FFFFFF !important;
        font-family: 'Inter', sans-serif;
        font-size: 0.85rem;
        font-weight: 500;
        text-decoration: none !important;
        position: relative;
        padding-bottom: 4px;
    }

    .nav-links a::after {
        content: "";
        position: absolute;
        left: 0;
        bottom: 0;
        width: 0;
        height: 2px;
        background: #60A5FA;
        transition: width 0.25s ease;
    }

    .nav-links a:hover::after {
        width: 100%;
    }

    .nav-pill {
        display: inline-block;
        border: 1px solid rgba(255, 255, 255, 0.45);
        border-radius: 999px;
        padding: 9px 26px;
        color: #FFFFFF !important;
        font-size: 0.82rem;
        font-weight: 500;
        background: rgba(255, 255, 255, 0.06);
        text-decoration: none !important;
        cursor: pointer;
        transition: background 0.2s ease, border-color 0.2s ease;
    }

    .nav-pill:hover {
        background: rgba(255, 255, 255, 0.16);
        border-color: #60A5FA;
    }

    .hero-title {
        font-family: 'Outfit', sans-serif;
        font-weight: 600;
        font-size: clamp(2.4rem, 4.6vw, 3.9rem);
        line-height: 1.12;
        color: #FFFFFF;
        max-width: 640px;
        margin: 0 0 18px 0;
        animation: fadeUp 0.7s ease both;
        position: relative;
        z-index: 2;
    }

    .hero-sub {
        font-family: 'Inter', sans-serif;
        font-weight: 300;
        font-size: 1.05rem;
        line-height: 1.6;
        color: #DCE7FF;
        max-width: 520px;
        margin: 0 0 8px 0;
        animation: fadeUp 0.7s 0.12s ease both;
        position: relative;
        z-index: 2;
    }

    h1, h2, h3 {
        font-family: 'Outfit', sans-serif !important;
        color: #F8FAFC !important;
        letter-spacing: -0.01em;
    }

    h2, h3 {
        font-weight: 600 !important;
        font-size: 2.1rem !important;
        animation: fadeUp 0.6s ease both;
    }

    p, label, li {
        font-family: 'Inter', sans-serif;
        color: #CBD5E1;
    }

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p {
        font-family: 'Inter', sans-serif;
        font-weight: 300;
        color: var(--muted) !important;
        font-size: 0.95rem;
    }

    [data-testid="stMarkdownContainer"] {
        color: var(--text);
    }

    hr {
        border-color: rgba(96, 165, 250, 0.18);
    }

    [data-testid="stColumn"]:nth-child(even) .stMetric,
    [data-testid="stColumn"]:nth-child(even) [data-testid="stMetric"] {
        margin-top: 40px;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(160deg, var(--card-top), var(--card-bottom));
        border: 1px solid var(--card-border);
        padding: 26px 22px;
        border-radius: 22px;
        text-align: center;
        transition: transform 0.28s ease, box-shadow 0.28s ease, border-color 0.28s ease;
        animation: fadeUp 0.6s ease both;
    }

    [data-testid="stMetric"]:hover {
        transform: translateY(-8px);
        border-color: #3B82F6;
        box-shadow: 0 18px 36px rgba(30, 107, 255, 0.3);
    }

    [data-testid="stMetric"]:active {
        transform: translateY(-3px) scale(0.97);
    }

    [data-testid="stMetric"] > div {
        align-items: center;
        justify-content: center;
    }

    [data-testid="stMetricLabel"] {
        justify-content: center;
    }

    [data-testid="stMetricLabel"] p {
        color: #FFFFFF !important;
        font-family: 'Outfit', sans-serif;
        font-weight: 500;
        font-size: 1.05rem !important;
    }

    [data-testid="stMetricValue"] {
        color: #FFFFFF !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 600;
        font-size: 2.6rem !important;
    }

    [data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"] {
        border-color: rgba(239, 68, 68, 0.55);
        animation: fadeUp 0.6s ease both, criticalGlow 2.4s ease-in-out 0.6s infinite;
    }

    [data-testid="stWidgetLabel"] p {
        color: #CBD5E1 !important;
        font-weight: 500;
    }

    [data-baseweb="select"] > div {
        background-color: var(--card-bottom) !important;
        border: 1px solid rgba(96, 165, 250, 0.3) !important;
        color: #F8FAFC !important;
        border-radius: 14px !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease, transform 0.2s ease;
    }

    [data-baseweb="select"] > div:hover {
        border-color: #3B82F6 !important;
        transform: translateY(-1px);
    }

    [data-baseweb="select"] > div:focus-within {
        border-color: #60A5FA !important;
        box-shadow: 0 0 0 3px rgba(96, 165, 250, 0.25);
    }

    [data-baseweb="select"] input {
        color: #F8FAFC !important;
    }

    [data-baseweb="popover"] {
        background-color: var(--card-bottom) !important;
        animation: fadeUp 0.2s ease both;
    }

    [role="option"] {
        background-color: var(--card-bottom) !important;
        color: #F8FAFC !important;
        transition: background-color 0.15s ease, padding-left 0.15s ease;
    }

    [role="option"]:hover {
        background-color: #1C3C7C !important;
        padding-left: 18px;
    }

    [data-testid="stTextInput"] input {
        background-color: var(--card-bottom) !important;
        color: #F8FAFC !important;
        border: 1px solid rgba(96, 165, 250, 0.3) !important;
        border-radius: 14px !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }

    [data-testid="stTextInput"] input:focus {
        border-color: #60A5FA !important;
        box-shadow: 0 0 0 3px rgba(96, 165, 250, 0.25) !important;
    }

    [data-testid="stTextInput"] input::placeholder {
        color: #94A3B8 !important;
    }

    div.stButton > button,
    [data-testid="stBaseButton-primary"],
    [data-testid="stBaseButton-secondary"] {
        border-radius: 999px !important;
        padding: 10px 30px !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 500 !important;
        letter-spacing: 0.02em;
        color: #FFFFFF !important;
        background: linear-gradient(180deg, var(--blue-500), var(--blue-700)) !important;
        border: none !important;
        box-shadow: 0 8px 22px rgba(30, 107, 255, 0.45);
        transition: transform 0.15s ease, box-shadow 0.2s ease, filter 0.2s ease;
    }

    div.stButton > button:hover,
    [data-testid="stBaseButton-primary"]:hover,
    [data-testid="stBaseButton-secondary"]:hover {
        transform: translateY(-3px);
        box-shadow: 0 14px 30px rgba(30, 107, 255, 0.6);
        filter: brightness(1.08);
        color: #FFFFFF !important;
    }

    div.stButton > button:active,
    [data-testid="stBaseButton-primary"]:active,
    [data-testid="stBaseButton-secondary"]:active {
        transform: translateY(1px) scale(0.94);
        box-shadow: none;
    }

    div.stButton > button:focus:not(:active) {
        animation: clickPulse 0.6s ease-out;
        color: #FFFFFF !important;
    }

    div.stButton > button p {
        color: #FFFFFF !important;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid var(--card-border);
        border-radius: 18px;
        overflow: hidden;
        transition: box-shadow 0.3s ease, border-color 0.3s ease;
    }

    [data-testid="stDataFrame"]:hover {
        border-color: #3B82F6;
        box-shadow: 0 14px 36px rgba(0, 0, 0, 0.4);
    }

    [data-testid="stVegaLiteChart"],
    [data-testid="stArrowVegaLiteChart"] {
        background: linear-gradient(160deg, var(--card-top), var(--card-bottom));
        border: 1px solid var(--card-border);
        border-radius: 22px;
        padding: 16px;
        transition: transform 0.28s ease, box-shadow 0.28s ease;
    }

    [data-testid="stVegaLiteChart"]:hover,
    [data-testid="stArrowVegaLiteChart"]:hover {
        transform: translateY(-5px);
        box-shadow: 0 16px 32px rgba(30, 107, 255, 0.22);
    }

    [data-testid="stExpander"] {
        background: linear-gradient(160deg, var(--card-top), var(--card-bottom));
        border: 1px solid var(--card-border) !important;
        border-radius: 16px !important;
        margin-bottom: 10px;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }

    [data-testid="stExpander"]:hover {
        border-color: #3B82F6 !important;
        box-shadow: 0 10px 24px rgba(30, 107, 255, 0.2);
    }

    [data-testid="stExpander"] summary {
        font-family: 'Outfit', sans-serif;
        font-weight: 500;
        color: #FFFFFF;
    }

    [data-testid="stExpander"] summary p {
        font-family: 'Outfit', sans-serif;
        font-size: 1.05rem;
        color: #FFFFFF !important;
    }

    [data-testid="stExpander"] details[open] [data-testid="stExpanderDetails"] {
        animation: fadeUp 0.35s ease both;
    }

    .cta-pill {
        text-align: center;
        padding: 72px 8%;
        border-radius: 999px;
        background: linear-gradient(120deg, #00C2FF, #1E6BFF, #3A2FD0, #00A3FF);
        background-size: 300% 300%;
        animation: ctaShift 10s ease infinite;
        box-shadow: 0 24px 60px rgba(0, 163, 255, 0.28);
    }

    .cta-pill h2 {
        font-family: 'Outfit', sans-serif !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        font-size: clamp(1.7rem, 3vw, 2.6rem) !important;
        margin: 0 0 12px 0;
        padding: 0;
    }

    .cta-pill p {
        color: #E6F0FF;
        font-weight: 300;
        max-width: 560px;
        margin: 0 auto 26px auto;
    }

    .cta-link {
        display: inline-block;
        color: #FFFFFF !important;
        text-decoration: none !important;
        font-family: 'Outfit', sans-serif;
        font-weight: 500;
        padding: 12px 38px;
        border: 1px solid rgba(255, 255, 255, 0.7);
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.08);
        transition: transform 0.2s ease, background 0.2s ease;
    }

    .cta-link:hover {
        transform: translateY(-3px);
        background: rgba(255, 255, 255, 0.2);
    }

    .cta-link:active {
        transform: scale(0.95);
    }

    .footer-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 18px;
    }

    .footer-pills {
        display: flex;
        gap: 12px;
        flex-wrap: wrap;
    }

    .footer-pills a {
        border: 1px dashed rgba(255, 255, 255, 0.45);
        border-radius: 999px;
        padding: 6px 22px;
        font-size: 0.78rem;
        color: #FFFFFF !important;
        text-decoration: none !important;
        transition: background 0.2s ease, border-color 0.2s ease;
    }

    .footer-pills a:hover {
        background: rgba(30, 107, 255, 0.35);
        border-color: #60A5FA;
    }

    .footer-note {
        margin-top: 26px;
        padding-top: 16px;
        border-top: 1px solid rgba(255, 255, 255, 0.12);
        color: #8CA0C2;
        font-size: 0.75rem;
        text-align: right;
    }

    .footer-desc {
        color: var(--muted);
        font-weight: 300;
        font-size: 0.85rem;
        margin-top: 8px;
        max-width: 320px;
    }

    html {
        scroll-behavior: smooth;
        scroll-padding-top: 20px;
    }

    @media (max-width: 900px) {
        .nav-links {
            display: none;
        }

        .cta-pill {
            border-radius: 48px;
        }

        [data-testid="stColumn"]:nth-child(even) [data-testid="stMetric"] {
            margin-top: 0;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        * {
            animation: none !important;
            transition: none !important;
        }

        html {
            scroll-behavior: auto;
        }
    }
</style>
""",
    unsafe_allow_html=True,
)

PRIORITY_ORDER = ["Critical", "High", "Medium", "Low"]
STATUS_ORDER = ["Open", "In Progress", "Resolved"]

PRIORITY_COLORS = {
    "Critical": "background-color: rgba(239,68,68,0.25); color: #FCA5A5; font-weight: 600;",
    "High": "background-color: rgba(249,115,22,0.22); color: #FDBA74; font-weight: 600;",
    "Medium": "background-color: rgba(234,179,8,0.20); color: #FDE047;",
    "Low": "background-color: rgba(34,197,94,0.20); color: #86EFAC;",
}

STATUS_COLORS = {
    "Open": "color: #F87171; font-weight: 600;",
    "In Progress": "color: #FBBF24; font-weight: 600;",
    "Resolved": "color: #34D399; font-weight: 600;",
}

NAV_HTML = (
    '<div class="nav">'
    '<a class="brand" href="#overview">CloudSync</a>'
    '<div class="nav-links">'
    '<a href="#overview">Overview</a>'
    '<a href="#filters">Filters</a>'
    '<a href="#analytics">Analytics</a>'
    '<a href="#tickets">Tickets</a>'
    '<a href="#manage">Manage</a>'
    '<a href="#faq">FAQ</a>'
    '</div>'
    '<a class="nav-pill" href="#overview">Support Dashboard</a>'
    '</div>'
)

HERO_HTML = (
    '<div class="hero-title">Good For Our Customer Experience</div>'
    '<div class="hero-sub">AI-powered customer support and ticket management. '
    "Track every request, spot what is urgent and keep your team ahead of the queue.</div>"
)

CTA_HTML = (
    '<div class="cta-pill">'
    "<h2>Need To Clear The Queue?</h2>"
    "<p>Pick a ticket, set its status and keep every customer request moving "
    "from Open to Resolved.</p>"
    '<a class="cta-link" href="#manage">Update A Ticket</a>'
    "</div>"
)


def footer_html():
    year = datetime.now().year
    return (
        '<div class="footer-row">'
        "<div>"
        '<a class="brand" href="#overview">CloudSync</a>'
        '<div class="footer-desc">AI-powered customer support and ticket management.</div>'
        "</div>"
        '<div class="footer-pills">'
        '<a href="#overview">Overview</a>'
        '<a href="#analytics">Analytics</a>'
        '<a href="#tickets">Tickets</a>'
        '<a href="#faq">FAQ</a>'
        "</div>"
        "</div>"
        f'<div class="footer-note">Copyright {year} CloudSync AI Support</div>'
    )


def get_tickets():
    conn = sqlite3.connect("tickets.db")

    try:
        df = pd.read_sql_query(
            "SELECT * FROM tickets ORDER BY created_at DESC",
            conn,
        )
    finally:
        conn.close()

    return df


def update_ticket_status(ticket_id, status):
    conn = sqlite3.connect("tickets.db")

    try:
        conn.execute(
            "UPDATE tickets SET status = ? WHERE ticket_id = ?",
            (status, ticket_id),
        )
        conn.commit()
    finally:
        conn.close()


def style_table(frame):
    styler = frame.style

    if "priority" in frame.columns:
        styler = styler.map(
            lambda v: PRIORITY_COLORS.get(v, ""),
            subset=["priority"],
        )

    if "status" in frame.columns:
        styler = styler.map(
            lambda v: STATUS_COLORS.get(v, ""),
            subset=["status"],
        )

    return styler


def count_chart(series, color, order=None):
    data = series.rename_axis("label").reset_index(name="count")

    chart = (
        alt.Chart(data)
        .mark_bar(
            color=color,
            cornerRadiusTopLeft=8,
            cornerRadiusTopRight=8,
            size=34,
        )
        .encode(
            x=alt.X(
                "label:N",
                sort=order if order else "-y",
                axis=alt.Axis(
                    title=None,
                    labelAngle=-25,
                    labelLimit=120,
                ),
            ),
            y=alt.Y(
                "count:Q",
                axis=alt.Axis(title=None, tickMinStep=1),
            ),
            tooltip=[
                alt.Tooltip("label:N", title="Name"),
                alt.Tooltip("count:Q", title="Tickets"),
            ],
        )
        .properties(height=260)
        .configure(background="transparent")
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelColor="#B7C5DD",
            gridColor="#27447F",
            domainColor="#3A5A9E",
            tickColor="#3A5A9E",
            labelFont="Inter",
        )
    )

    try:
        st.altair_chart(chart, width="stretch", theme=None)
    except TypeError:
        st.altair_chart(chart, use_container_width=True, theme=None)


def render_faq():
    st.subheader("FAQs", anchor="faq")
    st.caption("Everything you need to know about using this dashboard.")

    with st.expander("How do I update a ticket's status?", expanded=True):
        st.write(
            "Go to the Manage section, pick a ticket, choose a new status "
            "and press Update Ticket. The change is saved to the database "
            "straight away."
        )

    with st.expander("Can I filter by more than one category?"):
        st.write(
            "Yes. The Category, Priority and Status filters all accept "
            "several values at once, and you can combine them with the "
            "keyword search."
        )

    with st.expander("Why did the charts change when I filtered?"):
        st.write(
            "The analytics charts and the ticket table always reflect "
            "your current filters. Clear the filters to see the full queue."
        )

    with st.expander("Where is the ticket data stored?"):
        st.write(
            "Tickets are read from the local tickets.db SQLite file in the "
            "project folder. Use Refresh Dashboard to pull in new tickets."
        )

    with st.expander("How do I find one specific ticket?"):
        st.write(
            "Type the ticket ID, or any word from the issue description, "
            "into the search box in the Filters section."
        )


if "flash" in st.session_state:
    message, celebrate = st.session_state.pop("flash")
    st.toast(message)

    if celebrate:
        st.balloons()


with st.container(key="hero"):
    st.markdown(NAV_HTML, unsafe_allow_html=True)
    st.markdown(HERO_HTML, unsafe_allow_html=True)

    if st.button("Refresh Dashboard", type="primary"):
        st.toast("Dashboard refreshed")
        st.rerun()


df = get_tickets()

if df.empty:

    with st.container(key="sec_overview"):
        st.subheader(
            "Seamless Bond Of Better Customer Satisfaction",
            anchor="overview",
        )
        st.info("No support tickets have been created yet.")

    with st.container(key="sec_filters"):
        st.subheader("Let's Find The Right Tickets", anchor="filters")
        st.caption("Narrow the queue by category, priority, status or keyword.")
        st.info("Filters will become available once tickets are created.")

    with st.container(key="sec_analytics"):
        st.subheader(
            "We Are Focused On Making Your Process A Success",
            anchor="analytics",
        )
        st.info("Analytics will appear once tickets are created.")

    with st.container(key="sec_tickets"):
        st.subheader("All Support Tickets", anchor="tickets")
        st.info("There are currently no tickets to display.")

    with st.container(key="sec_manage"):
        st.subheader(
            "Let's Do Support With First Class Quality",
            anchor="manage",
        )
        st.info("Ticket management will become available once tickets are created.")

    with st.container(key="sec_faq"):
        render_faq()

    with st.container(key="sec_cta"):
        st.markdown(CTA_HTML, unsafe_allow_html=True)

else:

    with st.container(key="sec_overview"):
        st.subheader(
            "Seamless Bond Of Better Customer Satisfaction",
            anchor="overview",
        )
        st.caption("A live snapshot of everything in the support queue.")

        col1, col2, col3, col4, col5 = st.columns(5)

        col1.metric("Total Tickets", len(df))
        col2.metric("Open Tickets", len(df[df["status"] == "Open"]))
        col3.metric("Critical Tickets", len(df[df["priority"] == "Critical"]))
        col4.metric("High Priority", len(df[df["priority"] == "High"]))
        col5.metric("Resolved Tickets", len(df[df["status"] == "Resolved"]))

    with st.container(key="sec_filters"):
        st.subheader("Let's Find The Right Tickets", anchor="filters")
        st.caption("Narrow the queue by category, priority, status or keyword.")

        filter1, filter2, filter3 = st.columns(3)

        with filter1:
            categories = st.multiselect(
                "Category",
                sorted(df["category"].dropna().unique()),
                placeholder="All Categories",
            )

        with filter2:
            priorities = st.multiselect(
                "Priority",
                PRIORITY_ORDER,
                placeholder="All Priorities",
            )

        with filter3:
            statuses = st.multiselect(
                "Status",
                STATUS_ORDER,
                placeholder="All Statuses",
            )

        search = st.text_input(
            "Search by Ticket ID or Issue Description",
            placeholder="Enter ticket ID or keywords...",
        )

        filtered_df = df.copy()

        if categories:
            filtered_df = filtered_df[
                filtered_df["category"].isin(categories)
            ]

        if priorities:
            filtered_df = filtered_df[
                filtered_df["priority"].isin(priorities)
            ]

        if statuses:
            filtered_df = filtered_df[
                filtered_df["status"].isin(statuses)
            ]

        if search:
            filtered_df = filtered_df[
                filtered_df["ticket_id"]
                .astype(str)
                .str.contains(search, case=False, na=False, regex=False)
                | filtered_df["description"]
                .astype(str)
                .str.contains(search, case=False, na=False, regex=False)
            ]

        st.caption(f"Showing {len(filtered_df)} of {len(df)} tickets")

    with st.container(key="sec_analytics"):
        st.subheader(
            "We Are Focused On Making Your Process A Success",
            anchor="analytics",
        )
        st.caption("Charts update instantly with the filters above.")

        if filtered_df.empty:
            st.caption("No data to chart for the current filters.")

        else:
            chart1, chart2, chart3 = st.columns(3)

            with chart1:
                st.markdown("**Tickets by Category**")
                count_chart(
                    filtered_df["category"].value_counts(),
                    "#3B82F6",
                )

            with chart2:
                st.markdown("**Tickets by Priority**")
                priority_data = (
                    filtered_df["priority"]
                    .value_counts()
                    .reindex(PRIORITY_ORDER, fill_value=0)
                )
                count_chart(
                    priority_data,
                    "#F97316",
                    PRIORITY_ORDER,
                )

            with chart3:
                st.markdown("**Tickets by Status**")
                status_data = (
                    filtered_df["status"]
                    .value_counts()
                    .reindex(STATUS_ORDER, fill_value=0)
                )
                count_chart(
                    status_data,
                    "#10B981",
                    STATUS_ORDER,
                )

    with st.container(key="sec_tickets"):
        st.subheader("All Support Tickets", anchor="tickets")
        st.caption("Priority and status are colour-coded for quick scanning.")

        if filtered_df.empty:
            st.warning("No tickets match your selected filters.")

        else:
            st.dataframe(
                style_table(filtered_df),
                width="stretch",
                hide_index=True,
                column_config={
                    "ticket_id": "Ticket ID",
                    "description": "Issue Description",
                    "category": "Category",
                    "priority": "Priority",
                    "status": "Status",
                    "created_at": "Created At",
                },
            )

    with st.container(key="sec_manage"):
        st.subheader(
            "Let's Do Support With First Class Quality",
            anchor="manage",
        )
        st.caption(
            "Choose a ticket and move it through Open, In Progress and Resolved."
        )

        ticket_options = df["ticket_id"].tolist()

        manage1, manage2 = st.columns(2)

        with manage1:
            selected_ticket = st.selectbox(
                "Select Ticket",
                ticket_options,
            )

        current_status = df.loc[
            df["ticket_id"] == selected_ticket,
            "status",
        ].iloc[0]

        status_index = (
            STATUS_ORDER.index(current_status)
            if current_status in STATUS_ORDER
            else 0
        )

        with manage2:
            new_status = st.selectbox(
                "Update Status",
                STATUS_ORDER,
                index=status_index,
            )

        st.write(f"Current Status: **{current_status}**")

        if st.button("Update Ticket", type="primary"):
            if new_status == current_status:
                st.toast("Ticket already has this status.")

            else:
                update_ticket_status(selected_ticket, new_status)

                st.session_state["flash"] = (
                    f"Ticket {selected_ticket} updated to {new_status}.",
                    new_status == "Resolved",
                )

                st.rerun()

    with st.container(key="sec_faq"):
        render_faq()

    with st.container(key="sec_cta"):
        st.markdown(CTA_HTML, unsafe_allow_html=True)


with st.container(key="sec_footer"):
    st.markdown(footer_html(), unsafe_allow_html=True)
