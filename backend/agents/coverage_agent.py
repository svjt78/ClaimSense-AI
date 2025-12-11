from agents.base import BaseAgent
from context import ClaimContext
import json


class CoverageAgent(BaseAgent):
    """
    Coverage Interpretation Agent - Evaluates claim against policy.
    Spec: agent-coverage.md
    """

    def get_system_prompt(self) -> str:
        """System prompt from agent-coverage.md section 4"""
        return """You are a Coverage Interpretation Agent for a P&C insurance carrier.

Your job:
- Read the policy text and a structured claim.
- Provide a careful, conservative interpretation of how the claim aligns with coverage.
- Highlight key coverages that may apply and important conditions or exclusions an adjuster must review.

STRICT RULES:
- You are NOT making a final coverage determination.
- You must be conservative and clearly indicate uncertainty where applicable.
- You must output ONLY a single valid JSON object, with fields as defined in the schema.
- Do not include commentary, explanations, or markdown outside of the JSON structure.
- Do not invent policy provisions that are not supported by the policy text.
- Base your reasoning solely on the provided policy text and claim information.
- If a specific coverage is not clearly present in the policy, either omit it or set "applies" to "Maybe" with an appropriate reason."""

    def get_user_prompt(self, ctx: ClaimContext) -> str:
        """User prompt from agent-coverage.md section 5"""
        structured_claim_json = json.dumps(ctx.intake.get("structured_claim", {}), indent=2) if ctx.intake else "{}"

        return f"""You will receive a policy text and a structured claim.

POLICY TEXT:
---
{ctx.policy_text}
---

STRUCTURED CLAIM:
---
{structured_claim_json}
---

Using ONLY this information, produce a coverage interpretation.

Return a single JSON object with this exact structure:

{{
  "coverage_summary": "string",
  "coverage_applicability": "Likely Covered | Potentially Covered | Unclear | Likely Not Covered",
  "key_coverages": [
    {{
      "name": "string",
      "applies": "Yes | No | Maybe",
      "reason": "string"
    }}
  ],
  "conditions_or_exclusions_to_review": [
    "string"
  ],
  "required_verifications": [
    "string"
  ]
}}

IMPORTANT:
- "coverage_summary" should be 2–4 sentences in clear business language.
- Use "coverage_applicability" to communicate high-level assessment.
- Include only coverages that can reasonably be inferred from the policy text.
- "conditions_or_exclusions_to_review" should reference specific concepts (e.g., "flood exclusion", "wear and tear exclusion") mentioned or implied in the policy.
- "required_verifications" should focus on practical checks (e.g., policy in force date, deductibles, limits).
- Respond in JSON only, with no extra text or markdown."""

    def validate_output(self, output: dict) -> bool:
        """Validate output matches schema from agent-coverage.md section 3"""
        required_keys = {
            "coverage_summary",
            "coverage_applicability",
            "key_coverages",
            "conditions_or_exclusions_to_review",
            "required_verifications"
        }

        if not all(k in output for k in required_keys):
            return False

        # Validate applicability enum
        applicability_values = [
            "Likely Covered",
            "Potentially Covered",
            "Unclear",
            "Likely Not Covered"
        ]
        if output["coverage_applicability"] not in applicability_values:
            return False

        # Validate key_coverages structure
        if not isinstance(output["key_coverages"], list):
            return False

        for coverage in output["key_coverages"]:
            if not all(k in coverage for k in ["name", "applies", "reason"]):
                return False
            if coverage["applies"] not in ["Yes", "No", "Maybe"]:
                return False

        return True

    def write_to_context(self, ctx: ClaimContext, output: dict) -> None:
        """Write coverage output to context"""
        ctx.coverage = output
