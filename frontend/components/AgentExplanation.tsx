'use client';

import EvidenceWeightingTable from './EvidenceWeightingTable';

interface AgentExplanationProps {
  agentName: string;
  explanation: {
    reasoning_chain: string;
    evidence_weighting: Array<{ fact: string; impact: string; weight: string }>;
    key_decisions: Array<{
      decision: string;
      rationale: string;
      alternatives_considered: string[];
    }>;
    confidence_level: string;
    uncertainty_factors: string[];
  };
}

export default function AgentExplanation({ agentName, explanation }: AgentExplanationProps) {
  const getWeightColor = (weight: string) => {
    switch (weight?.toLowerCase()) {
      case 'high':
        return 'text-red-400 font-bold';
      case 'medium':
        return 'text-yellow-400 font-semibold';
      case 'low':
        return 'text-green-400';
      default:
        return 'text-gray-400';
    }
  };

  return (
    <div className="space-y-6">
      {/* Reasoning Chain */}
      <div>
        <h4 className="text-sm font-bold text-blue-300 mb-2 flex items-center gap-2">
          <span>🔗</span>
          Reasoning Chain
        </h4>
        <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-4">
          <p className="text-gray-300 text-sm leading-relaxed whitespace-pre-line">
            {explanation.reasoning_chain}
          </p>
        </div>
      </div>

      {/* Evidence Weighting */}
      {explanation.evidence_weighting && explanation.evidence_weighting.length > 0 && (
        <div>
          <h4 className="text-sm font-bold text-purple-300 mb-2 flex items-center gap-2">
            <span>⚖️</span>
            Evidence Weighting
          </h4>
          <EvidenceWeightingTable items={explanation.evidence_weighting} />
        </div>
      )}

      {/* Key Decisions */}
      {explanation.key_decisions && explanation.key_decisions.length > 0 && (
        <div>
          <h4 className="text-sm font-bold text-green-300 mb-2 flex items-center gap-2">
            <span>🎯</span>
            Key Decisions
          </h4>
          <div className="space-y-3">
            {explanation.key_decisions.map((decision, idx) => (
              <div
                key={idx}
                className="bg-gray-800/50 border border-gray-700 rounded-lg p-4"
              >
                <div className="font-semibold text-gray-100 mb-2">
                  {decision.decision}
                </div>
                <div className="text-sm text-gray-300 mb-3">
                  <span className="text-gray-500">Rationale:</span> {decision.rationale}
                </div>
                {decision.alternatives_considered && decision.alternatives_considered.length > 0 && (
                  <div className="text-sm">
                    <span className="text-gray-500">Alternatives considered:</span>
                    <ul className="mt-1 space-y-1">
                      {decision.alternatives_considered.map((alt, altIdx) => (
                        <li key={altIdx} className="text-gray-400 pl-4">
                          • {alt}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Uncertainty Factors */}
      {explanation.uncertainty_factors && explanation.uncertainty_factors.length > 0 && (
        <div>
          <h4 className="text-sm font-bold text-orange-300 mb-2 flex items-center gap-2">
            <span>⚠️</span>
            Uncertainty Factors
          </h4>
          <div className="bg-orange-900/20 border border-orange-700/50 rounded-lg p-4">
            <ul className="space-y-2">
              {explanation.uncertainty_factors.map((factor, idx) => (
                <li key={idx} className="flex items-start gap-2 text-sm text-gray-300">
                  <span className="text-orange-400 mt-0.5">⚠</span>
                  <span>{factor}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
}
