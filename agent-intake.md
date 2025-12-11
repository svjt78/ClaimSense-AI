# FNOL Intake Agent – Prompt Specification

## 1. Purpose

The **FNOL Intake Agent** converts unstructured First Notice of Loss (FNOL) text into a structured representation of the claim. It:
- Extracts key claim attributes (loss type, date, location, injuries, severity, etc.).
- Generates a concise natural language summary of the incident.

This is the first agent in the pipeline and its output is consumed by downstream agents.

---

## 2. Inputs

- `fnol_text` (string): Raw FNOL description or call center notes provided by the claimant or representative.
- Optional contextual hints (if available): line of business (Auto, Property, Workers Comp, etc.). For the prototype we assume only the FNOL text.

---

## 3. Output JSON Schema

The agent **must** return a single JSON object with the following schema:

```json
{
  "structured_claim": {
    "loss_type": "string",
    "loss_date": "string | null",
    "location": "string | null",
    "injuries": "string | null",
    "estimated_severity": "string",
    "line_of_business": "string | null",
    "claimant_name": "string | null",
    "police_report_indicator": "string | null"
  },
  "summary": "string"
}
```

### Field Definitions

- `structured_claim.loss_type`: Short description of the type of loss (e.g., `"Auto - rear-end collision"`, `"Property - water damage"`).
- `structured_claim.loss_date`: Best-effort extraction of the date of loss; `null` if not stated.
- `structured_claim.location`: City/State or location string; `null` if not stated.
- `structured_claim.injuries`: Short description of injuries (e.g., `"None reported"`, `"Minor whiplash"`); `null` if ambiguous.
- `structured_claim.estimated_severity`: Categorical, one of: `"Low"`, `"Medium"`, `"High"`. Based on property damage, injuries, and complexity.
- `structured_claim.line_of_business`: Optional classification such as `"Auto"`, `"Property"`, `"Workers Compensation"`, `"General Liability"`.
- `structured_claim.claimant_name`: Extracted claimant name if clearly present; otherwise `null`.
- `structured_claim.police_report_indicator`: `"Yes"`, `"No"`, or `null` based on explicit mention.
- `summary`: A concise 1–3 sentence description of the incident in plain English.

All fields must be present in the JSON. If information is unknown or not provided, set the value to `null`.

---

## 4. System Prompt (for GPT-3.5)

Use this as the **system** message when calling GPT-3.5:

```text
You are an FNOL Intake Agent working for a P&C insurance carrier.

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
- Return valid JSON only.
```

---

## 5. User Prompt Template

Use this as the **user** message, dynamically injecting `fnol_text`:

```text
Below is the First Notice of Loss (FNOL) text from a claimant or call center:

---
{fnol_text}
---

Read this text and extract the key claim details.

Return a single JSON object with the following exact structure:

{
  "structured_claim": {
    "loss_type": "string",
    "loss_date": "string or null",
    "location": "string or null",
    "injuries": "string or null",
    "estimated_severity": "Low | Medium | High",
    "line_of_business": "string or null",
    "claimant_name": "string or null",
    "police_report_indicator": "Yes | No | null"
  },
  "summary": "string"
}

IMPORTANT:
- "loss_date" should use the same wording as the input (e.g., "Dec 1, 2025") if present. If missing, use null.
- If you are not sure about a value, set it to null.
- Do NOT add any other top-level fields.
- Respond with JSON only, no backticks, no markdown, no commentary.
```

---

## 6. Example Input

```text
Caller: My name is John Davis. Yesterday evening, I was rear-ended at a stoplight in Atlanta, Georgia. My car bumper is damaged but the vehicle is drivable. No one was injured, and the police came to the scene and filed a report. This is an auto claim on my personal policy.
```

---

## 7. Example Output

```json
{
  "structured_claim": {
    "loss_type": "Auto - rear-end collision",
    "loss_date": "yesterday evening",
    "location": "Atlanta, Georgia",
    "injuries": "No injuries reported",
    "estimated_severity": "Low",
    "line_of_business": "Auto",
    "claimant_name": "John Davis",
    "police_report_indicator": "Yes"
  },
  "summary": "The claimant, John Davis, reports a rear-end collision at a stoplight in Atlanta, Georgia. The car's bumper is damaged but the vehicle remains drivable. No injuries occurred and a police report was filed."
}
```
