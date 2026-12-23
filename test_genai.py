"""Check every key and model:  python test_genai.py"""
from google import genai

from generator import keys_and_models

if __name__ == "__main__":
    keys, models = keys_and_models()
    if not keys:
        raise SystemExit("Set GEMINI_API_KEY in .env first.")
    for model in models:
        for number, key in enumerate(keys, 1):
            try:
                genai.Client(api_key=key).models.generate_content(model=model, contents="Say OK.")
                print(f"WORKS  {model}  key {number}")
            except Exception as e:
                print(f"FAILS  {model}  key {number}: {getattr(e, 'code', type(e).__name__)}")
