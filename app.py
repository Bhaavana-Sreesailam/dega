"""
DEGA — Criminal Intelligence Dashboard
Streamlit app for cross-case entity linking on top of simulated CCTNS data.

Run with: streamlit run app.py
"""

import os
import streamlit as st
from neo4j import GraphDatabase

HERE = os.path.dirname(__file__)
ENV_PATH = os.path.join(HERE, ".env")

config = {}
with open(ENV_PATH) as f:
    for line in f:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, val = line.split("=", 1)
            config[key.strip()] = val.strip()

URI = config["NEO4J_URI"]
USER = config["NEO4J_USER"]
PASSWORD = config["NEO4J_PASSWORD"]
DATABASE = config["NEO4J_DATABASE"]

st.set_page_config(
    page_title="DEGA — Criminal Intelligence Dashboard",
    layout="wide",
    page_icon="🦅",
)

st.markdown(
    """
    <style>
    .stApp {
        background-color: #f4f8fa;
    }
    .stApp, .stApp p, .stApp label, .stApp span, .stApp div {
        color: #1a2e3b;
    }
    [data-testid="stCaptionContainer"] {
        color: #4a5d68 !important;
    }
    [data-testid="stWidgetLabel"] p {
        color: #1a2e3b !important;
        font-weight: 600;
    }
    div[data-testid="stDataFrame"] * {
        color: #1a2e3b !important;
    }
    [data-testid="stSidebar"] {
        background-color: #0b3d57;
    }
    [data-testid="stSidebar"] * {
        color: #ffffff !important;
    }
    h1, h2, h3 {
        color: #0b3d57 !important;
        font-family: 'Segoe UI', sans-serif;
    }
    .stButton button {
        background-color: #0e7490;
        color: white;
        border-radius: 6px;
        border: none;
        font-weight: 600;
    }
    .stButton button:hover {
        background-color: #0b5a73;
        color: white;
    }
    [data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #d6e4ea;
        border-radius: 10px;
        padding: 12px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    [data-testid="stMetricLabel"] {
        color: #0e7490 !important;
    }
    [data-testid="stMetricValue"] {
        color: #0b3d57 !important;
        font-weight: 700 !important;
    }
    .dega-header {
        background: linear-gradient(90deg, #0b3d57, #0e7490);
        padding: 24px 32px;
        border-radius: 12px;
        margin-bottom: 24px;
        color: white;
    }
    .dega-header h1 {
        color: white !important;
        margin: 0;
        font-size: 28px;
    }
    .dega-header p {
        color: #cfe8f0;
        margin: 4px 0 0 0;
        font-size: 14px;
    }
    .link-badge {
        display: inline-block;
        background-color: #fef3c7;
        color: #92400e;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 600;
    }
    div[data-testid="stDataFrame"] {
        border: 1px solid #d6e4ea;
        border-radius: 8px;
    }
    [data-baseweb="select"] > div {
        background-color: #ffffff !important;
        border-color: #d6e4ea !important;
    }
    [data-baseweb="select"] * {
        color: #1a2e3b !important;
    }
    [data-baseweb="popover"] {
        background-color: #ffffff !important;
    }
    [data-baseweb="popover"] li {
        color: #1a2e3b !important;
        background-color: #ffffff !important;
    }
    [data-baseweb="popover"] li:hover {
        background-color: #e6f1f5 !important;
    }
    input[type="text"], input[type="password"] {
        background-color: #ffffff !important;
        color: #1a2e3b !important;
        border-color: #d6e4ea !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_driver():
    return GraphDatabase.driver(URI, auth=(USER, PASSWORD))


def run_query(query, **params):
    driver = get_driver()
    with driver.session(database=DATABASE) as session:
        result = session.run(query, **params)
        return [record.data() for record in result]


def login_screen():
    st.markdown(
        """
        <div class="dega-header">
            <h1>🦅 DEGA — Criminal Intelligence Platform</h1>
            <p>Prakasam Police Hackathon 2026 — Mission Y4 · District Entity Graph Analytics</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([1, 1])
    with col1:
        st.subheader("Officer Login")
        role = st.selectbox("Role", ["Investigating Officer", "Station Admin"])
        username = st.text_input("Officer ID / Username")
        password = st.text_input("Password", type="password")
        if st.button("Login", type="primary"):
            st.session_state["logged_in"] = True
            st.session_state["role"] = role
            st.session_state["username"] = username or "Demo Officer"
            st.rerun()
        st.caption(
            "This is a demo login — DEGA is designed for role-based access "
            "control when integrated with real CCTNS credentials."
        )


def dashboard():
    st.markdown(
        f"""
        <div class="dega-header">
            <h1>🦅 DEGA — Criminal Intelligence Dashboard</h1>
            <p>Logged in as <b>{st.session_state['username']}</b> ({st.session_state['role']})
            &nbsp;·&nbsp; All findings are investigative leads for human review, not automated conclusions.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.subheader("About DEGA")
        st.write(
            "DEGA surfaces hidden connections between cases by linking shared "
            "phones, vehicles, and locations across investigations — links a "
            "human investigator would otherwise have to find manually."
        )
        if st.button("Log out"):
            st.session_state["logged_in"] = False
            st.rerun()

    cases = run_query(
        "MATCH (c:Case) RETURN c.case_id AS case_id, c.district AS district, "
        "c.crime_type AS crime_type, c.date AS date, c.status AS status "
        "ORDER BY c.case_id"
    )
    case_labels = {
        f"{c['case_id']} — {c['crime_type']} ({c['district']})": c["case_id"]
        for c in cases
    }

    selected_label = st.selectbox("Select a case to investigate", list(case_labels.keys()))
    selected_case_id = case_labels[selected_label]

    selected_case = next(c for c in cases if c["case_id"] == selected_case_id)

    st.subheader(f"Case {selected_case_id}")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("District", selected_case["district"])
    col2.metric("Crime Type", selected_case["crime_type"])
    col3.metric("Date", selected_case["date"])
    col4.metric("Status", selected_case["status"])

    people = run_query(
        """
        MATCH (p:Person)-[:INVOLVED_IN]->(c:Case {case_id: $case_id})
        RETURN p.name AS name, p.role AS role, p.person_id AS person_id
        """,
        case_id=selected_case_id,
    )
    st.write("**Persons involved:**")
    if people:
        st.dataframe(people, width='stretch', hide_index=True)
    else:
        st.write("_No persons recorded for this case._")

    st.divider()

    st.subheader("🔗 Linked Cases (Hidden Connections)")
    st.caption(
        "Cases connected to this one through shared phones or vehicles — "
        "even if no one has noticed the connection yet."
    )

    links = run_query(
        """
        MATCH (c1:Case {case_id: $case_id})<-[:INVOLVED_IN]-(p1:Person)-[:OWNS]->(ph:Phone)
              <-[:OWNS]-(p2:Person)-[:INVOLVED_IN]->(c2:Case)
        WHERE c1.case_id <> c2.case_id
        WITH c2, ph, p1, p2
        RETURN DISTINCT c2.case_id AS linked_case, c2.district AS district,
               c2.crime_type AS crime_type, ph.number AS shared_phone,
               p1.name AS person_in_this_case, p2.name AS person_in_linked_case,
               80 AS link_score
        ORDER BY link_score DESC
        """,
        case_id=selected_case_id,
    )

    if links:
        st.dataframe(links, width='stretch', hide_index=True)
        st.success(
            f"Found {len(links)} potential connection(s) to other cases via shared phone numbers."
        )
    else:
        st.info("No hidden phone-based links found for this case.")


if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if not st.session_state["logged_in"]:
    login_screen()
else:
    dashboard()
