'use client';

import { useState } from 'react';
import { TriageResponse } from '@/app/api/client';
import AgentOutputCard from './AgentOutputCard';
import ExplainabilityPanel from './ExplainabilityPanel';
import ClaimAnalytics from './ClaimAnalytics';
import ConsolidatedReport from './ConsolidatedReport';

interface ResultsDisplayProps {
  results: TriageResponse;
}

type TabType = 'outputs' | 'analytics' | 'report' | 'explainability' | 'logs';

export default function ResultsDisplay({ results }: ResultsDisplayProps) {
  const [activeTab, setActiveTab] = useState<TabType>('outputs');

  const agents = [
    { name: 'FNOL Intake', data: results.intake, color: 'blue' },
    { name: 'Coverage Interpretation', data: results.coverage, color: 'green' },
    { name: 'Evidence Summarization', data: results.evidence, color: 'yellow' },
    { name: 'Complexity & Triage', data: results.triage, color: 'purple' },
    { name: 'Next Best Action', data: results.next_best_action, color: 'orange' },
    { name: 'Customer Communication', data: results.customer_comm, color: 'pink' },
  ];

  const tabs = [
    { id: 'outputs' as TabType, label: 'Agent Outputs', icon: '📊' },
    { id: 'analytics' as TabType, label: 'Claim Analytics', icon: '📈' },
    { id: 'report' as TabType, label: 'Consolidated Report', icon: '📄' },
    { id: 'explainability' as TabType, label: 'Transparency & Explainability', icon: '🔍' },
    { id: 'logs' as TabType, label: 'Execution Logs', icon: '📋' },
  ];

  return (
    <div className="mt-8 space-y-6">
      {/* Header with Run ID */}
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-gray-100">Results</h2>
        <span className="text-sm text-gray-400">Run ID: {results.run_id}</span>
      </div>

      {/* Tab Navigation */}
      <div className="border-b border-gray-700">
        <div className="flex space-x-1">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-6 py-3 text-sm font-medium rounded-t-lg transition-colors ${
                activeTab === tab.id
                  ? 'bg-gray-800 text-gray-100 border-b-2 border-blue-500'
                  : 'text-gray-400 hover:text-gray-300 hover:bg-gray-800/50'
              }`}
            >
              <span className="mr-2">{tab.icon}</span>
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Tab Content */}
      <div className="mt-6">
        {/* Agent Outputs Tab */}
        {activeTab === 'outputs' && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {agents.map((agent) => (
              <AgentOutputCard
                key={agent.name}
                name={agent.name}
                data={agent.data}
                color={agent.color}
              />
            ))}
          </div>
        )}

        {/* Analytics Tab */}
        {activeTab === 'analytics' && (
          <ClaimAnalytics results={results} />
        )}

        {/* Consolidated Report Tab */}
        {activeTab === 'report' && (
          <ConsolidatedReport results={results} />
        )}

        {/* Explainability Tab */}
        {activeTab === 'explainability' && (
          <div>
            {results.explainability ? (
              <ExplainabilityPanel data={results.explainability} />
            ) : (
              <div className="p-8 bg-gray-800/50 border border-gray-700 rounded-lg text-center">
                <p className="text-gray-400">Explainability data not available for this run</p>
              </div>
            )}
          </div>
        )}

        {/* Execution Logs Tab */}
        {activeTab === 'logs' && (
          <div className="p-4 bg-gray-800 border border-gray-700 rounded-lg">
            <h3 className="text-lg font-semibold text-gray-100 mb-3">Execution Logs</h3>
            <div className="space-y-1 font-mono text-xs text-gray-400">
              {results.logs.map((log, idx) => (
                <div key={idx}>{log}</div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
