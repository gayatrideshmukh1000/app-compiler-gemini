import time
import traceback

from pipeline.stage1_intent import extract_intent
from pipeline.stage2_design import generate_system_design
from pipeline.stage3_schema import generate_schemas
from pipeline.stage4_validation import validate_and_repair


def run_pipeline(user_prompt: str) -> dict:
    """
    Main pipeline: natural language → validated executable app config.
    Runs 4 stages sequentially, with validation + repair at the end.
    """
    start_time = time.time()
    stage_timings = {}

    try:
        # ── Stage 1: Intent Extraction ──────────────────────────────────
        t0 = time.time()
        intent = extract_intent(user_prompt)
        stage_timings["stage1_intent_ms"] = int((time.time() - t0) * 1000)

        # ── Stage 2: System Design ───────────────────────────────────────
        t0 = time.time()
        design = generate_system_design(intent)
        stage_timings["stage2_design_ms"] = int((time.time() - t0) * 1000)

        # ── Stage 3: Schema Generation ───────────────────────────────────
        t0 = time.time()
        schema = generate_schemas(design, intent)
        stage_timings["stage3_schema_ms"] = int((time.time() - t0) * 1000)

        # ── Stage 4: Validation + Repair ─────────────────────────────────
        t0 = time.time()
        validation_result = validate_and_repair(schema, design, intent, max_attempts=2)
        stage_timings["stage4_validation_ms"] = int((time.time() - t0) * 1000)

        total_ms = int((time.time() - start_time) * 1000)

        return {
            "success": True,
            "output": {
                "intent": intent,
                "design": design,
                "schema": validation_result["schema"]
            },
            "metadata": {
                "total_latency_ms": total_ms,
                "stage_timings": stage_timings,
                "assumptions": intent.get("assumptions", []),
                "valid": validation_result["valid"],
                "repair_attempts": validation_result["repair_attempts"],
                "errors_found": validation_result.get("errors_found", []),
                "warning": validation_result.get("warning")
            }
        }

    except Exception as e:
        total_ms = int((time.time() - start_time) * 1000)
        return {
            "success": False,
            "error": str(e),
            "trace": traceback.format_exc(),
            "metadata": {
                "total_latency_ms": total_ms,
                "stage_timings": stage_timings
            }
        }
