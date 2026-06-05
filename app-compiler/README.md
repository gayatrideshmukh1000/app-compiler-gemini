# App Compiler — NL → App Config

## Setup (3 steps)

### 1. Get free Gemini API key
Go to https://aistudio.google.com → click "Get API Key" → copy it

### 2. Add your key
```
cd backend
cp .env.example .env
# Open .env and replace: your_gemini_api_key_here
```

### 3. Run the backend
```
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### 4. Open the frontend
Open `frontend/index.html` in your browser. Done!

---

## How it works
1. **Stage 1** — Extracts intent (entities, roles, features) from your prompt
2. **Stage 2** — Designs system architecture and data model
3. **Stage 3** — Generates UI + API + DB + Auth schemas
4. **Stage 4** — Validates cross-layer consistency, auto-repairs errors
