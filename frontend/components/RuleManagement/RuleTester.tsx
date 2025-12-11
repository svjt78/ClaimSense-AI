'use client';

import React, { useState } from 'react';
import { evaluateAnalytics, type RuleConfiguration } from '@/app/api/rules';

interface RuleTesterProps {
  config: RuleConfiguration;
}

export function RuleTester({ config }: RuleTesterProps) {
  const [claimData, setClaimData] = useState<string>('');
  const [results, setResults] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const sampleClaims = {
    'Auto Accident - High Complexity': {
      intake: {
        structured_claim: {
          estimated_severity: 'High',
          loss_type: 'Auto Accident',
        },
      },
      triage: {
        complexity: 'High',
        processing_time_days: 45,
      },
      coverage: {
        coverage_applicability: 'Applicable',
      },
      evidence: {
        key_facts: ['Witness present', 'Police report', 'Photos available', 'Medical records'],
        evidence_quality: 8,
      },
    },
    'Fire - Medium Complexity': {
      intake: {
        structured_claim: {
          estimated_severity: 'Medium',
          loss_type: 'Fire',
        },
      },
      triage: {
        complexity: 'Medium',
        processing_time_days: 21,
      },
      coverage: {
        coverage_applicability: 'Unclear',
      },
      evidence: {
        key_facts: ['Fire report', 'Damage photos'],
        evidence_quality: 5,
      },
    },
    'Water Damage - Low Complexity': {
      intake: {
        structured_claim: {
          estimated_severity: 'Low',
          loss_type: 'Water Damage',
        },
      },
      triage: {
        complexity: 'Low',
        processing_time_days: 7,
      },
      coverage: {
        coverage_applicability: 'Applicable',
      },
      evidence: {
        key_facts: ['Photos'],
        evidence_quality: 3,
      },
    },
  };

  const handleLoadSample = (sampleName: string) => {
    const sample = sampleClaims[sampleName as keyof typeof sampleClaims];
    setClaimData(JSON.stringify(sample, null, 2));
    setResults(null);
    setError(null);
  };

  const handleTest = async () => {
    if (!claimData.trim()) {
      setError('Please enter claim data');
      return;
    }

    setLoading(true);
    setError(null);
    setResults(null);

    try {
      const data = JSON.parse(claimData);
      const analyticsResults = await evaluateAnalytics(data);
      setResults(analyticsResults);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to evaluate claim');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-6">
      <h2 className="text-lg font-semibold text-gray-100 mb-4">🧪 Rule Tester</h2>

      {/* Sample Claims */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-300 mb-2">
          Load Sample Claim:
        </label>
        <div className="flex gap-2 flex-wrap">
          {Object.keys(sampleClaims).map((name) => (
            <button
              key={name}
              onClick={() => handleLoadSample(name)}
              className="px-3 py-1 bg-gray-700 text-gray-200 rounded text-sm hover:bg-gray-600 transition"
            >
              {name}
            </button>
          ))}
        </div>
      </div>

      {/* Claim Data Input */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-300 mb-2">
          Claim Data (JSON):
        </label>
        <textarea
          value={claimData}
          onChange={(e) => setClaimData(e.target.value)}
          className="w-full h-64 px-3 py-2 bg-gray-900 border border-gray-600 rounded text-gray-100 font-mono text-sm focus:border-blue-500 focus:outline-none"
          placeholder='{"intake": {...}, "triage": {...}, ...}'
        />
      </div>

      {/* Test Button */}
      <div className="mb-4">
        <button
          onClick={handleTest}
          disabled={loading || !claimData.trim()}
          className="px-6 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition font-medium disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {loading ? 'Testing...' : '▶️ Test Rules'}
        </button>
      </div>

      {/* Error */}
      {error && (
        <div className="bg-red-900/30 border border-red-700 rounded-lg p-4 mb-4">
          <div className="text-red-100 font-semibold mb-1">Error:</div>
          <div className="text-red-200 text-sm">{error}</div>
        </div>
      )}

      {/* Results */}
      {results && (
        <div className="space-y-4">
          <h3 className="font-semibold text-gray-100">Results:</h3>

          {/* Rule-Based Metrics */}
          {results.rule_based_metrics &&
            Object.entries(results.rule_based_metrics).map(([metricName, data]: [string, any]) => (
              <div
                key={metricName}
                className="bg-gray-900/50 border border-gray-600 rounded-lg p-4"
              >
                <div className="flex justify-between items-start mb-3">
                  <h4 className="font-semibold text-gray-100 capitalize">
                    {metricName.replace(/_/g, ' ')}
                  </h4>
                  <div className="text-2xl font-bold text-blue-400">{data.score}%</div>
                </div>

                <div className="space-y-2 text-sm">
                  <div className="flex justify-between text-gray-400">
                    <span>Base Score:</span>
                    <span className="font-mono">{data.base_score}%</span>
                  </div>

                  {data.adjustments && data.adjustments.length > 0 && (
                    <div>
                      <div className="text-gray-400 mb-1">Adjustments:</div>
                      <ul className="space-y-1 ml-4">
                        {data.adjustments.map((adj: any, i: number) => (
                          <li key={i} className="text-gray-300">
                            <span className="font-semibold">{adj.rule_name}:</span>{' '}
                            <span
                              className={`font-mono ${
                                adj.value >= 0 ? 'text-green-400' : 'text-red-400'
                              }`}
                            >
                              {adj.value >= 0 ? '+' : ''}
                              {adj.value}
                            </span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {data.factors && data.factors.length > 0 && (
                    <div>
                      <div className="text-gray-400 mb-1">Factors:</div>
                      <ul className="space-y-1 ml-4 list-disc">
                        {data.factors.map((factor: string, i: number) => (
                          <li key={i} className="text-gray-300">
                            {factor}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>
            ))}
        </div>
      )}
    </div>
  );
}
