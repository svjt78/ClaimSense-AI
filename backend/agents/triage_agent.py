from agents.base import BaseAgent
from context import ClaimContext
import json


class TriageAgent(BaseAgent):
    """
    Complexity & Triage Agent - Classifies claim complexity and routing.
    Spec: agent-triage.md
    """

    def get_system_prompt(self) -> str:
        """System prompt from agent-triage.md section 4"""
        return """You are a Complexity & Triage Agent for an insurance claims organization.

Your job:
- Review the intake data, coverage interpretation, and evidence summary.
- Classify the claim into a complexity band: Low, Medium, or High.
- Recommend a routing path: Straight-Through Processing, Fast Track Adjuster, Standard Adjuster, Senior Adjuster, or SIU Review.
- Suggest an indicative reserve band: Very Low, Low, Medium, High, or Very High.
- Explain the key drivers in concise bullet-like text.

STRICT RULES:
- You must ONLY use the information provided.
- Do NOT make legal or binding coverage decisions.
- Be conservative: if uncertainty is high, lean towards higher complexity and more careful routing.
- Output ONLY a single valid JSON object following the schema.
- Do not include any other text, comments, or markdown."""

    def get_user_prompt(self, ctx: ClaimContext) -> str:
        """User prompt from agent-triage.md section 5"""
        structured_claim_json = json.dumps(ctx.intake.get("structured_claim", {}), indent=2) if ctx.intake else "{}"
        coverage_json = json.dumps(ctx.coverage, indent=2) if ctx.coverage else "{}"
        evidence_json = json.dumps(ctx.evidence, indent=2) if ctx.evidence else "{}"

        return f"""You will receive structured claim data, coverage interpretation, and evidence analysis.

STRUCTURED CLAIM:
---
{structured_claim_json}
---

COVERAGE INTERPRETATION:
---
{coverage_json}
---

EVIDENCE ANALYSIS:
---
{evidence_json}
---

Based on this information, perform a triage assessment.

Return a single JSON object with this exact structure:

{{
  "complexity": "Low | Medium | High",
  "recommended_routing": "Straight-Through Processing | Fast Track Adjuster | Standard Adjuster | Senior Adjuster | SIU Review",
  "indicative_reserve_band": "Very Low | Low | Medium | High | Very High",
  "key_drivers": [
    "string"
  ],
  "triage_summary": "string"
}}

Guidance:
- Complexity "Low": clear fact pattern, minor damage, low dispute potential, simple coverage.
- Complexity "Medium": moderate damage, some uncertainty, potential injuries, or coverage nuances.
- Complexity "High": severe losses, injuries, multi-party disputes, or significant coverage/causation questions.
- For "recommended_routing", align with operational sense (e.g., minor clear claims may go to Straight-Through or Fast Track; suspicious or high-severity claims may go to Senior Adjuster or SIU Review).
- "indicative_reserve_band" should correlate loosely with expected cost magnitude and complexity.
- "key_drivers" should list the specific factors leading to your decision.
- "triage_summary" should be a short paragraph (2–4 sentences) in clear business language.
- Respond with JSON only, no extra text."""

    def validate_output(self, output: dict) -> bool:
        """Validate output matches schema from agent-triage.md section 3"""
        required_keys = {
            "complexity",
            "recommended_routing",
            "indicative_reserve_band",
            "key_drivers",
            "triage_summary"
        }

        if not all(k in output for k in required_keys):
            return False

        # Validate enums
        complexity_values = ["Low", "Medium", "High"]
        routing_values = [
            "Straight-Through Processing",
            "Fast Track Adjuster",
            "Standard Adjuster",
            "Senior Adjuster",
            "SIU Review"
        ]
        reserve_values = ["Very Low", "Low", "Medium", "High", "Very High"]

        if output["complexity"] not in complexity_values:
            return False
        if output["recommended_routing"] not in routing_values:
            return False
        if output["indicative_reserve_band"] not in reserve_values:
            return False

        return True

    def write_to_context(self, ctx: ClaimContext, output: dict) -> None:
        """Write triage output to context"""
        ctx.triage = output
