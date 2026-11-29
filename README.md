# 🌿 VayuGuard AI — Urban Air Quality Assistant

**PromptWars Virtual • Main Challenge 06**

VayuGuard AI is a GenAI-powered Urban Air Quality Assistant that combines **real-time city air quality telemetry** with **personalized low-emission daily routines, indoor smog-defense hacks, and quantified sustainability swaps** for urban families.

- **Live Demo:** `https://vayuguard-urban-aqi-assistant-ezabo8pcxwbwfyqxo37baz.streamlit.app/`
- **Tech Stack:** Python, Streamlit, Google Gemini API (`gemini-2.5-flash`), Open-Meteo Air Quality & Geocoding APIs

---

## Core Features
1. **Live Hyperlocal Air Telemetry:** Fetches real-time US AQI, PM2.5, PM10, NO2, and Ozone for any city via Open-Meteo (plus a Severe Winter Smog simulation toggle for testing extreme scenarios).
2. **Personalized Low-Emission Daily Routine:** Schedules ventilation, commute, exercise, and cooking windows around atmospheric inversion peaks based on household sensitivity (kids, older adults, asthma).
3. **Budget-Aware Indoor Air Hacks:** Actionable zero-cost and low-cost indoor PM2.5 reduction strategies.
4. **Quantified Sustainable Swaps & Impact Visualizer:** Compares current habits against greener alternatives with estimated weekly CO2 savings (kg) and PM2.5 exposure reduction (%).
5. **Context-Aware Q&A Chat & Exportable Guide:** Follow-up conversational assistant grounded in the user's live telemetry, plus one-click Markdown export for family sharing.

---

## Architecture & Prompt Design
- `app.py`: Responsive Streamlit UI, sidebar profile intake, telemetry cards, impact chart, interactive Q&A, and plan export.
- `aqi_service.py`: Live geocoding + Open-Meteo AQI client with severity classification and fault-tolerant fallback.
- `ai_engine.py`: Modular Gemini REST prompt orchestrator using strict JSON schema enforcement (`responseMimeType: application/json`), role/persona framing, live telemetry grounding, multi-model fallback (`gemini-2.5-flash` -> `gemini-2.0-flash`), and graceful deterministic degradation so the live app never crashes under API rate limits.

---

## Local Setup
```bash
git clone [https://github.com/](https://github.com/)Ankanlearn2003/vayuguard-urban-aqi-assistant.git
cd vayuguard-urban-aqi-assistant
pip install -r requirements.txt
cp .env.example .env
# Add your GEMINI_API_KEY in .env
streamlit run app.py
