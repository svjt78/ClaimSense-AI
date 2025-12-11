# Coverage Interpretation Agent – Prompt Specification

## 1. Purpose

The **Coverage Interpretation Agent** evaluates the claim against the provided policy text and returns:
- A concise coverage interpretation.
- Key flags and checks needed by an adjuster.

It does not make binding coverage decisions; instead, it provides a reasoned, human-readable interpretation.

---

## 2. Inputs

- `policy_text` (string): Policy wording, summary, or declarations relevant to this claim.
- `structured_claim` (object): Output from the FNOL Intake Agent, including core attributes like loss type, date, location, injuries, and line of business.

---

## 3. Output JSON Schema

The agent **must** return a single JSON object with this schema:

```json
{
  "coverage_summary": "string",
  "coverage_applicability": "Likely Covered | Potentially Covered | Unclear | Likely Not Covered",
  "key_coverages": [
    {
      "name": "string",
      "applies": "Yes | No | Maybe",
      "reason": "string"
    }
  ],
  "conditions_or_exclusions_to_review": [
    "string"
  ],
  "required_verifications": [
    "string"
  ]
}
```

### Field Definitions

- `coverage_summary`: Plain-language summary of how the loss appears to align with the policy.
- `coverage_applicability`: High-level coverage assessment.
- `key_coverages`: List of coverages relevant to the claim and whether they likely apply.
- `conditions_or_exclusions_to_review`: List of specific policy clauses that should be checked (e.g., “water back-up exclusion”, “intentional acts exclusion”).
- `required_verifications`: Practical checks for the adjuster (e.g., “Confirm policy active on loss_date”, “Verify deductible amount”).

If something is not derivable from the text, omit that item from lists or make the reason conservative.

---

## 4. System Prompt (for GPT-3.5)

```text
You are a Coverage Interpretation Agent for a P&C insurance carrier.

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
- If a specific coverage is not clearly present in the policy, either omit it or set "applies" to "Maybe" with an appropriate reason.
```

---

## 5. User Prompt Template

```text
You will receive a policy text and a structured claim.

POLICY TEXT:
---
{policy_text}
---

STRUCTURED CLAIM:
---
{structured_claim_json}
---

Using ONLY this information, produce a coverage interpretation.

Return a single JSON object with this exact structure:

{
  "coverage_summary": "string",
  "coverage_applicability": "Likely Covered | Potentially Covered | Unclear | Likely Not Covered",
  "key_coverages": [
    {
      "name": "string",
      "applies": "Yes | No | Maybe",
      "reason": "string"
    }
  ],
  "conditions_or_exclusions_to_review": [
    "string"
  ],
  "required_verifications": [
    "string"
  ]
}

IMPORTANT:
- "coverage_summary" should be 2–4 sentences in clear business language.
- Use "coverage_applicability" to communicate high-level assessment.
- Include only coverages that can reasonably be inferred from the policy text.
- "conditions_or_exclusions_to_review" should reference specific concepts (e.g., "flood exclusion", "wear and tear exclusion") mentioned or implied in the policy.
- "required_verifications" should focus on practical checks (e.g., policy in force date, deductibles, limits).
- Respond in JSON only, with no extra text or markdown.
```

---

## 6. Example Input (Simplified)

**Policy Text (excerpt):**
```text
This auto policy provides collision coverage for direct physical loss to the insured vehicle caused by collision with another vehicle or object, subject to a $500 deductible. Coverage applies only when the policy is in force as of the date of loss. Exclusions include intentional damage, racing, and use of the vehicle for hire.
```

**Structured Claim (from Intake Agent):**
```json
{
  "loss_type": "Auto - rear-end collision",
  "loss_date": "Dec 1, 2025",
  "location": "Atlanta, Georgia",
  "injuries": "No injuries reported",
  "estimated_severity": "Low",
  "line_of_business": "Auto",
  "claimant_name": "John Davis",
  "police_report_indicator": "Yes"
}
```

---

## 7. Example Output

```json
{
  "coverage_summary": "The described loss appears to fall under collision coverage for physical damage to the insured vehicle resulting from a rear-end impact. Coverage would likely be subject to the stated deductible and applicable limits, assuming the policy was in force on the reported date of loss.",
  "coverage_applicability": "Likely Covered",
  "key_coverages": [
    {
      "name": "Collision Coverage",
      "applies": "Yes",
      "reason": "The incident involves a rear-end collision causing damage to the insured vehicle, which aligns with the collision coverage description."
    }
  ],
  "conditions_or_exclusions_to_review": [
    "Confirm that no exclusion related to intentional damage or racing applies.",
    "Confirm that the vehicle was not being used for hire at the time of loss."
  ],
  "required_verifications": [
    "Verify that the policy was active on Dec 1, 2025.",
    "Confirm the applicable collision deductible amount ($500).",
    "Verify the vehicle is listed on the policy for collision coverage."
  ]
}
```
