"""VayuGuard AI — Urban Air Quality Assistant (PromptWars Challenge 06)."""

import os
import streamlit as st
from aqi_service import fetch_city_aqi, classify_aqi
from ai_engine import generate_air_plan, answer_followup

st.set_page_config(
    page_title="VayuGuard AI | Urban Air Quality Assistant",
    page_icon="🌿",
    layout="wide",
)

st.markdown(
    """
    <style>
    .hero-card {
        background: linear-gradient(135deg, #0f172a 0%, #064e3b 100%);
        padding: 1.5rem 1.8rem;
        border-radius: 14px;
        color: #f8fafc;
        margin-bottom: 1.2rem;
    }
    .hero-card h1 { margin: 0 0 0.3rem 0; font-size: 2rem; }
    .hero-card p { margin: 0; color: #cbd5e1; font-size: 1rem; }
    .aqi-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        color: white;
        font-weight: 700;
        font-size: 0.85rem;
    }
    .info-card {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-left: 5px solid #10b981;
        border-radius: 10px;
        padding: 1rem 1.15rem;
        margin-bottom: 0.85rem;
        color: #0f172a;
    }
    .info-card h4 { margin: 0 0 0.35rem 0; color: #064e3b; }
    .impact-pill {
        display: inline-block;
        background: #d1fae5;
        color: #065f46;
        padding: 0.2rem 0.6rem;
        border-radius: 6px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-top: 0.35rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_api_key() -> str:
    """Read Gemini API key safely from Streamlit secrets or environment."""
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    return os.getenv("GEMINI_API_KEY", "")


def format_plan_markdown(aqi: dict, plan: dict) -> str:
    """Export personalized plan as a clean downloadable family guide."""
    lines = [
        f"# VayuGuard AI — Family Air Action Plan ({aqi['city']})",
        f"- **US AQI:** {aqi['us_aqi']} ({aqi['category']}) | **PM2.5:** {aqi['pm2_5']} ug/m3",
        f"- **Summary:** {plan['executive_summary']}\n",
        "## 1. Low-Emission Daily Routine",
    ]
    for item in plan.get("low_emission_routine", []):
        lines.append(f"- **{item['time_slot']}**: {item['action']} _(Impact: {item['impact_metric']})_")

    lines.append("\n## 2. Indoor Air Quality Hacks")
    for hack in plan.get("indoor_air_hacks", []):
        lines.append(f"- **{hack['hack']}** [{hack['cost_level']} | {hack['effectiveness']}]: {hack['how_to']}")

    lines.append("\n## 3. Sustainable Swaps & Direct Impact")
    for swap in plan.get("sustainable_alternatives", []):
        lines.append(
            f"- Replace *{swap['current_habit']}* -> **{swap['greener_swap']}** "
            f"(~{swap['co2_saved_kg_week']} kg CO2/week saved, ~{swap['pm25_reduction_pct']}% PM2.5 exposure cut)"
        )
    return "\n".join(lines)


st.markdown(
    """
    <div class="hero-card">
        <h1>🌿 VayuGuard AI — Urban Air Quality Assistant</h1>
        <p>Live city air telemetry + GenAI action plans for low-emission routines, indoor smog defense, and measurable family impact.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("🏠 Your Location & Lifestyle")
    city = st.text_input("City", value="Delhi", help="Enter any city worldwide (e.g., Delhi, Kolkata, Mumbai, Bengaluru)")
    household_size = st.slider("Household Members", min_value=1, max_value=10, value=4)
    sensitive_groups = st.multiselect(
        "Sensitive Groups at Home",
        ["Children (<12)", "Older Adults (60+)", "Asthma / Respiratory Conditions", "Outdoor Workers"],
        default=["Older Adults (60+)"],
    )
    commute = st.selectbox(
        "Primary Daily Commute",
        ["Petrol/Diesel Car", "Two-Wheeler / Scooter", "Auto / Cab", "Metro / Bus", "Walking / Cycling", "Work From Home"],
    )
    cooking = st.selectbox(
        "Primary Cooking Setup",
        ["LPG Gas Stove", "PNG Piped Gas", "Electric Induction", "Mixed / Solid Fuel"],
    )
    has_purifier = st.radio("HEPA Air Purifier at Home?", ["No", "Yes"], horizontal=True)
    budget = st.select_slider("Budget for Hacks & Swaps", options=["Zero-Cost", "Budget-Friendly", "Flexible"], value="Budget-Friendly")

    st.divider()
    simulate_smog = st.checkbox("Simulate Severe Winter Smog (AQI 320)", value=False)
    generate_btn = st.button("✨ Generate Personalized Air Plan", type="primary", use_container_width=True)

profile = {
    "household_size": household_size,
    "sensitive_groups": sensitive_groups,
    "commute": commute,
    "cooking": cooking,
    "has_purifier": has_purifier,
    "budget": budget,
}

if "aqi_data" not in st.session_state or generate_btn:
    with st.spinner(f"Fetching live air quality for {city} and crafting your AI action plan..."):
        aqi_data = fetch_city_aqi(city)
        if simulate_smog:
            meta = classify_aqi(320)
            aqi_data.update({
                "us_aqi": 320,
                "pm2_5": 245.0,
                "pm10": 360.0,
                "category": meta["category"],
                "color": meta["color"],
                "mask_advice": meta["mask"],
                "source": "Simulated Severe Winter Smog Mode",
            })
        plan = generate_air_plan(profile, aqi_data, get_api_key())
        st.session_state["aqi_data"] = aqi_data
        st.session_state["plan"] = plan
        st.session_state["chat_history"] = []

aqi_data = st.session_state["aqi_data"]
plan = st.session_state["plan"]

# Top Live Telemetry Strip
st.markdown(
    f"### 📍 {aqi_data['city']} &nbsp; "
    f"<span class='aqi-badge' style='background:{aqi_data['color']};'>{aqi_data['category']}</span>",
    unsafe_allow_html=True,
)
st.caption(f"Data Source: {aqi_data['source']} • Engine: {plan.get('engine_used', 'GenAI')} • Mask Guidance: {aqi_data['mask_advice']}")

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("US AQI", f"{aqi_data['us_aqi']}")
col2.metric("PM2.5 (µg/m³)", f"{aqi_data['pm2_5']}")
col3.metric("PM10 (µg/m³)", f"{aqi_data['pm10']}")
col4.metric("Weekly CO2 Saved", f"{plan['impact_summary']['weekly_co2_saved_kg']} kg")
col5.metric("Indoor PM2.5 Drop", f"-{plan['impact_summary']['indoor_pm25_drop_pct']}%")

st.info(f"**Action Summary:** {plan['executive_summary']}")

tab1, tab2, tab3, tab4 = st.tabs([
    "🗓️ Low-Emission Daily Routine",
    "🛡️ Indoor Air Hacks",
    "🌱 Sustainable Swaps & Impact",
    "💬 Ask VayuGuard AI",
])

with tab1:
    for item in plan.get("low_emission_routine", []):
        st.markdown(
            f"""
            <div class="info-card">
                <h4>⏰ {item['time_slot']}</h4>
                <p><strong>Action:</strong> {item['action']}</p>
                <p><strong>Why it matters:</strong> {item['why_it_matters']}</p>
                <span class="impact-pill">Direct Impact: {item['impact_metric']}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

with tab2:
    h_cols = st.columns(2)
    for idx, hack in enumerate(plan.get("indoor_air_hacks", [])):
        with h_cols[idx % 2]:
            st.markdown(
                f"""
                <div class="info-card">
                    <h4>{hack['hack']}</h4>
                    <p><strong>Cost:</strong> {hack['cost_level']} &nbsp;|&nbsp; <strong>Effectiveness:</strong> {hack['effectiveness']}</p>
                    <p>{hack['how_to']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

with tab3:
    swaps = plan.get("sustainable_alternatives", [])
    chart_data = {s["greener_swap"][:28]: float(s["co2_saved_kg_week"]) for s in swaps}
    if chart_data:
        st.subheader("Estimated Weekly CO2 Reduction by Swap (kg)")
        st.bar_chart(chart_data)

    for swap in swaps:
        st.markdown(
            f"""
            <div class="info-card">
                <h4>🔄 {swap['current_habit']} &rarr; {swap['greener_swap']}</h4>
                <p>{swap['explanation']}</p>
                <span class="impact-pill">-{swap['co2_saved_kg_week']} kg CO2 / week</span>
                &nbsp;
                <span class="impact-pill">-{swap['pm25_reduction_pct']}% PM2.5 exposure</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.success(f"**Household & Community Impact:** {plan['impact_summary']['health_benefit_note']}")

    st.download_button(
        label="⬇️ Download Family Smog Action Plan (.md)",
        data=format_plan_markdown(aqi_data, plan),
        file_name=f"vayuguard_plan_{aqi_data['city'].split(',')[0].lower().replace(' ', '_')}.md",
        mime="text/markdown",
    )

with tab4:
    st.write("Ask specific follow-up questions about masks, kids' outdoor play, plants, DIY filters, or commute swaps.")
    for msg in st.session_state.get("chat_history", []):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_q = st.chat_input("e.g., Is it safe for my parents to walk at 4 PM today?")
    if user_q:
        st.session_state["chat_history"].append({"role": "user", "content": user_q})
        with st.chat_message("user"):
            st.markdown(user_q)
        with st.chat_message("assistant"):
            with st.spinner("Analyzing local air conditions..."):
                ans = answer_followup(user_q, profile, aqi_data, get_api_key())
                st.markdown(ans)
        st.session_state["chat_history"].append({"role": "assistant", "content": ans})
