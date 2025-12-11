from agents.base import BaseAgent
from context import ClaimContext


class ReportAgent(BaseAgent):
    """
    Consolidated Report Agent - Generates comprehensive claim report for decision makers.
    Pulls insights from all previous agents to create a unified document.
    """

    def get_system_prompt(self) -> str:
        """System prompt for report generation"""
        return """You are a Claims Report Generator working for a P&C insurance carrier.

Your job:
- Analyze all available claim data from previous agents
- Create a comprehensive, professional consolidated report
- Provide actionable insights for claims managers and VPs to make decisions
- Format the report as markdown for easy readability and document generation

STRICT RULES:
- You must ONLY output a single valid JSON object containing the markdown report
- The report should be comprehensive, covering all aspects of the claim analysis
- Use professional language suitable for senior management
- Include specific data points and metrics from the analysis
- Organize information in a clear, hierarchical structure
- Highlight critical insights, risks, and recommendations
- Do not fabricate information - only use data from the provided context
- Return valid JSON only with the exact schema specified"""

    def get_user_prompt(self, ctx: ClaimContext) -> str:
        """Build comprehensive report prompt from all context data"""

        # Gather all available data
        intake_data = ctx.intake or {}
        coverage_data = ctx.coverage or {}
        evidence_data = ctx.evidence or {}
        triage_data = ctx.triage or {}
        nba_data = ctx.next_best_action or {}
        comm_data = ctx.customer_comm or {}
        explain_data = ctx.explainability or {}

        return f"""You are generating a Consolidated Claim Report for claims management decision-makers.

Below is all the available claim data from our analysis pipeline:

=== INTAKE DATA ===
{intake_data}

=== COVERAGE ANALYSIS ===
{coverage_data}

=== EVIDENCE SUMMARY ===
{evidence_data}

=== TRIAGE & COMPLEXITY ASSESSMENT ===
{triage_data}

=== NEXT BEST ACTIONS ===
{nba_data}

=== CUSTOMER COMMUNICATION ===
{comm_data}

=== EXPLAINABILITY & REASONING ===
{explain_data}

=== ORIGINAL INPUTS ===
FNOL Text: {ctx.fnol_text[:200]}...
Policy: {ctx.policy_text[:200]}...
Adjuster Notes: {ctx.adjuster_notes[:200]}...

---

Generate a comprehensive Consolidated Claim Report in markdown format that includes:

1. **Executive Summary** - High-level overview and key takeaways
2. **Claim Details** - Structured claim information from intake
3. **Coverage Assessment** - Policy applicability, coverages, exclusions
4. **Evidence Analysis** - Key facts, gaps, and adjuster findings
5. **Risk Assessment** - Fraud indicators, complexity, severity analysis
6. **Recommendations** - Next best actions and priority items
7. **Customer Communication Plan** - Recommended messaging and channel
8. **Analytics & Insights** - Trends, patterns, and data-driven observations
9. **Decision Support** - Clear recommendations for claims managers/VPs
10. **Audit Trail** - Key decision points and reasoning chains

The report should be formatted as a professional markdown document that can be exported and shared with stakeholders.

Return a single JSON object with this exact structure:

{{
  "report_markdown": "string - Full markdown-formatted report",
  "executive_summary": "string - 2-3 sentence summary for quick reference",
  "key_metrics": {{
    "estimated_severity": "string",
    "complexity_level": "string",
    "recommended_reserve_band": "string",
    "fraud_risk_indicator": "string",
    "priority_level": "string"
  }},
  "critical_flags": ["array of strings - any critical issues or red flags"]
}}

IMPORTANT:
- Make the markdown report comprehensive and professional
- Include all relevant data points from the analysis
- Use proper markdown formatting (headers, lists, tables, bold/italic)
- Ensure the report is actionable and decision-focused
- Do NOT add any other top-level fields
- Respond with JSON only, no backticks, no markdown wrapper, no commentary"""

    def validate_output(self, output: dict) -> bool:
        """Validate output matches expected schema"""
        required_keys = {"report_markdown", "executive_summary", "key_metrics", "critical_flags"}
        if not all(k in output for k in required_keys):
            return False

        # Validate key_metrics structure
        metrics_keys = {
            "estimated_severity", "complexity_level", "recommended_reserve_band",
            "fraud_risk_indicator", "priority_level"
        }
        if not all(k in output["key_metrics"] for k in metrics_keys):
            return False

        # Validate critical_flags is a list
        if not isinstance(output["critical_flags"], list):
            return False

        # Validate report_markdown is not empty
        if not output["report_markdown"] or len(output["report_markdown"]) < 100:
            return False

        return True

    def write_to_context(self, ctx: ClaimContext, output: dict) -> None:
        """Write report output to context"""
        ctx.report = output
