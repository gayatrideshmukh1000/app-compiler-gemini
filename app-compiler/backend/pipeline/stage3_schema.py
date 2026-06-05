import json
import os
from dotenv import load_dotenv
load_dotenv()
import google.generativeai as genai

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.0-flash")

SYSTEM_PROMPT = """
You are a schema generation engine.

Return ONLY valid JSON.
"""

def generate_schemas(design: dict, intent: dict) -> dict:

    prompt = f"""
{SYSTEM_PROMPT}

Intent:
{json.dumps(intent, indent=2)}

Design:
{json.dumps(design, indent=2)}
"""

    response = model.generate_content(prompt)

    raw = response.text.strip()

    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    return json.loads(raw.strip())