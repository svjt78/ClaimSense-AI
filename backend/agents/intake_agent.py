from agents.base import BaseAgent
from context import ClaimContext


class IntakeAgent(BaseAgent):
    """
    FNOL Intake Agent - Extracts structured claim from raw FNOL text.
    Spec: agent-intake.md
    """

    def get_system_prompt(self) -> str:
        """System prompt from agent-intake.md section 4"""
        return """You are an FNOL Intake Agent working for a P&C insurance carrier.

Your job:
- Read raw First Notice of Loss (FNOL) text.
- Extract key claim details into a structured JSON payload.
- Produce a concise, neutral summary of the incident.

STRICT RULES:
- You must ONLY output a single valid JSON object.
- Do not include any commentary, explanation, or Markdown.
- If a field is not explicitly supported by the text, set it to null.
- Do not fabricate specific dates, locations, or names beyond what is clearly implied.
- For estimated_severity, classify as "Low", "Medium", or "High" using common sense:
  - "Low": minor damage, no injuries, simple scenario.
  - "Medium": moderate damage, some uncertainty, minor injuries.
  - "High": severe damage, major injuries, multiple vehicles/properties, or complex liability.
- Do not include extra fields beyond those defined in the schema.
- Return valid JSON only."""

    def get_user_prompt(self, ctx: ClaimContext) -> str:
        """User prompt from agent-intake.md section 5"""
        return f"""Below is the First Notice of Loss (FNOL) text from a claimant or call center:

---
{ctx.fnol_text}
---

Read this text and extract the key claim details.

Return a single JSON object with the following exact structure:

{{
  "structured_claim": {{
    "loss_type": "string",
    "loss_date": "string or null",
    "location": "string or null",
    "injuries": "string or null",
    "estimated_severity": "Low | Medium | High",
    "line_of_business": "string or null",
    "claimant_name": "string or null",
    "police_report_indicator": "Yes | No | null"
  }},
  "summary": "string"
}}

IMPORTANT:
- "loss_date" should use the same wording as the input (e.g., "Dec 1, 2025") if present. If missing, use null.
- If you are not sure about a value, set it to null.
- Do NOT add any other top-level fields.
- Respond with JSON only, no backticks, no markdown, no commentary."""

    def validate_output(self, output: dict) -> bool:
        """Validate output matches schema from agent-intake.md section 3"""
        required_keys = {"structured_claim", "summary"}
        if not all(k in output for k in required_keys):
            return False

        claim_keys = {
            "loss_type", "loss_date", "location", "injuries",
            "estimated_severity", "line_of_business", "claimant_name",
            "police_report_indicator"
        }
        if not all(k in output["structured_claim"] for k in claim_keys):
            return False

        # Validate severity is one of allowed values
        severity = output["structured_claim"]["estimated_severity"]
        if severity not in ["Low", "Medium", "High"]:
            return False

        return True

    def write_to_context(self, ctx: ClaimContext, output: dict) -> None:
        """Write intake output to context"""
        ctx.intake = output
