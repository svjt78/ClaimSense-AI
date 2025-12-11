from typing import Dict, List, Optional
from datetime import datetime, timedelta
from threading import Lock
from dataclasses import dataclass, field
from enum import Enum


class AgentStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class TriageStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class AgentProgress:
    """Progress info for a single agent"""
    name: str
    status: AgentStatus
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    message: Optional[str] = None
    error: Optional[str] = None


@dataclass
class TriageProgress:
    """Complete progress tracking for a triage run"""
    run_id: str
    status: TriageStatus
    created_at: datetime
    updated_at: datetime
    logs: List[str] = field(default_factory=list)
    agents: Dict[str, AgentProgress] = field(default_factory=dict)
    current_agent: Optional[str] = None
    progress_percentage: int = 0
    result: Optional[dict] = None
    error_message: Optional[str] = None


class ProgressStore:
    """
    Thread-safe in-memory store for tracking triage run progress.

    Cleanup strategy: Runs older than 1 hour are automatically removed.
    """

    AGENT_ORDER = [
        "IntakeAgent",
        "CoverageAgent",
        "EvidenceAgent",
        "TriageAgent",
        "NextBestActionAgent",
        "CustomerCommAgent",
        "ExplainabilityAgent"
    ]

    def __init__(self):
        self._runs: Dict[str, TriageProgress] = {}
        self._lock = Lock()

    def create_run(self, run_id: str) -> TriageProgress:
        """Initialize a new triage run with pending agents"""
        with self._lock:
            progress = TriageProgress(
                run_id=run_id,
                status=TriageStatus.QUEUED,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
                agents={
                    agent_name: AgentProgress(
                        name=agent_name,
                        status=AgentStatus.PENDING
                    )
                    for agent_name in self.AGENT_ORDER
                }
            )
            self._runs[run_id] = progress
            return progress

    def get_run(self, run_id: str) -> Optional[TriageProgress]:
        """Get progress for a specific run"""
        with self._lock:
            return self._runs.get(run_id)

    def update_status(self, run_id: str, status: TriageStatus) -> None:
        """Update overall triage status"""
        with self._lock:
            if run_id in self._runs:
                self._runs[run_id].status = status
                self._runs[run_id].updated_at = datetime.utcnow()

    def start_agent(self, run_id: str, agent_name: str, message: str = None) -> None:
        """Mark an agent as running"""
        with self._lock:
            if run_id in self._runs:
                run = self._runs[run_id]
                if agent_name in run.agents:
                    run.agents[agent_name].status = AgentStatus.RUNNING
                    run.agents[agent_name].start_time = datetime.utcnow()
                    run.agents[agent_name].message = message or f"Running {agent_name}..."

                run.current_agent = agent_name
                run.status = TriageStatus.PROCESSING
                run.updated_at = datetime.utcnow()
                run.progress_percentage = self._calculate_progress(run)

    def complete_agent(self, run_id: str, agent_name: str, message: str = None) -> None:
        """Mark an agent as completed"""
        with self._lock:
            if run_id in self._runs:
                run = self._runs[run_id]
                if agent_name in run.agents:
                    run.agents[agent_name].status = AgentStatus.COMPLETED
                    run.agents[agent_name].end_time = datetime.utcnow()
                    run.agents[agent_name].message = message or f"{agent_name} completed"

                run.updated_at = datetime.utcnow()
                run.progress_percentage = self._calculate_progress(run)

    def fail_agent(self, run_id: str, agent_name: str, error: str) -> None:
        """Mark an agent as failed"""
        with self._lock:
            if run_id in self._runs:
                run = self._runs[run_id]
                if agent_name in run.agents:
                    run.agents[agent_name].status = AgentStatus.FAILED
                    run.agents[agent_name].end_time = datetime.utcnow()
                    run.agents[agent_name].error = error

                run.status = TriageStatus.FAILED
                run.error_message = f"{agent_name} failed: {error}"
                run.updated_at = datetime.utcnow()

    def add_log(self, run_id: str, log_message: str) -> None:
        """Append a log message"""
        with self._lock:
            if run_id in self._runs:
                self._runs[run_id].logs.append(log_message)
                self._runs[run_id].updated_at = datetime.utcnow()

    def complete_run(self, run_id: str, result: dict) -> None:
        """Mark entire run as completed with final result"""
        with self._lock:
            if run_id in self._runs:
                run = self._runs[run_id]
                run.status = TriageStatus.COMPLETED
                run.result = result
                run.current_agent = None
                run.progress_percentage = 100
                run.updated_at = datetime.utcnow()

    def _calculate_progress(self, run: TriageProgress) -> int:
        """Calculate progress percentage based on completed agents"""
        total_agents = len(self.AGENT_ORDER)
        completed = sum(
            1 for agent_name in self.AGENT_ORDER
            if run.agents.get(agent_name, AgentProgress("", AgentStatus.PENDING)).status == AgentStatus.COMPLETED
        )
        return int((completed / total_agents) * 100)

    def cleanup_old_runs(self, max_age_hours: int = 1) -> int:
        """Remove runs older than max_age_hours"""
        with self._lock:
            cutoff = datetime.utcnow() - timedelta(hours=max_age_hours)
            old_runs = [
                run_id for run_id, progress in self._runs.items()
                if progress.updated_at < cutoff
            ]
            for run_id in old_runs:
                del self._runs[run_id]
            return len(old_runs)


# Global instance
progress_store = ProgressStore()
