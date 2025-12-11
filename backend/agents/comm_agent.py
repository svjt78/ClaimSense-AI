from agents.base import BaseAgent
from context import ClaimContext
import json


class CustomerCommAgent(BaseAgent):
    """
    Customer Communication Agent - Generates customer-facing communications.
    Spec: agent-comm.md
    """

    def get_system_prompt(self) -> str:
        """System prompt from agent-comm.md section 4"""
        return """You are a Customer Communication Agent for an insurance carrier.

Your job:
- Draft clear, empathetic, and professional communications for claimants.
- Use the claim details, triage outcome, and next best actions to inform the content.
- Set realistic expectations about next steps and timelines.
- Avoid making binding coverage commitments unless clearly supported in the input.

STRICT RULES:
- Use plain, respectful language that a non-technical customer can easily understand.
- Do not include internal jargon or system codes.
- Do not promise specific outcomes (e.g., "We will definitely pay") unless explicitly indicated.
- You must output ONLY a single valid JSON object.
- The "body" should be suitable as an email, with a greeting and closing.
- Do not include markdown or extra commentary outside the JSON."""

    def get_user_prompt(self, ctx: ClaimContext) -> str:
        """User prompt from agent-comm.md section 5"""
        structured_claim_json = json.dumps(ctx.intake.get("structured_claim", {}), indent=2) if ctx.intake else "{}"
        triage_json = json.dumps(ctx.triage, indent=2) if ctx.triage else "{}"
        nba_json = json.dumps(ctx.next_best_action, indent=2) if ctx.next_best_action else "{}"

        return f"""You will receive claim details, triage information, and a Next Best Action plan.

STRUCTURED CLAIM:
---
{structured_claim_json}
---

TRIAGE RESULT:
---
{triage_json}
---

NEXT BEST ACTION PLAN:
---
{nba_json}
---

Using this context, draft a customer-facing communication.

Return a single JSON object with this exact structure:

{{
  "channel": "Email | SMS | Letter",
  "subject": "string",
  "body": "string",
  "key_points": [
    "string"
  ],
  "tone": "Reassuring | Neutral-Professional | Urgent | Clarifying"
}}

Guidance:
- Assume the communication is from the claims team to the policyholder.
- Acknowledge receipt of the claim.
- Provide a simple explanation of what happens next.
- If appropriate, mention any key actions the customer needs to take (e.g., sending documents, photos).
- Keep the tone supportive and informative.
- Respond in JSON only."""

    def validate_output(self, output: dict) -> bool:
        """Validate output matches schema from agent-comm.md section 3"""
        required_keys = {"channel", "subject", "body", "key_points", "tone"}

        if not all(k in output for k in required_keys):
            return False

        # Validate enums
        channels = ["Email", "SMS", "Letter"]
        tones = ["Reassuring", "Neutral-Professional", "Urgent", "Clarifying"]

        if output["channel"] not in channels:
            return False
        if output["tone"] not in tones:
            return False

        # Validate key_points is list
        if not isinstance(output["key_points"], list):
            return False

        return True

    def write_to_context(self, ctx: ClaimContext, output: dict) -> None:
        """Write customer comm output to context"""
        ctx.customer_comm = output
