export interface TriageRequest {
  fnol_text: string;
  policy_text: string;
  adjuster_notes: string;
}

export interface TriageResponse {
  run_id: string;
  intake: any;
  coverage: any;
  evidence: any;
  triage: any;
  next_best_action: any;
  customer_comm: any;
  explainability: any;  // Detailed explanations from ExplainabilityAgent
  report: any;  // Consolidated report from ReportAgent
  logs: string[];
  flags: Record<string, any>;
}

export interface TriageStartResponse {
  run_id: string;
  status: 'queued';
}

export interface AgentStatus {
  name: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  message: string | null;
  error: string | null;
  start_time: string | null;
  end_time: string | null;
}

export interface TriageStatusResponse {
  run_id: string;
  status: 'queued' | 'processing' | 'completed' | 'failed';
  progress_percentage: number;
  current_agent: string | null;
  logs: string[];
  created_at: string;
  updated_at: string;
  agent_statuses: AgentStatus[];
  result?: TriageResponse;
  error_message?: string;
}

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8008';

export async function runTriage(request: TriageRequest): Promise<TriageStartResponse> {
  const response = await fetch(`${API_BASE_URL}/claims/triage`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to start triage');
  }

  return response.json();
}

export async function getTriageStatus(runId: string): Promise<TriageStatusResponse> {
  const response = await fetch(`${API_BASE_URL}/claims/triage/status/${runId}`);

  if (!response.ok) {
    if (response.status === 404) {
      throw new Error('Triage run not found');
    }
    const error = await response.json();
    throw new Error(error.detail || 'Failed to get triage status');
  }

  return response.json();
}

export async function healthCheck(): Promise<{ status: string }> {
  const response = await fetch(`${API_BASE_URL}/health`);
  return response.json();
}
