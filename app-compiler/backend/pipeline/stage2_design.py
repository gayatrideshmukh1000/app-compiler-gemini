import json
import os
from dotenv import load_dotenv
load_dotenv()
import google.generativeai as genai

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.0-flash")

SYSTEM_PROMPT = """
You are a system architecture designer.

Return ONLY valid JSON.
"""

def generate_system_design(intent: dict) -> dict:

    prompt = f"""
{SYSTEM_PROMPT}

Intent:

{json.dumps(intent, indent=2)}
"""

    response = model.generate_content(prompt)

    raw = response.text.strip()

    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    result = json.loads(raw.strip())

    entity_names = [e["entity"] for e in result.get("data_model", [])]

    if "User" not in entity_names:
        result["data_model"].insert(
            0,
            {
                "entity": "User",
                "fields": [
                    {
                        "name": "id",
                        "type": "uuid",
                        "required": True,
                        "unique": True
                    }
                ],
                "relations": []
            }
        )

    return result