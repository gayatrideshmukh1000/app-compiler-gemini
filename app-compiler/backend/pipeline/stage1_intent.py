import json
import os
from dotenv import load_dotenv
load_dotenv()
import google.generativeai as genai

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.0-flash")

SYSTEM_PROMPT = """
You are an intent extraction engine for an app generation system.

Return ONLY valid JSON.
"""

def extract_intent(user_prompt: str) -> dict:

    if len(user_prompt.strip()) < 10:
        user_prompt += " build a basic CRUD web application"

    prompt = f"""
{SYSTEM_PROMPT}

Extract intent from:

{user_prompt}
"""

    response = model.generate_content(prompt)

    raw = response.text.strip()

    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    result = json.loads(raw.strip())

    if not result.get("entities"):
        result["entities"] = ["User"]

    if not result.get("roles"):
        result["roles"] = ["admin", "user"]

    return result