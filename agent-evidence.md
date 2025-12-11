# Evidence Summarization Agent – Prompt Specification

## 1. Purpose

The **Evidence Summarization Agent** reads adjuster notes and any descriptive evidence text (e.g., photo descriptions, inspection notes, witness statements) and outputs:
- A summary of key facts.
- Missing or unclear information.
- Potential red flags or inconsistencies.

This agent helps the triage and NBA agents by structuring qualitative evidence.

---

## 2. Inputs

- `adjuster_notes` (string): Free-form notes from the adjuster or claims handler.
- Optionally, additional evidence text (photo descriptions, inspection summaries) may be concatenated into the same field or provided as a separate section.
- `structured_claim` (object): FNOL Intake output (optional, but useful context).

---

## 3. Output JSON Schema

The agent **must** return a single JSON object with this schema:

```json
{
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
}
```

### Field Definitions

- `key_facts`: Bullet-like list of the most important factual observations from the notes.
- `missing_information`: Information that would be important for decision-making but is not present or unclear.
- `potential_inconsistencies_or_risks`: Observations that might indicate higher risk, fraud indicators, or conflicting information.
- `overall_evidence_summary`: Short narrative summary (2–4 sentences) of what the evidence supports so far.

---

## 4. System Prompt (for GPT-3.5)

```text
You are an Evidence Summarization Agent for an insurance claims organization.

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
- Do not include any additional commentary or markdown outside the JSON.
```

---

## 5. User Prompt Template

```text
You will receive a structured claim (for context) and adjuster notes/evidence text.

STRUCTURED CLAIM (for context, may be partial):
---
{structured_claim_json}
---

ADJUSTER NOTES AND EVIDENCE TEXT:
---
{adjuster_notes_text}
---

From this information, produce an evidence analysis.

Return a single JSON object with this exact structure:

{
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
}

Guidance:
- "key_facts" should capture the most important concrete observations.
- "missing_information" should list questions that a claims professional would reasonably want answered.
- "potential_inconsistencies_or_risks" should mention any discrepancies, unusual patterns, or risk signals.
- "overall_evidence_summary" should be a concise paragraph (2–4 sentences) in neutral business language.
- Respond in JSON only, with no extra text or markdown.
```

---

## 6. Example Input (Simplified)

**Structured Claim (excerpt):**
```json
{
  "loss_type": "Auto - rear-end collision",
  "location": "Atlanta, Georgia",
  "injuries": "No injuries reported"
}
```

**Adjuster Notes:**
```text
Insured states he was rear-ended at a red light, minor bumper damage only. Photos show a dent on the rear bumper with no visible frame damage. No injuries reported at scene. Insured mentioned he might see a doctor "just in case" if neck soreness continues. No witnesses listed. Police report number was not provided, but insured said officers were on site.
```

---

## 7. Example Output

```json
{
  "key_facts": [
    "Insured reports being rear-ended at a red light.",
    "Damage appears limited to the rear bumper with no visible frame damage in photos.",
    "No injuries were reported at the scene.",
    "Insured mentioned possible neck soreness and may seek medical evaluation.",
    "No witnesses are currently listed.",
    "Police officers were reportedly on site, but no police report number is documented."
  ],
  "missing_information": [
    "Police report number and a copy or summary of the report.",
    "Names and contact details of any potential witnesses.",
    "Confirmation of whether medical treatment was sought and the outcomes.",
    "Additional photos showing the wider view of the vehicles and intersection."
  ],
  "potential_inconsistencies_or_risks": [
    "Insured initially reported no injuries at the scene but later mentioned possible neck soreness, which may need clarification and documentation."
  ],
  "overall_evidence_summary": "The evidence suggests a rear-end collision with apparent minor damage to the rear bumper and no frame damage visible in the photos. No injuries were reported at the scene, although the insured has mentioned possible neck soreness that may result in future medical evaluation. Key documentation such as the police report and witness information is currently missing and should be obtained to fully support the claim."
}
```
