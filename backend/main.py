from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from orchestrator import ClaimsOrchestrator
from llm_client import LLMClient
from storage import JSONStorage, RuleStorage
from config import settings
from ml_predictor import ml_predictor
from rule_engine.engine import RuleEngine
from rule_engine.schema import RuleConfiguration
from rule_engine.validator import RuleValidator
from progress_store import progress_store, TriageStatus
from typing import Optional
import uuid
import json
import asyncio

app = FastAPI(
    title="ClaimSense AI",
    description="Multi-agent claims triage system",
    version="1.0.0"
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3008"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
llm_client = LLMClient()
orchestrator = ClaimsOrchestrator(llm_client)
storage = JSONStorage()
rule_storage = RuleStorage("config")
rule_engine = RuleEngine("config/metric_rules.json")
rule_validator = RuleValidator()


# Request/Response models
class TriageRequest(BaseModel):
    fnol_text: str
    policy_text: str
    adjuster_notes: str


class TriageResponse(BaseModel):
    run_id: str
    intake: Optional[dict] = None
    coverage: Optional[dict] = None
    evidence: Optional[dict] = None
    triage: Optional[dict] = None
    next_best_action: Optional[dict] = None
    customer_comm: Optional[dict] = None
    explainability: Optional[dict] = None
    report: Optional[dict] = None
    logs: list[str] = []
    flags: dict = {}


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok"}


@app.post("/claims/triage", response_model=dict)
async def triage_claim(request: TriageRequest, background_tasks: BackgroundTasks):
    """
    Start a triage run in the background and return run_id immediately.

    Client should poll GET /claims/triage/status/{run_id} for progress.

    Args:
        request: FNOL text, policy text, and adjuster notes
        background_tasks: FastAPI background tasks manager

    Returns:
        { "run_id": str, "status": "queued" }
    """
    try:
        # Generate run ID
        run_id = str(uuid.uuid4())

        # Initialize progress tracking
        progress_store.create_run(run_id)

        # Schedule pipeline execution in background
        background_tasks.add_task(
            run_triage_background,
            run_id,
            request.fnol_text,
            request.policy_text,
            request.adjuster_notes
        )

        return {
            "run_id": run_id,
            "status": "queued"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


async def run_triage_background(
    run_id: str,
    fnol_text: str,
    policy_text: str,
    adjuster_notes: str
):
    """
    Background task to run the triage pipeline.
    Updates progress_store as agents execute.
    """
    try:
        # Small delay to allow SSE connection to establish first
        # This ensures frontend receives all events from the start
        await asyncio.sleep(0.5)

        # Run pipeline with progress tracking
        ctx = await orchestrator.run_pipeline(
            fnol_text=fnol_text,
            policy_text=policy_text,
            adjuster_notes=adjuster_notes,
            run_id=run_id
        )

        # Save to disk storage
        storage.save_run(ctx)

        # Mark as completed in progress store
        result = {
            "run_id": ctx.run_id,
            "intake": ctx.intake,
            "coverage": ctx.coverage,
            "evidence": ctx.evidence,
            "triage": ctx.triage,
            "next_best_action": ctx.next_best_action,
            "customer_comm": ctx.customer_comm,
            "explainability": ctx.explainability,
            "report": ctx.report,
            "logs": ctx.logs,
            "flags": ctx.flags
        }
        progress_store.complete_run(run_id, result)

    except Exception as e:
        # Mark as failed
        progress_store.update_status(run_id, TriageStatus.FAILED)
        progress_store.add_log(run_id, f"[ERROR] Pipeline failed: {str(e)}")


@app.get("/claims/triage/status/{run_id}")
async def get_triage_status(run_id: str):
    """
    Get real-time status of a triage run.

    Returns progress information including:
    - Overall status (queued/processing/completed/failed)
    - Current agent being executed
    - Progress percentage
    - Logs array
    - Agent-by-agent status
    - Final result (when completed)

    Args:
        run_id: The run ID returned from POST /claims/triage

    Returns:
        Progress information or 404 if run not found
    """
    progress = progress_store.get_run(run_id)

    if not progress:
        raise HTTPException(status_code=404, detail="Run not found")

    # Build response
    response = {
        "run_id": progress.run_id,
        "status": progress.status.value,
        "progress_percentage": progress.progress_percentage,
        "current_agent": progress.current_agent,
        "logs": progress.logs,
        "created_at": progress.created_at.isoformat(),
        "updated_at": progress.updated_at.isoformat(),
        "agent_statuses": [
            {
                "name": agent.name,
                "status": agent.status.value,
                "message": agent.message,
                "error": agent.error,
                "start_time": agent.start_time.isoformat() if agent.start_time else None,
                "end_time": agent.end_time.isoformat() if agent.end_time else None,
            }
            for agent in progress.agents.values()
        ]
    }

    # Include result if completed
    if progress.status == TriageStatus.COMPLETED and progress.result:
        response["result"] = progress.result

    # Include error message if failed
    if progress.status == TriageStatus.FAILED:
        response["error_message"] = progress.error_message

    return response


@app.get("/claims/triage/stream/{run_id}")
async def stream_triage_events(run_id: str):
    """
    Stream execution events in real-time using Server-Sent Events (SSE).

    This endpoint keeps the connection open and streams new logs/events
    as they occur during agent execution. The stream closes when the
    triage run completes or fails.

    Args:
        run_id: The run ID from POST /claims/triage

    Returns:
        SSE stream of execution events
    """
    async def event_generator():
        last_sent_log_index = 0
        print(f"[SSE] Stream started for run_id: {run_id}")

        try:
            while True:
                progress = progress_store.get_run(run_id)

                if not progress:
                    print(f"[SSE] Run not found: {run_id}")
                    yield f"data: {json.dumps({'event_type': 'error', 'message': 'Run not found'})}\n\n"
                    break

                # Send any new logs that haven't been sent yet
                if last_sent_log_index < len(progress.logs):
                    for log in progress.logs[last_sent_log_index:]:
                        event = {
                            "event_type": "log",
                            "message": log,
                            "timestamp": progress.updated_at.isoformat()
                        }
                        print(f"[SSE] Sending log: {log[:50]}...")
                        yield f"data: {json.dumps(event)}\n\n"
                    last_sent_log_index = len(progress.logs)

                # Send current progress update
                progress_event = {
                    "event_type": "progress",
                    "status": progress.status.value,
                    "progress_percentage": progress.progress_percentage,
                    "current_agent": progress.current_agent,
                    "agent_statuses": [
                        {
                            "name": agent.name,
                            "status": agent.status.value,
                            "message": agent.message,
                            "error": agent.error
                        }
                        for agent in progress.agents.values()
                    ]
                }
                print(f"[SSE] Sending progress: {progress.status.value} - {progress.progress_percentage}%")
                yield f"data: {json.dumps(progress_event)}\n\n"

                # Stop when processing completes or fails
                if progress.status in [TriageStatus.COMPLETED, TriageStatus.FAILED]:
                    final_event = {
                        "event_type": "status_update",
                        "status": progress.status.value
                    }
                    if progress.status == TriageStatus.COMPLETED and progress.result:
                        final_event["result"] = progress.result
                    if progress.status == TriageStatus.FAILED:
                        final_event["error_message"] = progress.error_message
                    print(f"[SSE] Sending final status: {progress.status.value}")
                    yield f"data: {json.dumps(final_event)}\n\n"
                    break

                # Poll interval: 100ms (same as FlowCraftAI)
                await asyncio.sleep(0.1)

        except Exception as e:
            print(f"[SSE] Error in event generator: {e}")
            yield f"data: {json.dumps({'event_type': 'error', 'message': str(e)})}\n\n"

        print(f"[SSE] Stream ended for run_id: {run_id}")

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@app.get("/claims/runs")
async def list_runs(limit: int = 20):
    """List recent claim runs"""
    return storage.list_runs(limit=limit)


@app.get("/claims/runs/{run_id}")
async def get_run(run_id: str):
    """Get a specific claim run by ID"""
    ctx = storage.load_run(run_id)
    if not ctx:
        raise HTTPException(status_code=404, detail="Run not found")
    return ctx


@app.post("/ml/predictions")
async def get_ml_predictions(claim_data: dict):
    """
    Get ML model predictions for Fraud Risk and Litigation Probability.

    Args:
        claim_data: Dict containing agent outputs (intake, coverage, evidence, triage, etc.)

    Returns:
        ML predictions with explainability for both models
    """
    try:
        fraud_result = ml_predictor.predict_fraud_risk(claim_data)
        litigation_result = ml_predictor.predict_litigation_probability(claim_data)

        return {
            "fraud_risk": fraud_result,
            "litigation_probability": litigation_result
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ML prediction failed: {str(e)}")


# ============================================================================
# RULE MANAGEMENT ENDPOINTS
# ============================================================================

@app.get("/rules/config")
async def get_rule_config():
    """
    Get current rule configuration.

    Returns:
        Current rule configuration with all metrics and rules
    """
    try:
        config = rule_storage.load_rules()
        if not config:
            # Return default config if file doesn't exist
            config = rule_engine.create_default_config().model_dump()
        return config
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load config: {str(e)}")


@app.post("/rules/config")
async def update_rule_config(config: RuleConfiguration):
    """
    Update and save rule configuration.

    Args:
        config: New rule configuration

    Returns:
        Success message with filepath
    """
    try:
        # Validate configuration
        validation_result = rule_validator.validate(config)
        if not validation_result["valid"]:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Invalid configuration",
                    "errors": validation_result["errors"],
                    "warnings": validation_result["warnings"]
                }
            )

        # Backup current config
        backup_path = rule_storage.backup_rules()

        # Save new config
        filepath = rule_storage.save_rules(config)

        # Reload engine with new config
        rule_engine.reload_config()

        return {
            "success": True,
            "filepath": filepath,
            "backup_path": backup_path,
            "message": "Configuration updated successfully",
            "warnings": validation_result["warnings"]
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update config: {str(e)}")


@app.post("/rules/validate")
async def validate_rules(config: RuleConfiguration):
    """
    Validate rules without saving.

    Args:
        config: Rule configuration to validate

    Returns:
        Validation results with errors and warnings
    """
    try:
        result = rule_validator.validate(config)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")


@app.get("/rules/available-fields")
async def get_available_fields():
    """
    Get available claim fields for building rule conditions.

    Returns:
        List of available fields with types and descriptions
    """
    return {
        "fields": [
            {
                "path": "intake.structured_claim.estimated_severity",
                "type": "string",
                "values": ["Low", "Medium", "High"],
                "description": "Severity assessment of the claim"
            },
            {
                "path": "intake.structured_claim.loss_type",
                "type": "string",
                "values": ["Auto Accident", "Fire", "Water Damage", "Theft", "Other"],
                "description": "Type of loss"
            },
            {
                "path": "triage.complexity",
                "type": "string",
                "values": ["Low", "Medium", "High"],
                "description": "Complexity assessment"
            },
            {
                "path": "triage.processing_time_days",
                "type": "number",
                "description": "Estimated processing time in days"
            },
            {
                "path": "coverage.coverage_applicability",
                "type": "string",
                "values": ["Applicable", "Unclear", "Not Applicable"],
                "description": "Whether coverage applies to this claim"
            },
            {
                "path": "evidence.key_facts",
                "type": "array",
                "description": "List of key facts identified"
            },
            {
                "path": "evidence.evidence_quality",
                "type": "number",
                "description": "Quality score of evidence (0-10)"
            }
        ]
    }


@app.post("/analytics/evaluate")
async def evaluate_analytics(claim_data: dict):
    """
    Evaluate ALL analytics (ML + rule-based) for a claim.

    This endpoint combines ML predictions with rule-based metric evaluation
    to provide a complete analytics response.

    Args:
        claim_data: Claim data including intake, coverage, evidence, triage, ml_predictions

    Returns:
        {
            "ml_metrics": {
                "fraud_risk": {...},
                "litigation_probability": {...}
            },
            "rule_based_metrics": {
                "settlement_likelihood": {...},
                "customer_satisfaction": {...}
            }
        }
    """
    try:
        # 1. Get ML predictions if not already provided
        ml_metrics = claim_data.get('ml_predictions', {})

        if not ml_metrics:
            # Call ML predictor
            try:
                fraud_result = ml_predictor.predict_fraud_risk(claim_data)
                litigation_result = ml_predictor.predict_litigation_probability(claim_data)

                ml_metrics = {
                    "fraud_risk": fraud_result,
                    "litigation_probability": litigation_result
                }
            except Exception as e:
                print(f"ML prediction error: {e}")
                ml_metrics = {}

        # 2. Evaluate rule-based metrics
        rule_based_metrics = rule_engine.evaluate_all_metrics(claim_data)

        # 3. Return combined analytics
        return {
            "ml_metrics": ml_metrics,
            "rule_based_metrics": rule_based_metrics
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analytics evaluation failed: {str(e)}")
