'use client';

import { useState } from 'react';

interface AgentOutputCardProps {
  name: string;
  data: any;
  color: string;
}

const colorClasses: Record<string, string> = {
  blue: 'border-blue-600 bg-blue-900/20',
  green: 'border-green-600 bg-green-900/20',
  yellow: 'border-yellow-600 bg-yellow-900/20',
  purple: 'border-purple-600 bg-purple-900/20',
  orange: 'border-orange-600 bg-orange-900/20',
  pink: 'border-pink-600 bg-pink-900/20',
};

export default function AgentOutputCard({ name, data, color }: AgentOutputCardProps) {
  const [expanded, setExpanded] = useState(false);

  if (!data) {
    return (
      <div className={`p-6 border rounded-lg ${colorClasses[color]}`}>
        <div className="text-xs font-medium text-gray-400 mb-3">{name}</div>
        <p className="text-gray-500 mt-2">No output available</p>
      </div>
    );
  }

  return (
    <div className={`p-6 border rounded-lg ${colorClasses[color]}`}>
      {/* Agent Name Label - Small font at top left */}
      <div className="flex justify-between items-start mb-3">
        <div className="text-xs font-medium text-gray-400">{name}</div>
        <button
          onClick={() => setExpanded(!expanded)}
          className="text-xs text-blue-400 hover:text-blue-300"
        >
          {expanded ? 'Hide JSON' : 'Show JSON'}
        </button>
      </div>

      {/* Key Fields Display */}
      <div className="space-y-2 text-sm">
        {renderKeyFields(name, data)}
      </div>

      {/* Expandable JSON */}
      {expanded && (
        <pre className="mt-4 p-4 bg-gray-900 rounded text-xs overflow-x-auto text-gray-300">
          {JSON.stringify(data, null, 2)}
        </pre>
      )}
    </div>
  );
}

function renderKeyFields(agentName: string, data: any) {
  switch (agentName) {
    case 'FNOL Intake':
      return (
        <>
          <div><strong>Loss Type:</strong> {data.structured_claim?.loss_type}</div>
          <div><strong>Severity:</strong> {data.structured_claim?.estimated_severity}</div>
          <div><strong>Summary:</strong> {data.summary}</div>
        </>
      );
    case 'Coverage Interpretation':
      return (
        <>
          <div><strong>Applicability:</strong> {data.coverage_applicability}</div>
          <div><strong>Summary:</strong> {data.coverage_summary}</div>
        </>
      );
    case 'Evidence Summarization':
      return (
        <>
          <div><strong>Key Facts:</strong> {data.key_facts?.length || 0} items</div>
          <div><strong>Summary:</strong> {data.overall_evidence_summary}</div>
        </>
      );
    case 'Complexity & Triage':
      return (
        <>
          <div><strong>Complexity:</strong> {data.complexity}</div>
          <div><strong>Routing:</strong> {data.recommended_routing}</div>
          <div><strong>Reserve Band:</strong> {data.indicative_reserve_band}</div>
        </>
      );
    case 'Next Best Action':
      return (
        <>
          <div><strong>Summary:</strong> {data.nba_summary}</div>
          <div className="mt-3">
            <strong>Primary Actions:</strong>
            <ul className="mt-2 space-y-2">
              {data.primary_actions?.map((action: any, idx: number) => (
                <li key={idx} className="pl-4 border-l-2 border-orange-600">
                  <div className="font-medium">{action.description}</div>
                  <div className="text-xs text-gray-400 mt-1">
                    Owner: {action.owner_role} | Priority: {action.priority}
                  </div>
                </li>
              ))}
            </ul>
          </div>
          {data.automation_candidates?.length > 0 && (
            <div className="mt-2 text-xs text-gray-400">
              <strong>Automation Candidates:</strong> {data.automation_candidates.length}
            </div>
          )}
        </>
      );
    case 'Customer Communication':
      return (
        <>
          <div><strong>Channel:</strong> {data.channel}</div>
          <div><strong>Subject:</strong> {data.subject}</div>
          <div className="mt-2 p-3 bg-gray-800 rounded text-gray-300">{data.body}</div>
        </>
      );
    default:
      return <div className="text-gray-400">See JSON for details</div>;
  }
}
