from agents.base import BaseAgent
from context import ClaimContext
import json


class EvidenceAgent(BaseAgent):
    """
    Evidence Summarization Agent - Analyzes adjuster notes and evidence.
    Spec: agent-evidence.md
    """

    def get_system_prompt(self) -> str:
        """System prompt from agent-evidence.md section 4"""
        return """You are an Evidence Summarization Agent for an insurance claims organization.

Your job:
- Read adjuster notes and other evidence descriptions.
- Identify the key facts that are supported by the text.
- Identify what important information is missing or unclear.
- Identify any inconsistencies or potential risk indicators.
- Provide a concise narrative summary.

STRICT RULES:
- You must only use information that appears in the text provided.
- Do not fabricate details that are not supported.
- If you suspect a risk or inconsistency, phrase it cautiously (e.g., "There may be a discrepancy between X and Y").
- Output ONLY a single valid JSON object with the fields defined in the schema.
- Do not include any additional commentary or markdown outside the JSON."""

    def get_user_prompt(self, ctx: ClaimContext) -> str:
        """User prompt from agent-evidence.md section 5"""
        structured_claim_json = json.dumps(ctx.intake.get("structured_claim", {}), indent=2) if ctx.intake else "{}"

        return f"""You will receive a structured claim (for context) and adjuster notes/evidence text.

STRUCTURED CLAIM (for context, may be partial):
---
{structured_claim_json}
---

ADJUSTER NOTES AND EVIDENCE TEXT:
---
{ctx.adjuster_notes}
---

From this information, produce an evidence analysis.

Return a single JSON object with this exact structure:

{{
  "key_facts": [
    "string"
  ],
  "missing_information": [
    "string"
  ],
  "potential_inconsistencies_or_risks": [
    "string"
  ],
  "overall_evidence_summary": "string"
}}

Guidance:
- "key_facts" should capture the most important concrete observations.
- "missing_information" should list questions that a claims professional would reasonably want answered.
- "potential_inconsistencies_or_risks" should mention any discrepancies, unusual patterns, or risk signals.
- "overall_evidence_summary" should be a concise paragraph (2–4 sentences) in neutral business language.
- Respond in JSON only, with no extra text or markdown."""

    def validate_output(self, output: dict) -> bool:
        """Validate output matches schema from agent-evidence.md section 3"""
        required_keys = {
            "key_facts",
            "missing_information",
            "potential_inconsistencies_or_risks",
            "overall_evidence_summary"
        }

        if not all(k in output for k in required_keys):
            return False

        # All list fields must be lists
        for key in ["key_facts", "missing_information", "potential_inconsistencies_or_risks"]:
            if not isinstance(output[key], list):
                return False

        # Summary must be string
        if not isinstance(output["overall_evidence_summary"], str):
            return False

        return True

    def write_to_context(self, ctx: ClaimContext, output: dict) -> None:
        """Write evidence output to context"""
        ctx.evidence = output
