"""
scoring.py
Hybrid lead scoring: fast rule-based signals + LLM-based intent analysis.

Requires an OPENAI_API_KEY environment variable.
Get one at https://platform.openai.com/api-keys
"""
import os
import json
from openai import OpenAI

_client = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    return _client

# Rule-based points are fast, free, and don't need an API call.
# They cover roughly 40 of the 100 possible points.
COMPANY_SIZE_POINTS = {
    "1-10": 5,
    "11-50": 10,
    "51-200": 15,
    "201-1000": 20,
    "1000+": 15,  # very large companies often mean longer sales cycles
}

SOURCE_POINTS = {
    "Referral": 20,
    "Webinar Signup": 15,
    "Cold Email Reply": 15,
    "Website Form": 10,
    "LinkedIn Ad": 8,
    "Google Ads": 8,
}


def rule_based_score(lead: dict) -> int:
    score = 0
    score += COMPANY_SIZE_POINTS.get(lead.get("company_size"), 5)
    score += SOURCE_POINTS.get(lead.get("source"), 5)
    return score  # max ~40 points


def llm_intent_score(message: str) -> dict:
    """
    Uses an LLM to read the lead's message and return an intent score (0-60)
    plus a one-line reason. This is where the "AI" part earns its keep —
    a keyword search can't tell urgency and budget signals apart from noise.
    """
    prompt = f"""You are a sales operations assistant. Read this inbound lead message and rate buying intent from 0 to 60, where:
- 0-15: no real intent signal, just browsing
- 16-35: some interest, not urgent, still evaluating
- 36-60: strong intent, urgency, budget or timeline signals

Message: "{message}"

Respond ONLY with valid JSON in this exact format, no other text:
{{"score": <int>, "reason": "<one short sentence>"}}"""

    response = _get_client().chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=150,
        messages=[{"role": "user", "content": prompt}],
    )

    raw_text = response.choices[0].message.content.strip()
    raw_text = raw_text.replace("```json", "").replace("```", "").strip()

    try:
        result = json.loads(raw_text)
    except json.JSONDecodeError:
        result = {"score": 0, "reason": "Could not parse model response"}

    return result


def classify_tier(total_score: int) -> str:
    if total_score >= 70:
        return "HOT"
    elif total_score >= 40:
        return "WARM"
    else:
        return "COLD"


def score_lead(lead: dict) -> dict:
    rule_score = rule_based_score(lead)
    intent = llm_intent_score(lead["message"])
    total_score = rule_score + intent.get("score", 0)

    return {
        **lead,
        "rule_score": rule_score,
        "intent_score": intent.get("score", 0),
        "intent_reason": intent.get("reason", ""),
        "total_score": total_score,
        "tier": classify_tier(total_score),
    }
