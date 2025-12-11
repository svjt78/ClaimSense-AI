from context import ClaimContext
from llm_client import LLMClient
from agents.intake_agent import IntakeAgent
from agents.coverage_agent import CoverageAgent
from agents.evidence_agent import EvidenceAgent
from agents.triage_agent import TriageAgent
from agents.nba_agent import NextBestActionAgent
from agents.comm_agent import CustomerCommAgent
from agents.explainability_agent import ExplainabilityAgent
from agents.report_agent import ReportAgent
from progress_store import progress_store, TriageStatus
from datetime import datetime
import uuid


class ClaimsOrchestrator:
    """
    Sequential pipeline orchestrator.
    Runs 6 primary agents + 1 explainability agent in fixed order.
    """

    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client

        # Initialize primary agents in pipeline order
        self.agents = [
            IntakeAgent(llm_client),
            CoverageAgent(llm_client),
            EvidenceAgent(llm_client),
            TriageAgent(llm_client),
            NextBestActionAgent(llm_client),
            CustomerCommAgent(llm_client)
        ]

        # Initialize explainability agent (runs after primary agents)
        self.explainability_agent = ExplainabilityAgent(llm_client)

        # Initialize report agent (runs after explainability)
        self.report_agent = ReportAgent(llm_client)

    async def run_pipeline(
        self,
        fnol_text: str,
        policy_text: str,
        adjuster_notes: str,
        run_id: str = None
    ) -> ClaimContext:
        """
        Run full 7-agent pipeline (6 primary + 1 explainability).

        Args:
            fnol_text: Raw FNOL description
            policy_text: Policy wording
            adjuster_notes: Adjuster notes and evidence
            run_id: Optional run_id (if not provided, generates new one)

        Returns:
            ClaimContext with all agent outputs populated
        """
        # Initialize context
        if run_id is None:
            run_id = str(uuid.uuid4())

        ctx = ClaimContext(
            fnol_text=fnol_text,
            policy_text=policy_text,
            adjuster_notes=adjuster_notes,
            run_id=run_id,
            created_at=datetime.utcnow()
        )

        # Update progress store
        progress_store.update_status(run_id, TriageStatus.PROCESSING)

        log_msg = f"[Orchestrator] Starting pipeline for run {ctx.run_id}"
        ctx.logs.append(log_msg)
        progress_store.add_log(run_id, log_msg)

        # Sequential execution of primary agents
        for agent in self.agents:
            try:
                # Mark agent as started
                start_msg = f"[Orchestrator] Starting {agent.agent_name}"
                print(start_msg)  # Debug logging
                progress_store.start_agent(run_id, agent.agent_name)
                progress_store.add_log(run_id, start_msg)

                # Run agent
                ctx = await agent.run(ctx)

                # Mark agent as completed
                complete_msg = f"[Orchestrator] Completed {agent.agent_name}"
                print(complete_msg)  # Debug logging
                progress_store.complete_agent(run_id, agent.agent_name)
                progress_store.add_log(run_id, complete_msg)

                # Sync logs from context to progress store
                for log in ctx.logs[-2:]:
                    progress_store.add_log(run_id, log)

            except Exception as e:
                # Log error but don't halt pipeline (partial results)
                error_msg = f"[Orchestrator] Pipeline halted at {agent.agent_name}: {e}"
                ctx.logs.append(error_msg)
                ctx.flags["pipeline_failed"] = True
                ctx.flags["failed_agent"] = agent.agent_name

                # Mark agent as failed in progress store
                progress_store.fail_agent(run_id, agent.agent_name, str(e))
                progress_store.add_log(run_id, error_msg)
                break

        # Run explainability agent (non-critical - graceful failure)
        try:
            log_msg = f"[Orchestrator] Running explainability analysis..."
            ctx.logs.append(log_msg)
            progress_store.add_log(run_id, log_msg)
            progress_store.start_agent(run_id, "ExplainabilityAgent")

            ctx = await self.explainability_agent.run(ctx)

            progress_store.complete_agent(run_id, "ExplainabilityAgent")
            # Sync logs
            for log in ctx.logs[-2:]:
                progress_store.add_log(run_id, log)

        except Exception as e:
            # Explainability failure is non-critical - log but continue
            error_msg = f"[Orchestrator] Explainability agent failed (non-critical): {e}"
            ctx.logs.append(error_msg)
            ctx.flags["explainability_failed"] = True
            ctx.flags["explainability_error"] = str(e)

            progress_store.fail_agent(run_id, "ExplainabilityAgent", str(e))
            progress_store.add_log(run_id, error_msg)

        # Run report agent (non-critical - graceful failure)
        try:
            log_msg = f"[Orchestrator] Generating consolidated report..."
            ctx.logs.append(log_msg)
            progress_store.add_log(run_id, log_msg)
            progress_store.start_agent(run_id, "ReportAgent")

            ctx = await self.report_agent.run(ctx)

            progress_store.complete_agent(run_id, "ReportAgent")
            # Sync logs
            for log in ctx.logs[-2:]:
                progress_store.add_log(run_id, log)

        except Exception as e:
            # Report failure is non-critical - log but continue
            error_msg = f"[Orchestrator] Report agent failed (non-critical): {e}"
            ctx.logs.append(error_msg)
            ctx.flags["report_failed"] = True
            ctx.flags["report_error"] = str(e)

            progress_store.fail_agent(run_id, "ReportAgent", str(e))
            progress_store.add_log(run_id, error_msg)

        completion_msg = f"[Orchestrator] Pipeline completed"
        ctx.logs.append(completion_msg)
        progress_store.add_log(run_id, completion_msg)

        return ctx
