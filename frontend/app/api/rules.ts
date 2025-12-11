/**
 * API Client for Rule Management
 *
 * Provides functions to interact with the rule configuration endpoints.
 */

const API_BASE = 'http://localhost:8008';

// ============================================================================
// TYPE DEFINITIONS
// ============================================================================

export interface RuleConfiguration {
  version: string;
  last_updated: string;
  metrics: Record<string, MetricConfig>;
}

export interface MetricConfig {
  enabled: boolean;
  base_score: number;
  rules: Rule[];
  min_value: number;
  max_value: number;
}

export interface Rule {
  id: string;
  name: string;
  priority: number;
  conditions: ConditionGroup;
  adjustment: Adjustment;
  enabled: boolean;
}

export interface ConditionGroup {
  operator: 'AND' | 'OR';
  criteria: Condition[];
}

export interface Condition {
  field: string;
  operator:
    | 'equals'
    | 'not_equals'
    | 'greater_than'
    | 'less_than'
    | 'greater_than_or_equal'
    | 'less_than_or_equal'
    | 'contains'
    | 'in_array';
  value: any;
}

export interface Adjustment {
  type: 'add' | 'subtract' | 'multiply' | 'set' | 'percentage';
  value: number;
}

export interface ValidationResult {
  valid: boolean;
  errors: ValidationError[];
  warnings: ValidationWarning[];
}

export interface ValidationError {
  metric?: string;
  rule_id?: string;
  field?: string;
  message: string;
}

export interface ValidationWarning {
  metric?: string;
  rule_id?: string;
  field?: string;
  message: string;
}

export interface AvailableField {
  path: string;
  type: string;
  values?: string[];
  description: string;
}

export interface AnalyticsResponse {
  ml_metrics: {
    fraud_risk?: MLPrediction;
    litigation_probability?: MLPrediction;
  };
  rule_based_metrics: Record<string, RuleBasedMetric>;
}

export interface MLPrediction {
  prediction: number;
  explainability: {
    top_contributing_features: Array<{
      feature_name: string;
      contribution: number;
    }>;
    model_confidence: string;
    model_accuracy: string;
  };
}

export interface RuleBasedMetric {
  score: number;
  base_score: number;
  adjustments: Array<{
    rule_id: string;
    rule_name: string;
    value: number;
  }>;
  factors: string[];
}

// ============================================================================
// API FUNCTIONS
// ============================================================================

/**
 * Get current rule configuration
 */
export async function getRuleConfig(): Promise<RuleConfiguration> {
  const response = await fetch(`${API_BASE}/rules/config`);

  if (!response.ok) {
    throw new Error(`Failed to fetch rule config: ${response.statusText}`);
  }

  return response.json();
}

/**
 * Update rule configuration
 */
export async function updateRuleConfig(
  config: RuleConfiguration
): Promise<{
  success: boolean;
  filepath: string;
  backup_path?: string;
  message: string;
  warnings: ValidationWarning[];
}> {
  const response = await fetch(`${API_BASE}/rules/config`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(config),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail?.message || response.statusText);
  }

  return response.json();
}

/**
 * Validate rules without saving
 */
export async function validateRules(
  config: RuleConfiguration
): Promise<ValidationResult> {
  const response = await fetch(`${API_BASE}/rules/validate`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(config),
  });

  if (!response.ok) {
    throw new Error(`Validation failed: ${response.statusText}`);
  }

  return response.json();
}

/**
 * Get available claim fields for building conditions
 */
export async function getAvailableFields(): Promise<{
  fields: AvailableField[];
}> {
  const response = await fetch(`${API_BASE}/rules/available-fields`);

  if (!response.ok) {
    throw new Error(`Failed to fetch available fields: ${response.statusText}`);
  }

  return response.json();
}

/**
 * Evaluate analytics for a claim (ML + rule-based metrics)
 */
export async function evaluateAnalytics(
  claimData: any
): Promise<AnalyticsResponse> {
  const response = await fetch(`${API_BASE}/analytics/evaluate`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(claimData),
  });

  if (!response.ok) {
    throw new Error(`Analytics evaluation failed: ${response.statusText}`);
  }

  return response.json();
}

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

/**
 * Export rule configuration to JSON file
 */
export function exportRuleConfig(config: RuleConfiguration): void {
  const blob = new Blob([JSON.stringify(config, null, 2)], {
    type: 'application/json',
  });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `metric_rules_${new Date().toISOString()}.json`;
  a.click();
  URL.revokeObjectURL(url);
}

/**
 * Import rule configuration from JSON file
 */
export async function importRuleConfig(
  file: File
): Promise<RuleConfiguration> {
  const text = await file.text();
  const config = JSON.parse(text);

  // Validate structure
  if (!config.version || !config.metrics) {
    throw new Error('Invalid configuration file format');
  }

  return config as RuleConfiguration;
}
