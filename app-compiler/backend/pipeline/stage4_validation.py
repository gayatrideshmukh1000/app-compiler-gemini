import json
import os
from dotenv import load_dotenv
load_dotenv()
import google.generativeai as genai
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.0-flash")
def validate_schema(schema: dict, design: dict) -> list:
    errors = []

    for key in ["ui", "api", "db", "auth"]:
        if key not in schema:
            errors.append(f"MISSING_KEY: Top-level key '{key}' is missing")

    if errors:
        return errors

    db_entities = {t["entity"] for t in schema.get("db", {}).get("tables", [])}

    for ep in schema.get("api", {}).get("endpoints", []):
        entity = ep.get("entity", "")
        if entity and entity not in db_entities:
            errors.append(f"MISMATCH: API endpoint for entity '{entity}' has no matching DB table")

    auth_roles = set(schema.get("auth", {}).get("roles", []))
    if not auth_roles:
        errors.append("MISSING_ROLES: No auth roles defined")

    for page in schema.get("ui", {}).get("pages", []):
        page_roles = set(page.get("access", []))
        invalid_roles = page_roles - auth_roles
        if invalid_roles:
            errors.append(f"INVALID_ROLES: Page '{page.get('name')}' references undefined roles: {invalid_roles}")

    for table in schema.get("db", {}).get("tables", []):
        col_names = [c["name"] for c in table.get("columns", [])]
        if "id" not in col_names:
            errors.append(f"MISSING_PK: Table '{table.get('name')}' has no 'id' column")

    paths = [ep.get("path", "") for ep in schema.get("api", {}).get("endpoints", [])]
    if not any("login" in p or "auth" in p for p in paths):
        errors.append("MISSING_LOGIN: No login/auth endpoint found in API")

    return errors


def repair_schema(schema: dict, errors: list, design: dict, intent: dict) -> dict:
    repair_prompt = f"""You are a schema repair engine.

The following schema has validation errors that must be fixed:

ERRORS:
{json.dumps(errors, indent=2)}

CURRENT SCHEMA:
{json.dumps(schema, indent=2)}

ORIGINAL DESIGN (for reference):
{json.dumps(design, indent=2)}

Fix ONLY what is broken. Return the complete corrected schema as valid JSON.
No markdown, no explanation — only the fixed JSON.

Key rules:
- API endpoint entities must match DB table entity names exactly.
- Auth roles must cover all roles referenced in UI pages.
- Every DB table must have an 'id' column.
- Include a login endpoint at POST /api/v1/auth/login.
"""

    response = client.models.generate_content(
    model="gemini-2.0-flash",
    contents=repair_prompt
)
    

    raw = response.text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    return json.loads(raw)


def validate_and_repair(schema: dict, design: dict, intent: dict, max_attempts: int = 2) -> dict:
    repair_attempts = 0
    all_errors = []

    for attempt in range(max_attempts + 1):
        errors = validate_schema(schema, design)

        if not errors:
            return {
                "schema": schema,
                "errors_found": all_errors,
                "repair_attempts": repair_attempts,
                "valid": True
            }

        all_errors.extend(errors)

        if attempt < max_attempts:
            schema = repair_schema(schema, errors, design, intent)
            repair_attempts += 1

    return {
        "schema": schema,
        "errors_found": all_errors,
        "repair_attempts": repair_attempts,
        "valid": False,
        "warning": "Some validation errors could not be auto-repaired"
    }
