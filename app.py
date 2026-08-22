"""
app.py
A tiny live demo UI so a prospect can paste in a lead and watch it
get scored and routed in real time, instead of reading code.

Run with:
    streamlit run app.py
"""
import csv
import random
from pathlib import Path

import streamlit as st
from scoring import score_lead, COMPANY_SIZE_POINTS, SOURCE_POINTS

LEADS_CSV = Path(__file__).parent / "leads.csv"

DEFAULT_LEAD = {
    "name": "Jordan Lee",
    "company": "Acme Corp",
    "industry": "SaaS",
    "company_size": "11-50",
    "source": "Referral",
    "message": "We need this implemented before end of quarter, budget is approved.",
}


def load_leads() -> list[dict]:
    with open(LEADS_CSV, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def select_index(options: list[str], value: str, default: int = 0) -> int:
    try:
        return options.index(value)
    except ValueError:
        return default


st.set_page_config(page_title="AI Lead Scoring Agent", page_icon="🎯", layout="centered")

if "form_lead" not in st.session_state:
    st.session_state.form_lead = DEFAULT_LEAD.copy()

st.title("🎯 AI Lead Scoring & Auto-Routing Agent")
st.caption(
    "Paste in a lead's details below. The agent combines fast rule-based "
    "signals with an LLM reading the message for real buying-intent cues, "
    "then tells you whether it's worth a rep's time right now."
)

st.divider()

if st.button("Fill with random lead"):
    leads = load_leads()
    if leads:
        picked = random.choice(leads)
        st.session_state.form_lead = {
            "name": picked["name"],
            "company": picked["company"],
            "industry": picked["industry"],
            "company_size": picked["company_size"],
            "source": picked["source"],
            "message": picked["message"],
        }
        st.rerun()
    else:
        st.warning("No leads found in leads.csv.")

lead = st.session_state.form_lead
company_size_options = list(COMPANY_SIZE_POINTS.keys())
source_options = list(SOURCE_POINTS.keys())

with st.form("lead_form"):
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Lead name", value=lead["name"])
        company = st.text_input("Company", value=lead["company"])
        company_size = st.selectbox(
            "Company size",
            company_size_options,
            index=select_index(company_size_options, lead["company_size"], default=1),
        )
    with col2:
        industry = st.text_input("Industry", value=lead["industry"])
        source = st.selectbox(
            "Lead source",
            source_options,
            index=select_index(source_options, lead["source"]),
        )

    message = st.text_area(
        "Lead's message / inquiry",
        value=lead["message"],
        height=100,
    )

    submitted = st.form_submit_button("Score this lead", type="primary")

if submitted:
    st.session_state.form_lead = {
        "name": name,
        "company": company,
        "industry": industry,
        "company_size": company_size,
        "source": source,
        "message": message,
    }

    lead = {
        "name": name,
        "company": company,
        "industry": industry,
        "company_size": company_size,
        "source": source,
        "message": message,
    }

    with st.spinner("Scoring lead..."):
        try:
            result = score_lead(lead)
        except Exception as e:
            st.error(
                "Couldn't reach the scoring model. Make sure OPENAI_API_KEY "
                f"is set in your environment.\n\nDetails: {e}"
            )
            st.stop()

    st.divider()

    tier_colors = {"HOT": "🔴", "WARM": "🟠", "COLD": "🔵"}
    st.subheader(f"{tier_colors.get(result['tier'], '')} {result['tier']} — Score: {result['total_score']}/100")

    c1, c2 = st.columns(2)
    c1.metric("Rule-based score", f"{result['rule_score']} / 40")
    c2.metric("AI intent score", f"{result['intent_score']} / 60")

    st.write(f"**Why:** {result['intent_reason']}")

    if result["tier"] == "HOT":
        st.success("This lead would be auto-routed to Slack right now for immediate follow-up.")
    elif result["tier"] == "WARM":
        st.info("This lead would go into a nurture sequence — worth a look, not urgent.")
    else:
        st.warning("This lead would be logged but not flagged — low intent signal right now.")

st.divider()
st.caption("Demo built to showcase AI-powered lead triage. Not connected to a live inbox in this demo.")
