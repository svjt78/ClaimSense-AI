'use client';

import { useState } from 'react';
import AgentExplanation from './AgentExplanation';
import AuditTrail from './AuditTrail';

interface ExplainabilityPanelProps {
  data: any;  // Full explainability output from backend
}

const agentDisplayNames: Record<string, string> = {
  intake: 'FNOL Intake Agent',
  coverage: 'Coverage Interpretation Agent',
  evidence: 'Evidence Summarization Agent',
  triage: 'Complexity & Triage Agent',
  next_best_action: 'Next Best Action Agent',
  customer_comm: 'Customer Communication Agent',
};

export default function ExplainabilityPanel({ data }: ExplainabilityPanelProps) {
  const [expandedAgents, setExpandedAgents] = useState<Set<string>>(new Set());
  const [showAuditTrail, setShowAuditTrail] = useState(false);
  const [showConfidenceGuide, setShowConfidenceGuide] = useState(false);

  if (!data || !data.agent_explanations) {
    return (
      <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-6">
        <p className="text-gray-400">Explainability data not available</p>
      </div>
    );
  }

  const toggleAgent = (agentKey: string) => {
    const newExpanded = new Set(expandedAgents);
    if (newExpanded.has(agentKey)) {
      newExpanded.delete(agentKey);
    } else {
      newExpanded.add(agentKey);
    }
    setExpandedAgents(newExpanded);
  };

  const getConfidenceBadgeColor = (confidence: string) => {
    switch (confidence?.toLowerCase()) {
      case 'high':
        return 'bg-green-600/20 text-green-400 border-green-600/50';
      case 'medium':
        return 'bg-yellow-600/20 text-yellow-400 border-yellow-600/50';
      case 'low':
        return 'bg-orange-600/20 text-orange-400 border-orange-600/50';
      default:
        return 'bg-gray-600/20 text-gray-400 border-gray-600/50';
    }
  };

  const getConfidenceIndicator = (confidence: string) => {
    switch (confidence?.toLowerCase()) {
      case 'high':
        return '●●●●●';
      case 'medium':
        return '●●●○○';
      case 'low':
        return '●●○○○';
      default:
        return '○○○○○';
    }
  };

  return (
    <div className="space-y-6">
      {/* Overall Summary Card */}
      <div className="bg-gradient-to-br from-purple-900/20 to-blue-900/20 border border-purple-700/50 rounded-lg p-6">
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-xl font-bold text-purple-300">Pipeline Summary</h3>
          <button
            onClick={() => setShowConfidenceGuide(true)}
            className="flex items-center gap-2 px-3 py-1.5 bg-blue-600/20 hover:bg-blue-600/40 border border-blue-500/50 rounded-lg text-blue-300 text-sm font-medium transition-colors"
            title="Learn how confidence is determined"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            How is confidence determined?
          </button>
        </div>
        <p className="text-gray-300 leading-relaxed mb-4">
          {data.overall_pipeline_summary}
        </p>

        <div className="flex items-center gap-3">
          <span className="text-sm text-gray-400">Overall Confidence:</span>
          <span className={`px-3 py-1 rounded-full text-sm font-medium border ${getConfidenceBadgeColor(data.confidence_assessment?.split(' ')[0])}`}>
            {getConfidenceIndicator(data.confidence_assessment?.split(' ')[0])} {data.confidence_assessment}
          </span>
        </div>
      </div>

      {/* Agent-by-Agent Explanations */}
      <div className="bg-gray-800/30 border border-gray-700 rounded-lg p-6">
        <h3 className="text-xl font-bold text-gray-100 mb-4">Agent-by-Agent Explanations</h3>
        <div className="space-y-3">
          {Object.entries(data.agent_explanations || {}).map(([agentKey, explanation]: [string, any]) => {
            const isExpanded = expandedAgents.has(agentKey);
            const displayName = agentDisplayNames[agentKey] || agentKey;

            return (
              <div key={agentKey} className="border border-gray-700 rounded-lg overflow-hidden">
                {/* Agent Header - Click to expand/collapse */}
                <button
                  onClick={() => toggleAgent(agentKey)}
                  className="w-full flex items-center justify-between p-4 bg-gray-800/50 hover:bg-gray-800/70 transition-colors"
                >
                  <div className="flex items-center gap-3">
                    <span className="text-2xl">{isExpanded ? '▼' : '▶'}</span>
                    <span className="font-semibold text-gray-100">{displayName}</span>
                    <span className={`px-2 py-1 rounded text-xs font-medium border ${getConfidenceBadgeColor(explanation.confidence_level)}`}>
                      {explanation.confidence_level} Confidence
                    </span>
                  </div>
                </button>

                {/* Agent Explanation Content - Shown when expanded */}
                {isExpanded && (
                  <div className="p-4 bg-gray-900/30">
                    <AgentExplanation
                      agentName={displayName}
                      explanation={explanation}
                    />
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Cross-Agent Insights */}
      {data.cross_agent_insights && data.cross_agent_insights.length > 0 && (
        <div className="bg-blue-900/20 border border-blue-700/50 rounded-lg p-6">
          <h3 className="text-lg font-bold text-blue-300 mb-3">Cross-Agent Insights</h3>
          <ul className="space-y-2">
            {data.cross_agent_insights.map((insight: any, idx: number) => (
              <li key={idx} className="flex items-start gap-2">
                <span className="text-blue-400 mt-1">•</span>
                <div>
                  <p className="text-gray-300">{insight.insight}</p>
                  <p className="text-xs text-gray-500 mt-1">
                    Agents involved: {insight.agents_involved?.join(', ')}
                  </p>
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Audit Trail */}
      {data.audit_trail && data.audit_trail.length > 0 && (
        <div className="bg-gray-800/30 border border-gray-700 rounded-lg p-6">
          <button
            onClick={() => setShowAuditTrail(!showAuditTrail)}
            className="w-full flex items-center justify-between mb-4"
          >
            <h3 className="text-lg font-bold text-gray-100">Audit Trail</h3>
            <span className="text-blue-400 text-sm">
              {showAuditTrail ? 'Hide Timeline' : 'Show Timeline View'}
            </span>
          </button>

          {showAuditTrail && <AuditTrail trail={data.audit_trail} />}
        </div>
      )}

      {/* Confidence Guide Modal */}
      {showConfidenceGuide && (
        <div
          className="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-4"
          onClick={() => setShowConfidenceGuide(false)}
        >
          <div
            className="bg-gray-900 border border-gray-700 rounded-lg max-w-4xl max-h-[90vh] overflow-y-auto"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="sticky top-0 bg-gray-900 border-b border-gray-700 p-6 flex items-center justify-between">
              <h2 className="text-2xl font-bold text-purple-300">How Confidence Is Determined</h2>
              <button
                onClick={() => setShowConfidenceGuide(false)}
                className="text-gray-400 hover:text-gray-200 transition-colors"
                title="Close"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            <div className="p-6 space-y-6 text-gray-300">
              {/* Introduction */}
              <div>
                <h3 className="text-xl font-semibold text-blue-300 mb-3">ExplainabilityAgent Meta-Analysis</h3>
                <p className="leading-relaxed">
                  The confidence levels you see are generated by the ExplainabilityAgent, which runs <strong>after</strong> all 6 primary agents complete their work.
                  This meta-agent analyzes each agent's inputs, outputs, and reasoning to assess confidence.
                </p>
              </div>

              {/* Confidence Criteria */}
              <div>
                <h3 className="text-xl font-semibold text-blue-300 mb-3">Confidence Criteria</h3>
                <p className="mb-3">Each agent receives one of three confidence levels based on these criteria:</p>

                <div className="space-y-4">
                  <div className="bg-green-900/20 border border-green-700/50 rounded-lg p-4">
                    <div className="flex items-center gap-2 mb-2">
                      <span className="px-2 py-1 rounded text-xs font-medium bg-green-600/20 text-green-400 border border-green-600/50">
                        High Confidence
                      </span>
                    </div>
                    <ul className="list-disc list-inside space-y-1 text-sm">
                      <li>Clear facts with no ambiguity</li>
                      <li>Strong supporting evidence</li>
                      <li>No conflicting information</li>
                    </ul>
                  </div>

                  <div className="bg-yellow-900/20 border border-yellow-700/50 rounded-lg p-4">
                    <div className="flex items-center gap-2 mb-2">
                      <span className="px-2 py-1 rounded text-xs font-medium bg-yellow-600/20 text-yellow-400 border border-yellow-600/50">
                        Medium Confidence
                      </span>
                    </div>
                    <ul className="list-disc list-inside space-y-1 text-sm">
                      <li>Some gaps in information</li>
                      <li>Minor inconsistencies</li>
                      <li>Missing data that would strengthen conclusions</li>
                    </ul>
                  </div>

                  <div className="bg-orange-900/20 border border-orange-700/50 rounded-lg p-4">
                    <div className="flex items-center gap-2 mb-2">
                      <span className="px-2 py-1 rounded text-xs font-medium bg-orange-600/20 text-orange-400 border border-orange-600/50">
                        Low Confidence
                      </span>
                    </div>
                    <ul className="list-disc list-inside space-y-1 text-sm">
                      <li>Significant uncertainties</li>
                      <li>Conflicting data or evidence</li>
                      <li>Insufficient evidence to make strong conclusions</li>
                    </ul>
                  </div>
                </div>
              </div>

              {/* What Gets Analyzed */}
              <div>
                <h3 className="text-xl font-semibold text-blue-300 mb-3">What Gets Analyzed</h3>
                <p className="mb-3">For each agent, the ExplainabilityAgent evaluates:</p>
                <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-4">
                  <ol className="list-decimal list-inside space-y-2">
                    <li><strong>Evidence Weighting</strong> - Which specific facts influenced decisions and their weight (High/Medium/Low)</li>
                    <li><strong>Key Decisions</strong> - What alternatives were considered and why the chosen option was selected</li>
                    <li><strong>Uncertainty Factors</strong> - What creates doubt (missing info, conflicting statements, edge cases)</li>
                    <li><strong>Reasoning Chain</strong> - The logical progression from input to conclusion</li>
                  </ol>
                </div>
              </div>

              {/* Overall Confidence */}
              <div>
                <h3 className="text-xl font-semibold text-blue-300 mb-3">Overall Confidence</h3>
                <p className="leading-relaxed">
                  The "Overall Confidence" shown in the Pipeline Summary is determined by:
                </p>
                <ul className="list-disc list-inside space-y-1 mt-2 ml-4">
                  <li>Analyzing confidence across all agents</li>
                  <li>Identifying critical uncertainties that affect the entire pipeline</li>
                  <li>Considering cross-agent dependencies and how earlier agent uncertainties propagate</li>
                </ul>
              </div>

              {/* Key Insight */}
              <div className="bg-purple-900/20 border border-purple-700/50 rounded-lg p-4">
                <h3 className="text-lg font-semibold text-purple-300 mb-2">Key Insight</h3>
                <p className="text-sm leading-relaxed">
                  The confidence determination is <strong>AI-driven</strong> - the LLM analyzes all the data and applies structured criteria
                  to make transparent, explainable assessments of certainty for each stage of the claims processing pipeline.
                </p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
