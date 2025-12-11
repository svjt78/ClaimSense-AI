from pydantic import BaseModel, Field
from typing import Any, Optional
from datetime import datetime


class ClaimContext(BaseModel):
    """
    Shared context object that flows through all agents.
    Each agent reads from it and writes its output back.
    """
    # Input fields
    fnol_text: str = Field(..., description="Raw First Notice of Loss text")
    policy_text: str = Field(..., description="Policy wording or declarations")
    adjuster_notes: str = Field(..., description="Adjuster notes and evidence text")

    # Agent outputs (populated sequentially)
    intake: Optional[dict] = None
    coverage: Optional[dict] = None
    evidence: Optional[dict] = None
    triage: Optional[dict] = None
    next_best_action: Optional[dict] = None
    customer_comm: Optional[dict] = None
    explainability: Optional[dict] = None  # Detailed explanations from ExplainabilityAgent
    report: Optional[dict] = None  # Consolidated report from ReportAgent

    # Metadata
    logs: list[str] = Field(default_factory=list)
    flags: dict[str, Any] = Field(default_factory=dict)
    run_id: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "fnol_text": "I was rear-ended at a stoplight...",
                "policy_text": "This auto policy provides collision coverage...",
                "adjuster_notes": "Photos show minor bumper damage..."
            }
        }
