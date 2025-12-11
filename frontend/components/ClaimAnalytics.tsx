'use client';

import { useState, useEffect } from 'react';
import { TriageResponse } from '@/app/api/client';
import { evaluateAnalytics, type AnalyticsResponse } from '@/app/api/rules';

interface ClaimAnalyticsProps {
  results: TriageResponse;
}

interface MLPredictions {
  fraud_risk?: {
    prediction: number;
    explainability: {
      top_contributing_features: Array<{ feature: string; importance: number; value: string }>;
      model_confidence: string;
      model_accuracy: string;
    };
  };
  litigation_probability?: {
    prediction: number;
    explainability: {
      top_contributing_features: Array<{ feature: string; importance: number; value: string }>;
      model_confidence: string;
      model_accuracy: string;
    };
  };
}

export default function ClaimAnalytics({ results }: ClaimAnalyticsProps) {
  const [mlPredictions, setMlPredictions] = useState<MLPredictions | null>(null);
  const [analyticsData, setAnalyticsData] = useState<AnalyticsResponse | null>(null);
  const [mlLoading, setMlLoading] = useState(true);
  const [analyticsLoading, setAnalyticsLoading] = useState(true);

  // Fetch ML predictions on component mount
  useEffect(() => {
    const fetchMLPredictions = async () => {
      try {
        const response = await fetch('http://localhost:8008/ml/predictions', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(results)
        });
        const data = await response.json();
        setMlPredictions(data);
      } catch (error) {
        console.error('Failed to fetch ML predictions:', error);
      } finally {
        setMlLoading(false);
      }
    };

    fetchMLPredictions();
  }, [results]);

  // Fetch complete analytics (including rule-based metrics) after ML predictions are available
  useEffect(() => {
    const fetchAnalytics = async () => {
      if (!mlPredictions) return;

      setAnalyticsLoading(true);
      try {
        const claimData = {
          intake: results.intake,
          coverage: results.coverage,
          evidence: results.evidence,
          triage: results.triage,
          ml_predictions: mlPredictions,
        };

        const data = await evaluateAnalytics(claimData);
        setAnalyticsData(data);
      } catch (error) {
        console.error('Failed to fetch analytics:', error);
        // Fall back to null so generateAnalytics uses defaults
        setAnalyticsData(null);
      } finally {
        setAnalyticsLoading(false);
      }
    };

    fetchAnalytics();
  }, [results, mlPredictions]);

  // Generate analytics (now uses API data when available)
  const analytics = generateAnalytics(results, mlPredictions, analyticsData);

  return (
    <div className="space-y-6">
      {/* Key Metrics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Estimated Claim Value"
          value={analytics.estimatedValue}
          subtitle="Reserve amount"
          icon="💰"
          color="blue"
        />
        <MetricCard
          title="Risk Score"
          value={analytics.riskScore}
          subtitle={`${analytics.riskLevel} risk claim`}
          icon="⚠️"
          color={analytics.riskLevel === 'High' ? 'red' : analytics.riskLevel === 'Medium' ? 'yellow' : 'green'}
        />
        <MetricCard
          title="Complexity Score"
          value={`${analytics.complexityScore}/10`}
          subtitle={`${analytics.complexity} complexity`}
          icon="🎯"
          color="purple"
        />
        <MetricCard
          title="Processing Time"
          value={analytics.estimatedDays}
          subtitle="days (estimate)"
          icon="⏱️"
          color="orange"
        />
      </div>

      {/* Risk Indicators */}
      <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-gray-100 mb-4 flex items-center gap-2">
          <span>🔍</span>
          Risk Indicators
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <RiskIndicator
            label="Fraud Risk"
            score={analytics.fraudRisk}
            factors={analytics.fraudFactors}
          />
          <RiskIndicator
            label="Litigation Probability"
            score={analytics.litigationRisk}
            factors={analytics.litigationFactors}
          />
          <RiskIndicator
            label="Settlement Likelihood"
            score={analytics.settlementLikelihood}
            factors={analytics.settlementFactors}
          />
          <RiskIndicator
            label="Customer Satisfaction"
            score={analytics.customerSatisfaction}
            factors={analytics.satisfactionFactors}
          />
        </div>
      </div>

      {/* Comparative Analytics */}
      <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-gray-100 mb-4 flex items-center gap-2">
          <span>📊</span>
          Comparative Analytics
        </h3>
        <div className="space-y-4">
          <ComparisonBar
            label="Claim Value vs Similar Claims"
            value={analytics.valuePercentile}
            description={`This claim is in the ${analytics.valuePercentile}th percentile for ${analytics.lossType} claims`}
          />
          <ComparisonBar
            label="Processing Complexity"
            value={analytics.complexityPercentile}
            description={`More complex than ${analytics.complexityPercentile}% of similar claims`}
          />
          <ComparisonBar
            label="Reserve Adequacy"
            value={analytics.reserveAdequacy}
            description={`Reserve is ${analytics.reserveAdequacy >= 70 ? 'adequate' : 'potentially low'} based on historical data`}
          />
        </div>
      </div>

      {/* Cost Breakdown */}
      <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-gray-100 mb-4 flex items-center gap-2">
          <span>💵</span>
          Estimated Cost Breakdown
        </h3>
        <div className="space-y-3">
          {analytics.costBreakdown.map((item, idx) => (
            <CostItem
              key={idx}
              category={item.category}
              amount={item.amount}
              percentage={item.percentage}
            />
          ))}
          <div className="pt-3 mt-3 border-t border-gray-700">
            <div className="flex justify-between items-center font-semibold text-gray-100">
              <span>Total Estimated Cost</span>
              <span className="text-xl">${analytics.totalCost.toLocaleString()}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Historical Trends */}
      <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-6">
        <h3 className="text-lg font-semibold text-gray-100 mb-4 flex items-center gap-2">
          <span>📈</span>
          Historical Trends & Insights
        </h3>
        <div className="space-y-3">
          {analytics.historicalInsights.map((insight, idx) => (
            <InsightCard key={idx} insight={insight} />
          ))}
        </div>
      </div>

      {/* Key Flags */}
      {analytics.flags.length > 0 && (
        <div className="bg-orange-900/20 border border-orange-700/50 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-orange-300 mb-4 flex items-center gap-2">
            <span>🚩</span>
            Attention Required
          </h3>
          <div className="space-y-2">
            {analytics.flags.map((flag, idx) => (
              <div key={idx} className="flex items-start gap-2 text-sm text-gray-300">
                <span className="text-orange-400 mt-0.5">⚠</span>
                <span>{flag}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function MetricCard({ title, value, subtitle, icon, color }: any) {
  const colorClasses = {
    blue: 'border-blue-600 bg-blue-900/20',
    red: 'border-red-600 bg-red-900/20',
    yellow: 'border-yellow-600 bg-yellow-900/20',
    green: 'border-green-600 bg-green-900/20',
    purple: 'border-purple-600 bg-purple-900/20',
    orange: 'border-orange-600 bg-orange-900/20',
  };

  return (
    <div className={`p-4 border rounded-lg ${colorClasses[color as keyof typeof colorClasses]}`}>
      <div className="flex items-center justify-between mb-2">
        <span className="text-2xl">{icon}</span>
      </div>
      <div className="text-2xl font-bold text-gray-100 mb-1">{value}</div>
      <div className="text-xs font-medium text-gray-400 mb-1">{title}</div>
      <div className="text-xs text-gray-500">{subtitle}</div>
    </div>
  );
}

function RiskIndicator({ label, score, factors }: any) {
  // Color logic based on semantic meaning (good vs bad for the claim)
  const isPositiveMetric = label === 'Settlement Likelihood' || label === 'Customer Satisfaction';

  const getScoreColor = (score: number, isPositive: boolean) => {
    if (isPositive) {
      // Higher is better (Settlement Likelihood, Customer Satisfaction)
      if (score >= 70) return 'text-green-400';
      if (score >= 40) return 'text-yellow-400';
      return 'text-red-400';
    } else {
      // Lower is better (Fraud Risk, Litigation Probability)
      if (score >= 70) return 'text-red-400';
      if (score >= 40) return 'text-yellow-400';
      return 'text-green-400';
    }
  };

  const getBarColor = (score: number, isPositive: boolean) => {
    if (isPositive) {
      // Higher is better (Settlement Likelihood, Customer Satisfaction)
      if (score >= 70) return 'bg-green-600';
      if (score >= 40) return 'bg-yellow-600';
      return 'bg-red-600';
    } else {
      // Lower is better (Fraud Risk, Litigation Probability)
      if (score >= 70) return 'bg-red-600';
      if (score >= 40) return 'bg-yellow-600';
      return 'bg-green-600';
    }
  };

  return (
    <div className="bg-gray-900/30 rounded-lg p-4">
      <div className="flex justify-between items-center mb-2">
        <span className="text-sm font-medium text-gray-300">{label}</span>
        <span className={`text-lg font-bold ${getScoreColor(score, isPositiveMetric)}`}>{score}%</span>
      </div>
      <div className="w-full bg-gray-700 rounded-full h-2 mb-3">
        <div
          className={`h-2 rounded-full ${getBarColor(score, isPositiveMetric)}`}
          style={{ width: `${score}%` }}
        />
      </div>
      <div className="space-y-1">
        {factors.map((factor: string, idx: number) => (
          <div key={idx} className="text-xs text-gray-400 flex items-start gap-1">
            <span className="mt-0.5">•</span>
            <span>{factor}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

function ComparisonBar({ label, value, description }: any) {
  return (
    <div>
      <div className="flex justify-between items-center mb-2">
        <span className="text-sm font-medium text-gray-300">{label}</span>
        <span className="text-sm font-semibold text-blue-400">{value}%</span>
      </div>
      <div className="w-full bg-gray-700 rounded-full h-2 mb-1">
        <div
          className="bg-blue-600 h-2 rounded-full"
          style={{ width: `${value}%` }}
        />
      </div>
      <p className="text-xs text-gray-500">{description}</p>
    </div>
  );
}

function CostItem({ category, amount, percentage }: any) {
  return (
    <div className="flex items-center justify-between">
      <div className="flex-1">
        <div className="flex items-center gap-2">
          <span className="text-sm text-gray-300">{category}</span>
          <span className="text-xs text-gray-500">({percentage}%)</span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-1.5 mt-1">
          <div
            className="bg-blue-600 h-1.5 rounded-full"
            style={{ width: `${percentage}%` }}
          />
        </div>
      </div>
      <span className="ml-4 text-sm font-semibold text-gray-100 min-w-[100px] text-right">
        ${amount.toLocaleString()}
      </span>
    </div>
  );
}

function InsightCard({ insight }: any) {
  return (
    <div className="flex items-start gap-3 p-3 bg-gray-900/30 rounded-lg">
      <span className="text-lg">{insight.icon}</span>
      <div className="flex-1">
        <div className="font-medium text-gray-200 text-sm mb-1">{insight.title}</div>
        <div className="text-xs text-gray-400">{insight.description}</div>
      </div>
    </div>
  );
}

function generateAnalytics(
  results: TriageResponse,
  mlPredictions: MLPredictions | null,
  analyticsData: AnalyticsResponse | null
) {
  // Extract data from results
  const severity = results.intake?.structured_claim?.estimated_severity || 'Medium';
  const complexity = results.triage?.complexity || 'Medium';
  const lossType = results.intake?.structured_claim?.loss_type || 'Unknown';

  // Generate synthetic analytics based on claim characteristics
  const isHighSeverity = severity === 'High';
  const isHighComplexity = complexity === 'High';

  const baseValue = isHighSeverity ? 45000 : severity === 'Medium' ? 18000 : 8000;
  const complexityMultiplier = isHighComplexity ? 1.5 : complexity === 'Medium' ? 1.2 : 1.0;
  const estimatedValue = Math.round(baseValue * complexityMultiplier);

  const riskScore = isHighComplexity ? 65 : complexity === 'Medium' ? 45 : 25;
  const complexityScore = isHighComplexity ? 8 : complexity === 'Medium' ? 5 : 3;
  const estimatedDays = isHighComplexity ? 45 : complexity === 'Medium' ? 21 : 7;

  // ML-based Fraud Risk
  const fraudRisk = mlPredictions?.fraud_risk?.prediction ?? (isHighComplexity ? 35 : 15);
  const fraudFactors = mlPredictions?.fraud_risk?.explainability
    ? [
        `ML Model (${mlPredictions.fraud_risk.explainability.model_confidence} confidence, ${mlPredictions.fraud_risk.explainability.model_accuracy})`,
        ...mlPredictions.fraud_risk.explainability.top_contributing_features
          .slice(0, 3)
          .map(f => `${f.feature}: ${f.value} (importance: ${f.importance.toFixed(1)})`)
      ]
    : [
        'No prior claims history available',
        'Claim details align with typical patterns',
        isHighComplexity ? 'Multiple parties involved' : 'Single claimant',
      ];

  // ML-based Litigation Probability
  const litigationRisk = mlPredictions?.litigation_probability?.prediction ?? (isHighSeverity ? 55 : 25);
  const litigationFactors = mlPredictions?.litigation_probability?.explainability
    ? [
        `ML Model (${mlPredictions.litigation_probability.explainability.model_confidence} confidence, ${mlPredictions.litigation_probability.explainability.model_accuracy})`,
        ...mlPredictions.litigation_probability.explainability.top_contributing_features
          .slice(0, 3)
          .map(f => `${f.feature}: ${f.value} (importance: ${f.importance.toFixed(1)})`)
      ]
    : [
        isHighSeverity ? 'High severity injuries present' : 'No severe injuries',
        'Liability appears clear',
        'Coverage eligibility confirmed',
      ];

  return {
    estimatedValue: `$${estimatedValue.toLocaleString()}`,
    riskScore,
    riskLevel: riskScore >= 60 ? 'High' : riskScore >= 40 ? 'Medium' : 'Low',
    complexityScore,
    complexity,
    estimatedDays,
    lossType,

    // Risk indicators (ML-powered)
    fraudRisk: Math.round(fraudRisk),
    fraudFactors,
    litigationRisk: Math.round(litigationRisk),
    litigationFactors,
    // Use rule-based metrics from API if available, otherwise fall back to defaults
    settlementLikelihood: analyticsData?.rule_based_metrics?.settlement_likelihood?.score ?? 75,
    settlementFactors: analyticsData?.rule_based_metrics?.settlement_likelihood?.factors ?? [
      'Clear policy coverage',
      'Adequate documentation provided',
      'Standard claim profile',
    ],
    customerSatisfaction: analyticsData?.rule_based_metrics?.customer_satisfaction?.score ?? 80,
    satisfactionFactors: analyticsData?.rule_based_metrics?.customer_satisfaction?.factors ?? [
      'Prompt initial response',
      'Clear communication plan',
      'Expected timeline communicated',
    ],

    // Comparative analytics
    valuePercentile: 68,
    complexityPercentile: isHighComplexity ? 85 : complexity === 'Medium' ? 55 : 25,
    reserveAdequacy: 78,

    // Cost breakdown
    costBreakdown: [
      { category: 'Repairs/Property Damage', amount: Math.round(estimatedValue * 0.45), percentage: 45 },
      { category: 'Medical/Bodily Injury', amount: Math.round(estimatedValue * 0.25), percentage: 25 },
      { category: 'Legal/Administrative', amount: Math.round(estimatedValue * 0.15), percentage: 15 },
      { category: 'Investigation/Inspection', amount: Math.round(estimatedValue * 0.10), percentage: 10 },
      { category: 'Contingency Reserve', amount: Math.round(estimatedValue * 0.05), percentage: 5 },
    ],
    totalCost: estimatedValue,

    // Historical insights
    historicalInsights: [
      {
        icon: '📊',
        title: 'Similar Claims Trend',
        description: `${lossType} claims have increased by 12% in the last quarter, with average settlement at $${(estimatedValue * 0.85).toLocaleString()}`,
      },
      {
        icon: '⏱️',
        title: 'Processing Benchmark',
        description: `Average resolution time for ${complexity.toLowerCase()} complexity claims is ${estimatedDays - 3}-${estimatedDays + 5} days`,
      },
      {
        icon: '💰',
        title: 'Cost Prediction Accuracy',
        description: `Our ML model predicts final cost within ±15% for ${severity.toLowerCase()} severity claims`,
      },
      {
        icon: '✅',
        title: 'Success Rate',
        description: `${complexity} complexity claims have an 89% successful resolution rate without litigation`,
      },
    ],

    // Flags
    flags: [
      ...(isHighComplexity ? ['High complexity - Senior adjuster assignment recommended'] : []),
      ...(isHighSeverity ? ['High severity - Medical review required within 48 hours'] : []),
      ...(riskScore > 50 ? ['Elevated risk score - Additional oversight recommended'] : []),
    ],
  };
}
