"""Optional AI wording help for emails to applicants.

Only the candidate's name, the position and the reference number are sent to the API.
Output is validated; on any problem the caller falls back to the deterministic template.
The LLM never sees qualifications and never makes recruitment decisions.
"""
import logging
import re

import requests
from django.conf import settings

logger = logging.getLogger(__name__)
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
FORBIDDEN = re.compile(r"shortlist|selected|congratulations|reject|unfortunately|offer|salary|guarantee|interview", re.I)

SYSTEM = (
    "You write short, warm, professional acknowledgement emails for HexaClicks' recruitment team. "
    "Use ONLY the facts given. Do not mention or invent qualifications, experience, skills, timelines, "
    "salary, interviews or decisions. Do not promise any outcome. Plain text only, 90-140 words, "
    "start with 'Dear <name>,' and end with 'Best regards,' then 'HexaClicks Recruitment Team'. "
    "The email must state the application reference exactly as provided."
)


def ai_available():
    return bool(settings.GROQ_API_KEY)


def generate_ai_body(application):
    """Return a validated email body, or None if unavailable/invalid (caller then uses the template)."""
    if not ai_available():
        return None
    prompt = (
        f"Candidate name: {application.full_name}\nPosition applied for: {application.position}\n"
        f"Application reference: {application.application_reference}\n"
        "Write the acknowledgement email body confirming we received the application and that the "
        "recruitment team will review it."
    )
    try:
        resp = requests.post(
            GROQ_URL,
            headers={"Authorization": f"Bearer {settings.GROQ_API_KEY}"},
            json={
                "model": settings.GROQ_MODEL,
                "temperature": 0.3,
                "max_tokens": 350,
                "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}],
            },
            timeout=15,
        )
        resp.raise_for_status()
        text = resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as exc:  # network, auth, quota, malformed payload...
        logger.warning("Groq unavailable, using template: %s", exc.__class__.__name__)
        return None

    if (application.application_reference not in text or application.full_name.split()[0] not in text
            or FORBIDDEN.search(text) or len(text) > 1500):
        logger.warning("Groq output failed validation, using template")
        return None
    return text


POLISH_SYSTEM = (
    "You improve the wording of a recruitment email written by a HexaClicks HR team member. Keep every fact, "
    "date, placeholder in [square brackets], reference number and the decision exactly as written. Do not add "
    "promises, salary, timelines or new information. Keep it warm, clear and professional, similar length. "
    "Plain text only. Keep the greeting and the closing lines. Return only the email body."
)


def polish_body(application, body):
    """Reword HR's draft. Validated; returns None on any problem so the original draft is kept."""
    if not ai_available() or not body.strip():
        return None
    try:
        resp = requests.post(
            GROQ_URL, headers={"Authorization": f"Bearer {settings.GROQ_API_KEY}"},
            json={"model": settings.GROQ_MODEL, "temperature": 0.3, "max_tokens": 700,
                  "messages": [{"role": "system", "content": POLISH_SYSTEM}, {"role": "user", "content": body}]},
            timeout=20)
        resp.raise_for_status()
        text = resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as exc:
        logger.warning("AI polish unavailable: %s", exc.__class__.__name__)
        return None
    ref, first = application.application_reference, application.full_name.split()[0]
    if ref in body and ref not in text or first not in text or len(text) > 2500 or len(text) < 40:
        return None
    # decision words may only appear if HR already used them
    for word in FORBIDDEN.findall(text):
        if not re.search(re.escape(word), body, re.I):
            return None
    return text
