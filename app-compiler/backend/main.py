from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv
import json
import os

load_dotenv()

from pipeline.orchestrator import run_pipeline

app = FastAPI(title="App Compiler API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateRequest(BaseModel):
    prompt: str


class EvalRequest(BaseModel):
    prompts: list[str]


@app.post("/generate")
async def generate(req: GenerateRequest):
    """Main endpoint: natural language → app config."""
    if not req.prompt or len(req.prompt.strip()) == 0:
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")

    result = run_pipeline(req.prompt)
    return result


@app.post("/evaluate")
async def evaluate(req: EvalRequest):
    """Run multiple prompts and return metrics."""
    if not req.prompts:
        raise HTTPException(status_code=400, detail="No prompts provided")

    results = []
    success_count = 0
    total_retries = 0
    failure_types = {}

    for prompt in req.prompts:
        result = run_pipeline(prompt)
        success = result.get("success", False) and result.get("metadata", {}).get("valid", False)

        if success:
            success_count += 1

        retries = result.get("metadata", {}).get("repair_attempts", 0)
        total_retries += retries

        errors = result.get("metadata", {}).get("errors_found", [])
        for err in errors:
            etype = err.split(":")[0] if ":" in err else "UNKNOWN"
            failure_types[etype] = failure_types.get(etype, 0) + 1

        results.append({
            "prompt": prompt[:80] + "..." if len(prompt) > 80 else prompt,
            "success": success,
            "repair_attempts": retries,
            "latency_ms": result.get("metadata", {}).get("total_latency_ms", 0),
            "errors": errors
        })

    return {
        "summary": {
            "total": len(req.prompts),
            "success_count": success_count,
            "success_rate": f"{round(success_count / len(req.prompts) * 100, 1)}%",
            "total_repair_attempts": total_retries,
            "avg_retries_per_request": round(total_retries / len(req.prompts), 2),
            "failure_types": failure_types
        },
        "results": results
    }


@app.get("/health")
async def health():
    return {"status": "ok", "api_key_set": bool(os.getenv("ANTHROPIC_API_KEY"))}


# Serve frontend
if os.path.exists("../frontend"):
    app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")
