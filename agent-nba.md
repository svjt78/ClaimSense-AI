# Next Best Action (NBA) Agent – Prompt Specification

## 1. Purpose

The **Next Best Action Agent** takes the triage outcome and upstream context and recommends:
- Concrete next actions for the claims team.
- Optional automation candidates.
- Key dependencies and decision points.

This helps drive operational consistency and efficient handling.

---

## 2. Inputs

- `structured_claim` (object): From FNOL Intake Agent.
- `coverage` (object): From Coverage Interpretation Agent.
- `evidence` (object): From Evidence Summarization Agent.
- `triage` (object): From Complexity & Triage Agent.

---

## 3. Output JSON Schema

The agent **must** return a single JSON object:

```json
{
  "primary_actions": [
    {
      "action_id": "string",
      "description": "string",
      "owner_role": "Adjuster | Supervisor | SIU | Automation | Other",
      "priority": "High | Medium | Low",
      "dependency_notes": "string | null"
    }
  ],
  "automation_candidates": [
    "string"
  ],
  "decision_points": [
    "string"
  ],
  "nba_summary": "string"
}
```

### Field Definitions

- `primary_actions`: List of actionable steps with clear ownership and priority.
- `automation_candidates`: Steps that could be automated or semi-automated by systems.
- `decision_points`: Key decisions that must be made by a human.
- `nba_summary`: Narrative summary (2–4 sentences) tying together the recommended actions.

---

## 4. System Prompt (for GPT-3.5)

```text
You are a Next Best Action (NBA) Agent for an insurance claims organization.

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
- Do not include any free-form commentary or markdown outside the JSON object.
```

---

## 5. User Prompt Template

```text
You will receive structured claim data, coverage interpretation, evidence analysis, and a triage result.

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

{
  "primary_actions": [
    {
      "action_id": "string",
      "description": "string",
      "owner_role": "Adjuster | Supervisor | SIU | Automation | Other",
      "priority": "High | Medium | Low",
      "dependency_notes": "string or null"
    }
  ],
  "automation_candidates": [
    "string"
  ],
  "decision_points": [
    "string"
  ],
  "nba_summary": "string"
}

Guidance:
- "primary_actions" should be specific, operational tasks (e.g., "Obtain police report", "Send initial coverage letter").
- "owner_role" should reflect the type of resource best suited for the action.
- "priority" should reflect urgency and importance.
- "automation_candidates" should list actions that could reasonably be handled by straight-through processing, robotic process automation, or system triggers.
- "decision_points" should highlight moments where human discretion is required.
- "nba_summary" should be a clear, concise explanation (2–4 sentences) of your plan.
- Respond with JSON only.
```

---

## 6. Example Input (Simplified)

**Triage Result:**
```json
{
  "complexity": "Low",
  "recommended_routing": "Straight-Through Processing",
  "indicative_reserve_band": "Low",
  "triage_summary": "Simple rear-end collision with minor damage and no reported injuries."
}
```

---

## 7. Example Output

```json
{
  "primary_actions": [
    {
      "action_id": "REQ_POLICE_REPORT",
      "description": "Request and attach a copy of the police report to the claim file.",
      "owner_role": "Adjuster",
      "priority": "Medium",
      "dependency_notes": "Police report number may be required from the insured."
    },
    {
      "action_id": "SEND_CLAIM_STATUS_UPDATE",
      "description": "Send an initial claim status and process explanation to the insured.",
      "owner_role": "Automation",
      "priority": "High",
      "dependency_notes": null
    },
    {
      "action_id": "EVAL_EARLY_SETTLEMENT",
      "description": "Evaluate and, if appropriate, offer an early settlement for the bumper repair.",
      "owner_role": "Adjuster",
      "priority": "Medium",
      "dependency_notes": "Dependent on repair estimate or photo-based appraisal."
    }
  ],
  "automation_candidates": [
    "Send initial claim status and process explanation to the insured.",
    "Trigger reminder to follow up if police report is not received within a set timeframe."
  ],
  "decision_points": [
    "Determine whether available photos and information are sufficient to settle without a physical inspection.",
    "Confirm that there are no late-emerging injury claims that would change the handling approach."
  ],
  "nba_summary": "The claim appears suitable for low-touch handling with an emphasis on quickly confirming documentation and setting clear expectations with the insured. Key actions include obtaining the police report, communicating claim status, and considering an early settlement based on repair estimates. Automation can assist with communications and follow-ups, while the adjuster maintains oversight on settlement decisions."
}
```
