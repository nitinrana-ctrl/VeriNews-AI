import os

import streamlit as st
from dotenv import load_dotenv
from google import genai

load_dotenv()

DEFAULT_MODEL = "gemini-3.5-flash"


def _setting(name):
    """Read from the environment (.env), then from Streamlit secrets."""
    value = os.getenv(name)
    if value:
        return value
    try:
        return st.secrets.get(name)
    except Exception:  # no secrets file
        return None


BACKUP_MODELS = "gemini-3.5-flash-lite,gemini-3.8-flash"


def _split(value):
    return [v.strip() for v in (value or "").split(",") if v.strip()]


def keys_and_models():
    keys = _split(_setting("GEMINI_API_KEY")) + _split(_setting("GEMINI_API_KEYS"))
    models = [_setting("GEMINI_MODEL") or DEFAULT_MODEL]
    models += _split(_setting("GEMINI_FALLBACK_MODELS") or BACKUP_MODELS)
    return list(dict.fromkeys(keys)), list(dict.fromkeys(models))


def _generate(prompt):
    """Try each model with each key until one answers."""
    keys, models = keys_and_models()
    if not keys:
        return "⚠️ GEMINI_API_KEY is not set. Add it to your .env file."
    code = None
    for model in models:
        for number, key in enumerate(keys, 1):
            try:
                client = genai.Client(api_key=key, http_options={"timeout": 30000})
                response = client.models.generate_content(model=model, contents=prompt)
                if response.text:
                    return response.text.strip()
                code = None
            except Exception as e:
                code = getattr(e, "code", None)
                print(f"Gemini failed: {model}, key {number}: {code or type(e).__name__}")
                if code == 404:  # model unavailable: other keys will not help
                    break
    reason = {
        400: "the request or API key was rejected",
        403: "the API key does not have access",
        404: "the models are not available",
        429: "the usage limit was reached",
        503: "the service is busy",
    }.get(code, "the request failed")
    return f"⚠️ Gemini AI error on all keys and models: {reason}."


def generate_fake_headline(topic, tone):
    prompt = f"""
Generate a fictional fake news headline.

Topic: {topic}
Tone: {tone}

Rules:
- Make it realistic and attention-grabbing.
- Keep it under 20 words.
- Return only the headline.
"""

    return _generate(prompt)


def generate_fake_article(topic, tone):
    prompt = f"""
Generate a fictional fake news article.

Topic: {topic}
Tone: {tone}

Rules:
- Around 150–200 words.
- Make it sound like a newspaper article.
- Do not include any disclaimer.
"""

    return _generate(prompt)
