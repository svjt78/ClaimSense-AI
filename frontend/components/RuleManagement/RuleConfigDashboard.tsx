'use client';

import React, { useState, useEffect } from 'react';
import {
  getRuleConfig,
  updateRuleConfig,
  exportRuleConfig,
  importRuleConfig,
  type RuleConfiguration,
  type MetricConfig,
} from '@/app/api/rules';
import { MetricRuleEditor } from './MetricRuleEditor';

export function RuleConfigDashboard() {
  const [config, setConfig] = useState<RuleConfiguration | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [editingMetric, setEditingMetric] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    loadConfig();
  }, []);

  const loadConfig = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getRuleConfig();
      setConfig(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load configuration');
    } finally {
      setLoading(false);
    }
  };

  const handleExport = () => {
    if (!config) return;
    exportRuleConfig(config);
  };

  const handleImport = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    try {
      const importedConfig = await importRuleConfig(file);

      // Update the config
      setSaving(true);
      await updateRuleConfig(importedConfig);
      setConfig(importedConfig);
      alert('Configuration imported successfully!');
    } catch (err) {
      alert(`Import failed: ${err instanceof Error ? err.message : 'Unknown error'}`);
    } finally {
      setSaving(false);
      // Reset file input
      event.target.value = '';
    }
  };

  const handleSaveMetric = async (metricName: string, updatedConfig: MetricConfig) => {
    if (!config) return;

    const newConfig: RuleConfiguration = {
      ...config,
      metrics: {
        ...config.metrics,
        [metricName]: updatedConfig,
      },
    };

    setSaving(true);
    try {
      await updateRuleConfig(newConfig);
      setConfig(newConfig);
      setEditingMetric(null);
      alert('Metric configuration saved successfully!');
    } catch (err) {
      alert(`Save failed: ${err instanceof Error ? err.message : 'Unknown error'}`);
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-400">Loading configuration...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center h-64">
        <div className="text-red-400 mb-4">Error: {error}</div>
        <button
          onClick={loadConfig}
          className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
        >
          Retry
        </button>
      </div>
    );
  }

  if (!config) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-400">No configuration found</div>
      </div>
    );
  }

  // If editing a specific metric, show the editor
  if (editingMetric) {
    return (
      <MetricRuleEditor
        metricName={editingMetric}
        config={config.metrics[editingMetric]}
        onSave={(updatedConfig) => handleSaveMetric(editingMetric, updatedConfig)}
        onCancel={() => setEditingMetric(null)}
        saving={saving}
      />
    );
  }

  return (
    <div className="p-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-100">Risk Metrics Configuration</h1>
          <p className="text-gray-400 mt-2">
            Configure rules for Settlement Likelihood and Customer Satisfaction metrics
          </p>
        </div>
        <div className="flex gap-2">
          <label className="px-4 py-2 bg-gray-700 text-white rounded hover:bg-gray-600 cursor-pointer transition">
            📥 Import
            <input
              type="file"
              accept=".json"
              onChange={handleImport}
              className="hidden"
              disabled={saving}
            />
          </label>
          <button
            onClick={handleExport}
            className="px-4 py-2 bg-gray-700 text-white rounded hover:bg-gray-600 transition"
            disabled={saving}
          >
            📤 Export
          </button>
        </div>
      </div>

      {/* Info Banner */}
      <div className="bg-blue-900/30 border border-blue-700 rounded-lg p-4 mb-6">
        <div className="flex items-start gap-3">
          <span className="text-2xl">ℹ️</span>
          <div>
            <h3 className="font-semibold text-blue-100 mb-1">About Configurable Metrics</h3>
            <p className="text-blue-200 text-sm">
              You can create rules that adjust metric scores based on claim attributes.
              Rules are evaluated in priority order (lower number = higher priority).
              Fraud Risk and Litigation Probability remain ML-powered and cannot be configured.
            </p>
          </div>
        </div>
      </div>

      {/* Metric Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {Object.entries(config.metrics).map(([metricName, metricConfig]) => (
          <MetricCard
            key={metricName}
            metricName={metricName}
            config={metricConfig}
            onEdit={() => setEditingMetric(metricName)}
          />
        ))}
      </div>

      {/* Config Info */}
      <div className="mt-8 p-4 bg-gray-800/50 border border-gray-700 rounded-lg">
        <div className="text-sm text-gray-400">
          <div className="flex justify-between mb-2">
            <span>Version:</span>
            <span className="text-gray-300">{config.version}</span>
          </div>
          <div className="flex justify-between">
            <span>Last Updated:</span>
            <span className="text-gray-300">
              {new Date(config.last_updated).toLocaleString()}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}

interface MetricCardProps {
  metricName: string;
  config: MetricConfig;
  onEdit: () => void;
}

function MetricCard({ metricName, config, onEdit }: MetricCardProps) {
  const displayName = metricName
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (l) => l.toUpperCase());

  const icon = metricName.includes('settlement') ? '🤝' :
                metricName.includes('satisfaction') ? '😊' :
                metricName.includes('value') ? '💰' :
                metricName.includes('reserve') ? '📊' : '📈';

  return (
    <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-6 hover:border-gray-600 transition">
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center gap-3">
          <span className="text-3xl">{icon}</span>
          <div>
            <h2 className="text-lg font-semibold text-gray-100">{displayName}</h2>
            <div className="flex items-center gap-2 mt-1">
              {config.enabled ? (
                <span className="px-2 py-0.5 bg-green-900/40 text-green-300 text-xs rounded">
                  ✓ Enabled
                </span>
              ) : (
                <span className="px-2 py-0.5 bg-gray-700 text-gray-400 text-xs rounded">
                  Disabled
                </span>
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="space-y-3 mb-4">
        <div className="flex justify-between text-sm">
          <span className="text-gray-400">Base Score:</span>
          <span className="text-gray-200 font-mono">{config.base_score}%</span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-gray-400">Active Rules:</span>
          <span className="text-gray-200 font-mono">
            {config.rules.filter(r => r.enabled).length} / {config.rules.length}
          </span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-gray-400">Range:</span>
          <span className="text-gray-200 font-mono">
            {config.min_value} - {config.max_value}
          </span>
        </div>
      </div>

      <button
        onClick={onEdit}
        className="w-full px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition font-medium"
      >
        Edit Rules
      </button>
    </div>
  );
}
