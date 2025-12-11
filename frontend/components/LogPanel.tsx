'use client';

import { AgentStatus } from '@/app/api/client';

interface LogPanelProps {
  logs: string[];
  agentStatuses: AgentStatus[];
  progressPercentage: number;
  currentAgent: string | null;
}

const AGENT_DISPLAY_NAMES: Record<string, string> = {
  'IntakeAgent': 'FNOL Intake',
  'CoverageAgent': 'Coverage Interpretation',
  'EvidenceAgent': 'Evidence Summarization',
  'TriageAgent': 'Complexity & Triage',
  'NextBestActionAgent': 'Next Best Action',
  'CustomerCommAgent': 'Customer Communication',
  'ExplainabilityAgent': 'Explainability Analysis'
};

const STATUS_ICONS: Record<string, string> = {
  'pending': '⏳',
  'running': '⚙️',
  'completed': '✅',
  'failed': '❌'
};

const STATUS_COLORS: Record<string, string> = {
  'pending': 'text-gray-500',
  'running': 'text-blue-400 animate-pulse',
  'completed': 'text-green-400',
  'failed': 'text-red-400'
};

export default function LogPanel({
  logs,
  agentStatuses,
  progressPercentage,
  currentAgent
}: LogPanelProps) {
  return (
    <div className="mt-6 space-y-4">
      {/* Progress Bar */}
      <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
        <div className="flex items-center justify-between mb-2">
          <h3 className="text-lg font-semibold text-gray-100">
            Processing Claim
          </h3>
          <span className="text-sm text-gray-400">
            {progressPercentage}% Complete
          </span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-3 overflow-hidden">
          <div
            className="bg-blue-500 h-3 rounded-full transition-all duration-500 ease-out"
            style={{ width: `${progressPercentage}%` }}
          />
        </div>
        {currentAgent && (
          <p className="mt-2 text-sm text-gray-400">
            Current: {AGENT_DISPLAY_NAMES[currentAgent] || currentAgent}
          </p>
        )}
      </div>

      {/* Agent Status Grid */}
      <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
        <h3 className="text-md font-semibold text-gray-100 mb-3">
          Agent Pipeline
        </h3>
        <div className="space-y-2">
          {agentStatuses.map((agent) => (
            <div
              key={agent.name}
              className="flex items-center justify-between p-3 bg-gray-900/50 rounded border border-gray-700/50"
            >
              <div className="flex items-center space-x-3">
                <span className={`text-xl ${STATUS_COLORS[agent.status]}`}>
                  {STATUS_ICONS[agent.status]}
                </span>
                <div>
                  <div className="text-sm font-medium text-gray-200">
                    {AGENT_DISPLAY_NAMES[agent.name] || agent.name}
                  </div>
                  {agent.message && agent.status === 'running' && (
                    <div className="text-xs text-gray-400 mt-1">
                      {agent.message}
                    </div>
                  )}
                  {agent.error && (
                    <div className="text-xs text-red-400 mt-1">
                      Error: {agent.error}
                    </div>
                  )}
                </div>
              </div>
              <div className="text-xs text-gray-500">
                {agent.status === 'completed' && agent.end_time && (
                  <span>✓ Done</span>
                )}
                {agent.status === 'running' && (
                  <span className="animate-pulse">Running...</span>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Live Logs */}
      <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
        <h3 className="text-md font-semibold text-gray-100 mb-3">
          Execution Logs
        </h3>
        <div
          className="space-y-1 font-mono text-xs text-gray-400 max-h-64 overflow-y-auto"
          style={{ scrollBehavior: 'smooth' }}
        >
          {logs.length === 0 ? (
            <div className="text-gray-500 italic">Waiting for logs...</div>
          ) : (
            logs.map((log, idx) => (
              <div
                key={idx}
                className="py-1 border-b border-gray-700/30 last:border-0"
              >
                {log}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
