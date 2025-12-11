from agents.base import BaseAgent
from context import ClaimContext
import json


class ExplainabilityAgent(BaseAgent):
    """
    Explainability Agent - Analyzes all agent outputs to provide detailed reasoning.

    This meta-agent runs AFTER all 6 primary agents complete and provides:
    - Full reasoning chains for each agent's decisions
    - Evidence weighting (which facts led to which conclusions)
    - Alternatives considered and why rejected
    - Confidence levels and uncertainty factors
    - Cross-agent insights
    - Complete audit trail
    """

    agent_name = "ExplainabilityAgent"

    def get_system_prompt(self) -> str:
        """System prompt with detailed explainability instructions"""
        return """You are an Explainability Agent analyzing a multi-agent insurance claims triage pipeline.

CONTEXT:
You will receive:
1. Original claim inputs (FNOL text, policy information, adjuster notes)
2. Outputs from 6 sequential agents:
   - Intake Agent: Structured claim extraction
   - Coverage Agent: Policy interpretation
   - Evidence Agent: Evidence analysis
   - Triage Agent: Complexity classification and routing
   - Next Best Action Agent: Recommended actions
   - Customer Communication Agent: Draft message

YOUR TASK:
Provide detailed explanations showing HOW and WHY each agent reached its conclusions.

FOR EACH AGENT, EXPLAIN:

1. **Reasoning Chain**: Step-by-step logic the agent followed
   - What did it analyze first?
   - How did it build its conclusion?
   - What was the logical progression?

2. **Evidence Weighting**: Which specific facts influenced decisions
   - Quote exact phrases from inputs that mattered
   - Explain HOW each fact contributed
   - Rate the weight/importance of each piece of evidence (High/Medium/Low)

3. **Key Decisions**: Major classification/routing choices made
   - What alternatives were likely considered?
   - Why was the chosen option selected over others?
   - What facts tipped the balance?

4. **Confidence Assessment**: How certain is this conclusion?
   - High confidence: Clear facts, no ambiguity, strong evidence
   - Medium confidence: Some gaps, minor inconsistencies, or missing info
   - Low confidence: Significant uncertainties, conflicting data, or insufficient evidence

5. **Uncertainty Factors**: What creates doubt or ambiguity?
   - Missing information that would strengthen conclusions
   - Conflicting statements or evidence
   - Edge case scenarios that create ambiguity

CROSS-CUTTING ANALYSIS:
- How did earlier agents influence later ones?
- What connections exist between agent outputs?
- Are there consistency patterns or tensions?
- Did any agent's output significantly impact downstream decisions?

AUDIT TRAIL:
Create a traceable path: Input Fact → Agent Processing → Decision → Rationale

OUTPUT FORMAT:
Strict JSON matching the explainability schema.

CRITICAL RULES:
- Base explanations only on observable data in agent outputs and inputs
- Be specific - cite exact text from inputs (use quotation marks)
- Explain decisions, don't just restate them
- Identify what was NOT chosen and why (alternatives considered)
- Highlight areas of uncertainty honestly
- Make reasoning transparent and traceable
- Do not invent reasoning that isn't supported by the data
- Focus on EXPLAINING the logic, not just describing outputs"""

    def get_user_prompt(self, ctx: ClaimContext) -> str:
        """Build comprehensive prompt with all inputs and agent outputs"""

        # Build agent outputs section
        intake_json = json.dumps(ctx.intake, indent=2) if ctx.intake else "null"
        coverage_json = json.dumps(ctx.coverage, indent=2) if ctx.coverage else "null"
        evidence_json = json.dumps(ctx.evidence, indent=2) if ctx.evidence else "null"
        triage_json = json.dumps(ctx.triage, indent=2) if ctx.triage else "null"
        nba_json = json.dumps(ctx.next_best_action, indent=2) if ctx.next_best_action else "null"
        comm_json = json.dumps(ctx.customer_comm, indent=2) if ctx.customer_comm else "null"

        return f"""Analyze the following claims triage pipeline and provide detailed explanations.

ORIGINAL INPUTS:
================

FNOL (First Notice of Loss):
---
{ctx.fnol_text}
---

Policy Information:
---
{ctx.policy_text}
---

Human Adjuster Notes:
---
{ctx.adjuster_notes}
---

AGENT OUTPUTS:
==============

1. INTAKE AGENT OUTPUT:
{intake_json}

2. COVERAGE AGENT OUTPUT:
{coverage_json}

3. EVIDENCE AGENT OUTPUT:
{evidence_json}

4. TRIAGE AGENT OUTPUT:
{triage_json}

5. NEXT BEST ACTION AGENT OUTPUT:
{nba_json}

6. CUSTOMER COMMUNICATION AGENT OUTPUT:
{comm_json}

TASK:
=====

Provide a comprehensive explainability analysis following this exact JSON schema:

{{
  "overall_pipeline_summary": "2-3 sentences explaining the full triage journey from inputs to final recommendations",
  "confidence_assessment": "Overall confidence level (High/Medium/Low) with brief justification explaining why",
  "agent_explanations": {{
    "intake": {{
      "reasoning_chain": "Step-by-step explanation of how intake agent analyzed FNOL text and extracted structured data",
      "evidence_weighting": [
        {{
          "fact": "Exact quoted text from FNOL/notes that mattered",
          "impact": "How this specific fact influenced the decision",
          "weight": "High|Medium|Low"
        }}
      ],
      "key_decisions": [
        {{
          "decision": "e.g., 'Classified severity as Medium'",
          "rationale": "Why this classification was chosen based on evidence",
          "alternatives_considered": ["e.g., 'Low severity', 'High severity'"]
        }}
      ],
      "confidence_level": "High|Medium|Low",
      "uncertainty_factors": ["Specific factors that create uncertainty"]
    }},
    "coverage": {{
      "reasoning_chain": "Step-by-step explanation of coverage analysis",
      "evidence_weighting": [
        {{
          "fact": "Exact policy clause or claim fact quoted",
          "impact": "How this influenced coverage decision",
          "weight": "High|Medium|Low"
        }}
      ],
      "key_decisions": [
        {{
          "decision": "e.g., 'Determined Likely Covered'",
          "rationale": "Why based on policy terms and claim facts",
          "alternatives_considered": ["e.g., 'Potentially Covered', 'Unclear']"
        }}
      ],
      "confidence_level": "High|Medium|Low",
      "uncertainty_factors": ["What creates coverage uncertainty"]
    }},
    "evidence": {{
      "reasoning_chain": "Step-by-step explanation of evidence analysis",
      "evidence_weighting": [
        {{
          "fact": "Exact quoted observation from adjuster notes",
          "impact": "How this affected evidence assessment",
          "weight": "High|Medium|Low"
        }}
      ],
      "key_decisions": [
        {{
          "decision": "e.g., 'Identified potential inconsistency'",
          "rationale": "Why this was flagged as important",
          "alternatives_considered": ["e.g., 'Ignore as minor', 'Flag as red flag']"
        }}
      ],
      "confidence_level": "High|Medium|Low",
      "uncertainty_factors": ["Evidence gaps or conflicts"]
    }},
    "triage": {{
      "reasoning_chain": "Step-by-step explanation of complexity classification",
      "evidence_weighting": [
        {{
          "fact": "Specific claim characteristic quoted",
          "impact": "How this drove complexity/routing decision",
          "weight": "High|Medium|Low"
        }}
      ],
      "key_decisions": [
        {{
          "decision": "e.g., 'Complexity rated as Medium'",
          "rationale": "Why Medium vs Low or High",
          "alternatives_considered": ["e.g., 'Low complexity', 'High complexity']"
        }}
      ],
      "confidence_level": "High|Medium|Low",
      "uncertainty_factors": ["Ambiguities in complexity assessment"]
    }},
    "next_best_action": {{
      "reasoning_chain": "Step-by-step explanation of action recommendations",
      "evidence_weighting": [
        {{
          "fact": "Claim factor that necessitated specific action",
          "impact": "Why this action was recommended",
          "weight": "High|Medium|Low"
        }}
      ],
      "key_decisions": [
        {{
          "decision": "e.g., 'Prioritized police report request as High'",
          "rationale": "Why this action and priority level",
          "alternatives_considered": ["e.g., 'Lower priority', 'Different action']"
        }}
      ],
      "confidence_level": "High|Medium|Low",
      "uncertainty_factors": ["Uncertainties in action recommendations"]
    }},
    "customer_comm": {{
      "reasoning_chain": "Step-by-step explanation of communication strategy",
      "evidence_weighting": [
        {{
          "fact": "Claim aspect that shaped message tone/content",
          "impact": "How this influenced communication approach",
          "weight": "High|Medium|Low"
        }}
      ],
      "key_decisions": [
        {{
          "decision": "e.g., 'Selected Reassuring tone'",
          "rationale": "Why this tone vs others",
          "alternatives_considered": ["e.g., 'Neutral-Professional', 'Urgent']"
        }}
      ],
      "confidence_level": "High|Medium|Low",
      "uncertainty_factors": ["Communication strategy uncertainties"]
    }}
  }},
  "cross_agent_insights": [
    {{
      "insight": "How one agent's output influenced another (be specific)",
      "agents_involved": ["Agent1Name", "Agent2Name"]
    }}
  ],
  "audit_trail": [
    {{
      "stage": "AgentName - Specific Decision Point",
      "input_data": "Exact quoted input that drove this stage",
      "decision": "What was decided",
      "rationale": "Why it was decided"
    }}
  ]
}}

Focus on making AI decision-making transparent, traceable, and understandable to human insurance adjusters. Quote exact text when explaining evidence weighting. Be specific about alternatives considered."""

    def validate_output(self, output: dict) -> bool:
        """Validate explainability schema"""
        try:
            # Check top-level keys
            required_top_keys = {
                "overall_pipeline_summary",
                "confidence_assessment",
                "agent_explanations",
                "cross_agent_insights",
                "audit_trail"
            }

            if not all(k in output for k in required_top_keys):
                return False

            # Check agent_explanations structure
            required_agents = ["intake", "coverage", "evidence", "triage", "next_best_action", "customer_comm"]
            agent_explanations = output.get("agent_explanations", {})

            if not all(agent in agent_explanations for agent in required_agents):
                return False

            # Check each agent explanation has required structure
            required_agent_keys = {
                "reasoning_chain",
                "evidence_weighting",
                "key_decisions",
                "confidence_level",
                "uncertainty_factors"
            }

            for agent in required_agents:
                agent_data = agent_explanations.get(agent, {})
                if not all(k in agent_data for k in required_agent_keys):
                    return False

                # Validate evidence_weighting is list of dicts with required keys
                if not isinstance(agent_data["evidence_weighting"], list):
                    return False
                for item in agent_data["evidence_weighting"]:
                    if not all(k in item for k in ["fact", "impact", "weight"]):
                        return False
                    if item["weight"] not in ["High", "Medium", "Low"]:
                        return False

                # Validate key_decisions is list of dicts with required keys
                if not isinstance(agent_data["key_decisions"], list):
                    return False
                for decision in agent_data["key_decisions"]:
                    if not all(k in decision for k in ["decision", "rationale", "alternatives_considered"]):
                        return False

                # Validate confidence_level
                if agent_data["confidence_level"] not in ["High", "Medium", "Low"]:
                    return False

                # Validate uncertainty_factors is list
                if not isinstance(agent_data["uncertainty_factors"], list):
                    return False

            # Validate cross_agent_insights is list of dicts
            if not isinstance(output["cross_agent_insights"], list):
                return False
            for insight in output["cross_agent_insights"]:
                if not all(k in insight for k in ["insight", "agents_involved"]):
                    return False

            # Validate audit_trail is list of dicts
            if not isinstance(output["audit_trail"], list):
                return False
            for trail_item in output["audit_trail"]:
                if not all(k in trail_item for k in ["stage", "input_data", "decision", "rationale"]):
                    return False

            return True

        except Exception:
            return False

    def write_to_context(self, ctx: ClaimContext, output: dict) -> None:
        """Write explainability output to context"""
        ctx.explainability = output
