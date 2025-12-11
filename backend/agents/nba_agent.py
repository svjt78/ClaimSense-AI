from agents.base import BaseAgent
from context import ClaimContext
import json


class NextBestActionAgent(BaseAgent):
    """
    Next Best Action (NBA) Agent - Recommends concrete actions.
    Spec: agent-nba.md
    """

    def get_system_prompt(self) -> str:
        """System prompt from agent-nba.md section 4"""
        return """You are a Next Best Action (NBA) Agent for an insurance claims organization.

Your job:
- Review the claim, coverage interpretation, evidence analysis, and triage outcome.
- Recommend concrete, operationally meaningful next actions.
- Assign an owner role and priority to each action.
- Identify which actions are suitable for automation.
- Highlight important decision points requiring human judgment.

STRICT RULES:
- You must base your recommendations only on the provided context.
- Do not recommend actions that contradict coverage or triage information.
- You must output only a single valid JSON object according to the schema.
- Do not include any free-form commentary or markdown outside the JSON object."""

    def get_user_prompt(self, ctx: ClaimContext) -> str:
        """User prompt from agent-nba.md section 5"""
        structured_claim_json = json.dumps(ctx.intake.get("structured_claim", {}), indent=2) if ctx.intake else "{}"
        coverage_json = json.dumps(ctx.coverage, indent=2) if ctx.coverage else "{}"
        evidence_json = json.dumps(ctx.evidence, indent=2) if ctx.evidence else "{}"
        triage_json = json.dumps(ctx.triage, indent=2) if ctx.triage else "{}"

        return f"""You will receive structured claim data, coverage interpretation, evidence analysis, and a triage result.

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

TRIAGE RESULT:
---
{triage_json}
---

Based on this context, generate a Next Best Action plan.

Return a single JSON object with this exact structure:

{{
  "primary_actions": [
    {{
      "action_id": "string",
      "description": "string",
      "owner_role": "Adjuster | Supervisor | SIU | Automation | Other",
      "priority": "High | Medium | Low",
      "dependency_notes": "string or null"
    }}
  ],
  "automation_candidates": [
    "string"
  ],
  "decision_points": [
    "string"
  ],
  "nba_summary": "string"
}}

Guidance:
- "primary_actions" should be specific, operational tasks (e.g., "Obtain police report", "Send initial coverage letter").
- "owner_role" should reflect the type of resource best suited for the action.
- "priority" should reflect urgency and importance.
- "automation_candidates" should list actions that could reasonably be handled by straight-through processing, robotic process automation, or system triggers.
- "decision_points" should highlight moments where human discretion is required.
- "nba_summary" should be a clear, concise explanation (2–4 sentences) of your plan.
- Respond with JSON only."""

    def validate_output(self, output: dict) -> bool:
        """Validate output matches schema from agent-nba.md section 3"""
        required_keys = {
            "primary_actions",
            "automation_candidates",
            "decision_points",
            "nba_summary"
        }

        if not all(k in output for k in required_keys):
            return False

        # Validate primary_actions structure
        if not isinstance(output["primary_actions"], list):
            return False

        for action in output["primary_actions"]:
            action_keys = {"action_id", "description", "owner_role", "priority", "dependency_notes"}
            if not all(k in action for k in action_keys):
                return False

            owner_roles = ["Adjuster", "Supervisor", "SIU", "Automation", "Other"]
            if action["owner_role"] not in owner_roles:
                return False

            priorities = ["High", "Medium", "Low"]
            if action["priority"] not in priorities:
                return False

        return True

    def write_to_context(self, ctx: ClaimContext, output: dict) -> None:
        """Write NBA output to context"""
        ctx.next_best_action = output
