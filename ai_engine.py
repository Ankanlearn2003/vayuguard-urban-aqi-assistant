"""GenAI prompt orchestration and structured response engine for VayuGuard AI."""

import json
import re
from typing import Dict, Any, Optional
import requests

GEMINI_MODELS = ["gemini-2.5-flash", "gemini-2.0-flash"]

SYSTEM_ROLE = (
    "You are VayuGuard AI, an urban air quality and sustainable living advisor "
    "helping families survive severe winter smog while lowering household emissions. "
    "Be practical, budget-conscious, localized, and quantify direct health and CO2 impacts."
)


def _extract_json(text: str) -> Dict[str, Any]:
    """Safely parse JSON even if wrapped in markdown code fences."""
    cleaned = text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    return json.loads(cleaned)


def _call_gemini(prompt: str, api_key: Optional[str], expect_json: bool = True) -> Optional[str]:
    """Call Gemini REST API across fallback models without SDK version fragility."""
    if not api_key:
        return None

    payload: Dict[str, Any] = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.4},
    }
    if expect_json:
        payload["generationConfig"]["responseMimeType"] = "application/json"

    for model in GEMINI_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            resp = requests.post(url, params={"key": api_key}, json=payload, timeout=20)
            if resp.status_code == 200:
                data = resp.json()
                candidates = data.get("candidates") or []
                if candidates:
                    return candidates[0]["content"]["parts"][0]["text"]
        except Exception:
            continue
    return None


def _build_fallback_plan(profile: Dict[str, Any], aqi: Dict[str, Any]) -> Dict[str, Any]:
    """Tailored deterministic plan if Gemini quota or key is unavailable."""
    city = aqi["city"]
    aqi_val = aqi["us_aqi"]
    commute = profile["commute"]
    cooking = profile["cooking"]
    sensitive = ", ".join(profile["sensitive_groups"]) if profile["sensitive_groups"] else "General adults"

    return {
        "executive_summary": (
            f"Air quality in {city} is currently {aqi['category']} (US AQI {aqi_val}, PM2.5 {aqi['pm2_5']} ug/m3). "
            f"Priority focus for your household ({sensitive}): shift outdoor tasks to mid-afternoon dispersion hours, "
            f"seal indoor infiltration leaks, and replace high-emission {commute.lower()} trips."
        ),
        "low_emission_routine": [
            {
                "time_slot": "06:30 - 09:30 AM (Peak Inversion)",
                "action": "Keep windows sealed and move exercise indoors; avoid early-morning outdoor walks.",
                "why_it_matters": "Cold morning air traps PM2.5 close to ground level.",
                "impact_metric": "Cuts morning PM2.5 inhalation by ~45%",
            },
            {
                "time_slot": "09:30 AM - 12:30 PM (Commute Window)",
                "action": f"Replace solo {commute} trips with Metro/bus or carpool; wear a sealed N95 mask.",
                "why_it_matters": "Tailpipe exhaust spikes curbside NO2 and ultrafine particles.",
                "impact_metric": "Saves ~2.4 kg CO2/day and lowers exposure by ~60%",
            },
            {
                "time_slot": "01:00 - 04:00 PM (Best Ventilation Window)",
                "action": "Cross-ventilate rooms for 15-20 minutes when sunlight lifts the smog layer.",
                "why_it_matters": "Flushes trapped indoor CO2 and cooking VOCs during the cleanest hours.",
                "impact_metric": "Improves indoor air freshness without heavy PM2.5 spike",
            },
            {
                "time_slot": "06:30 - 10:30 PM (Cooking & Sleep Prep)",
                "action": f"Use exhaust fan/lid while cooking ({cooking}); run wet mopping instead of dry sweeping.",
                "why_it_matters": "Dry brooming re-suspends settled PM10 dust; frying spikes indoor PM2.5 5x.",
                "impact_metric": "Reduces indoor bedroom PM2.5 by ~35-50%",
            },
        ],
        "indoor_air_hacks": [
            {
                "hack": "DIY Corsi-Rosenthal Box or HEPA + Damp Door Seals",
                "cost_level": "Low ($15-$40)",
                "effectiveness": "High (50-70% PM2.5 drop)",
                "how_to": "Tape a MERV-13 filter to a standard box fan and place rolled damp towels along door gaps.",
            },
            {
                "hack": "Wet Mopping Over Dry Sweeping",
                "cost_level": "Free",
                "effectiveness": "Medium (30% less indoor dust)",
                "how_to": "Use a damp microfiber mop daily so settled smog particulates do not re-enter the air.",
            },
            {
                "hack": "Zero-Combustion Indoor Rule",
                "cost_level": "Free",
                "effectiveness": "High (Eliminates indoor spikes)",
                "how_to": "Pause incense sticks, mosquito coils, and candles on high-AQI days; use liquid vaporizers or screens.",
            },
            {
                "hack": "Clean-Air Sleep Zone",
                "cost_level": "Low",
                "effectiveness": "High for 8-hour recovery",
                "how_to": "Concentrate filtration in the bedroom of sensitive members rather than trying to purify the whole house.",
            },
        ],
        "sustainable_alternatives": [
            {
                "current_habit": f"Daily {commute} commute",
                "greener_swap": "Public transit / carpool / 2-day hybrid work",
                "co2_saved_kg_week": 14.5,
                "pm25_reduction_pct": 35,
                "explanation": "Fewer internal combustion miles cut both local black carbon and urban heat.",
            },
            {
                "current_habit": f"Open-pan cooking on {cooking}",
                "greener_swap": "Electric induction / pressure cooker + lid + exhaust",
                "co2_saved_kg_week": 4.2,
                "pm25_reduction_pct": 45,
                "explanation": "Cuts cooking time by 40% and removes indoor NO2 combustion byproducts.",
            },
            {
                "current_habit": "Multiple small single-item deliveries",
                "greener_swap": "Consolidated weekly local/bulk shopping",
                "co2_saved_kg_week": 3.1,
                "pm25_reduction_pct": 12,
                "explanation": "Eliminates 4-6 two-wheeler/van urban trips per week.",
            },
        ],
        "impact_summary": {
            "weekly_co2_saved_kg": 21.8,
            "indoor_pm25_drop_pct": 52,
            "health_benefit_note": (
                f"Following these shifts cuts peak pollutant exposure for {sensitive} "
                "and removes roughly 1,130 kg of CO2 annually if sustained."
            ),
        },
        "engine_used": "Resilient Rule-Based Fallback",
    }


def generate_air_plan(
    profile: Dict[str, Any],
    aqi: Dict[str, Any],
    api_key: Optional[str],
) -> Dict[str, Any]:
    """Generate a structured, personalized Urban Air Quality Action Plan."""
    prompt = f"""
{SYSTEM_ROLE}

Analyze the live air telemetry and family profile below, then return ONLY valid JSON matching the exact schema.

LIVE TELEMETRY:
- City: {aqi['city']}
- US AQI: {aqi['us_aqi']} ({aqi['category']})
- PM2.5: {aqi['pm2_5']} ug/m3 | PM10: {aqi['pm10']} ug/m3 | NO2: {aqi['no2']} ug/m3 | Ozone: {aqi['ozone']} ug/m3

HOUSEHOLD PROFILE:
- Household Size: {profile['household_size']}
- Sensitive Members: {', '.join(profile['sensitive_groups']) or 'None'}
- Primary Commute: {profile['commute']}
- Cooking Fuel: {profile['cooking']}
- Air Purifier Available: {profile['has_purifier']}
- Budget Preference: {profile['budget']}

REQUIRED JSON SCHEMA:
{{
  "executive_summary": "2 concise sentences tailored to this city, AQI, and family.",
  "low_emission_routine": [
    {{
      "time_slot": "e.g., 06:30 - 09:30 AM",
      "action": "Specific daily action",
      "why_it_matters": "Short science-backed reason",
      "impact_metric": "Direct measurable health or emission impact"
    }}
  ],
  "indoor_air_hacks": [
    {{
      "hack": "Actionable hack title",
      "cost_level": "Free / Low / Medium",
      "effectiveness": "Estimated PM2.5 or VOC reduction",
      "how_to": "1-2 step practical instructions"
    }}
  ],
  "sustainable_alternatives": [
    {{
      "current_habit": "User's current habit",
      "greener_swap": "Realistic low-emission alternative",
      "co2_saved_kg_week": 10.5,
      "pm25_reduction_pct": 30,
      "explanation": "Direct impact explanation for family and neighborhood air"
    }}
  ],
  "impact_summary": {{
    "weekly_co2_saved_kg": 20.0,
    "indoor_pm25_drop_pct": 50,
    "health_benefit_note": "1-sentence direct health and climate takeaway"
  }}
}}
Provide 4 routine items, 4 indoor hacks, and 3 sustainable alternatives.
"""
    raw = _call_gemini(prompt, api_key, expect_json=True)
    if raw:
        try:
            parsed = _extract_json(raw)
            if "low_emission_routine" in parsed and "indoor_air_hacks" in parsed:
                parsed["engine_used"] = "Google Gemini GenAI"
                return parsed
        except Exception:
            pass

    return _build_fallback_plan(profile, aqi)


def answer_followup(
    question: str,
    profile: Dict[str, Any],
    aqi: Dict[str, Any],
    api_key: Optional[str],
) -> str:
    """Answer user follow-up questions grounded in live city AQI and profile."""
    prompt = f"""
{SYSTEM_ROLE}
Context: City={aqi['city']}, US AQI={aqi['us_aqi']} ({aqi['category']}), PM2.5={aqi['pm2_5']} ug/m3,
Household={profile['household_size']}, Sensitive={profile['sensitive_groups']},
Commute={profile['commute']}, Cooking={profile['cooking']}, Purifier={profile['has_purifier']}.

User question: {question}
Respond in 4-6 crisp bullet points with direct health/emission impact numbers where relevant.
"""
    reply = _call_gemini(prompt, api_key, expect_json=False)
    if reply:
        return reply.strip()

    return (
        f"Based on {aqi['city']}'s current US AQI of {aqi['us_aqi']} ({aqi['category']}):\n"
        f"- **Immediate step:** Prioritize indoor time during early morning and late evening smog peaks, and wear a snug N95 outdoors.\n"
        f"- **Indoor safety:** Keep windows closed when PM2.5 exceeds 75 ug/m3 and ventilate briefly between 1 PM and 4 PM.\n"
        f"- **Emission cut:** Shifting even 3 weekly {profile['commute'].lower()} trips to transit or carpooling cuts neighborhood NO2 and saves 8-15 kg CO2/week."
    )
