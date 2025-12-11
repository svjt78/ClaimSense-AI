'use client';

import React, { useState } from 'react';
import type { MetricConfig, Rule } from '@/app/api/rules';
import { RuleBuilder } from './RuleBuilder';

interface MetricRuleEditorProps {
  metricName: string;
  config: MetricConfig;
  onSave: (config: MetricConfig) => void;
  onCancel: () => void;
  saving?: boolean;
}

export function MetricRuleEditor({
  metricName,
  config,
  onSave,
  onCancel,
  saving = false,
}: MetricRuleEditorProps) {
  const [editedConfig, setEditedConfig] = useState<MetricConfig>(config);
  const [editingRule, setEditingRule] = useState<{ index: number; rule: Rule } | null>(null);

  const displayName = metricName
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (l) => l.toUpperCase());

  const handleAddRule = () => {
    const newRule: Rule = {
      id: `rule-${Date.now()}`,
      name: 'New Rule',
      priority: editedConfig.rules.length + 1,
      conditions: {
        operator: 'AND',
        criteria: [],
      },
      adjustment: {
        type: 'add',
        value: 0,
      },
      enabled: true,
    };

    setEditingRule({ index: editedConfig.rules.length, rule: newRule });
  };

  const handleSaveRule = (rule: Rule) => {
    if (editingRule === null) return;

    const newRules = [...editedConfig.rules];
    newRules[editingRule.index] = rule;

    setEditedConfig({
      ...editedConfig,
      rules: newRules,
    });
    setEditingRule(null);
  };

  const handleDeleteRule = (index: number) => {
    if (!confirm('Are you sure you want to delete this rule?')) return;

    const newRules = editedConfig.rules.filter((_, i) => i !== index);
    // Re-adjust priorities
    newRules.forEach((rule, i) => {
      rule.priority = i + 1;
    });

    setEditedConfig({
      ...editedConfig,
      rules: newRules,
    });
  };

  const handleToggleRule = (index: number) => {
    const newRules = [...editedConfig.rules];
    newRules[index] = {
      ...newRules[index],
      enabled: !newRules[index].enabled,
    };

    setEditedConfig({
      ...editedConfig,
      rules: newRules,
    });
  };

  const handleMovePriority = (index: number, direction: 'up' | 'down') => {
    if (
      (direction === 'up' && index === 0) ||
      (direction === 'down' && index === editedConfig.rules.length - 1)
    ) {
      return;
    }

    const newRules = [...editedConfig.rules];
    const targetIndex = direction === 'up' ? index - 1 : index + 1;

    // Swap rules
    [newRules[index], newRules[targetIndex]] = [newRules[targetIndex], newRules[index]];

    // Update priorities
    newRules.forEach((rule, i) => {
      rule.priority = i + 1;
    });

    setEditedConfig({
      ...editedConfig,
      rules: newRules,
    });
  };

  // If editing a rule, show the rule builder
  if (editingRule !== null) {
    return (
      <RuleBuilder
        rule={editingRule.rule}
        onSave={handleSaveRule}
        onCancel={() => setEditingRule(null)}
      />
    );
  }

  return (
    <div className="p-6 max-w-5xl mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <button
            onClick={onCancel}
            className="text-blue-400 hover:text-blue-300 mb-2 flex items-center gap-2"
            disabled={saving}
          >
            ← Back to Dashboard
          </button>
          <h1 className="text-3xl font-bold text-gray-100">{displayName}</h1>
          <p className="text-gray-400 mt-1">Configure rules for this metric</p>
        </div>
      </div>

      {/* Base Configuration */}
      <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-6 mb-6">
        <h2 className="text-lg font-semibold text-gray-100 mb-4">Base Configuration</h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Enabled Toggle */}
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Status
            </label>
            <label className="flex items-center gap-3 cursor-pointer">
              <input
                type="checkbox"
                checked={editedConfig.enabled}
                onChange={(e) =>
                  setEditedConfig({ ...editedConfig, enabled: e.target.checked })
                }
                className="w-5 h-5 rounded"
              />
              <span className="text-gray-200">
                {editedConfig.enabled ? 'Enabled' : 'Disabled'}
              </span>
            </label>
          </div>

          {/* Base Score */}
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Base Score: {editedConfig.base_score}%
            </label>
            <input
              type="range"
              min={editedConfig.min_value}
              max={editedConfig.max_value}
              value={editedConfig.base_score}
              onChange={(e) =>
                setEditedConfig({
                  ...editedConfig,
                  base_score: parseFloat(e.target.value),
                })
              }
              className="w-full"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>{editedConfig.min_value}</span>
              <span>{editedConfig.max_value}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Rules Section */}
      <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-6 mb-6">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-lg font-semibold text-gray-100">
            Rules ({editedConfig.rules.length})
          </h2>
          <button
            onClick={handleAddRule}
            className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 transition"
          >
            + Add Rule
          </button>
        </div>

        {editedConfig.rules.length === 0 ? (
          <div className="text-center py-8 text-gray-400">
            No rules configured. Click &quot;Add Rule&quot; to create one.
          </div>
        ) : (
          <div className="space-y-3">
            {editedConfig.rules.map((rule, index) => (
              <RuleCard
                key={rule.id}
                rule={rule}
                index={index}
                isFirst={index === 0}
                isLast={index === editedConfig.rules.length - 1}
                onEdit={() => setEditingRule({ index, rule })}
                onDelete={() => handleDeleteRule(index)}
                onToggle={() => handleToggleRule(index)}
                onMovePriority={(direction) => handleMovePriority(index, direction)}
              />
            ))}
          </div>
        )}
      </div>

      {/* Action Buttons */}
      <div className="flex justify-end gap-3">
        <button
          onClick={onCancel}
          className="px-6 py-2 bg-gray-700 text-white rounded hover:bg-gray-600 transition"
          disabled={saving}
        >
          Cancel
        </button>
        <button
          onClick={() => onSave(editedConfig)}
          className="px-6 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition font-medium"
          disabled={saving}
        >
          {saving ? 'Saving...' : 'Save Changes'}
        </button>
      </div>
    </div>
  );
}

interface RuleCardProps {
  rule: Rule;
  index: number;
  isFirst: boolean;
  isLast: boolean;
  onEdit: () => void;
  onDelete: () => void;
  onToggle: () => void;
  onMovePriority: (direction: 'up' | 'down') => void;
}

function RuleCard({
  rule,
  index,
  isFirst,
  isLast,
  onEdit,
  onDelete,
  onToggle,
  onMovePriority,
}: RuleCardProps) {
  const adjustmentText =
    rule.adjustment.type === 'add'
      ? `+${rule.adjustment.value}`
      : rule.adjustment.type === 'subtract'
      ? `-${rule.adjustment.value}`
      : rule.adjustment.type === 'multiply'
      ? `×${rule.adjustment.value}`
      : rule.adjustment.type === 'set'
      ? `=${rule.adjustment.value}`
      : `${rule.adjustment.value}%`;

  return (
    <div
      className={`bg-gray-900/50 border rounded-lg p-4 ${
        rule.enabled ? 'border-gray-600' : 'border-gray-700 opacity-60'
      }`}
    >
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center gap-3 mb-2">
            <span className="text-sm font-mono text-gray-500">#{index + 1}</span>
            <h3 className="font-semibold text-gray-100">{rule.name}</h3>
            {!rule.enabled && (
              <span className="px-2 py-0.5 bg-gray-700 text-gray-400 text-xs rounded">
                Disabled
              </span>
            )}
          </div>

          <div className="text-sm text-gray-400 space-y-1">
            <div>
              <span className="text-gray-500">Conditions:</span>{' '}
              {rule.conditions.criteria.length} criteria ({rule.conditions.operator})
            </div>
            <div>
              <span className="text-gray-500">Adjustment:</span>{' '}
              <span className="font-mono text-blue-400">{adjustmentText}</span>
            </div>
          </div>
        </div>

        <div className="flex items-start gap-2">
          {/* Priority Controls */}
          <div className="flex flex-col gap-1">
            <button
              onClick={() => onMovePriority('up')}
              disabled={isFirst}
              className="p-1 text-gray-400 hover:text-gray-200 disabled:opacity-30 disabled:cursor-not-allowed"
              title="Move up"
            >
              ↑
            </button>
            <button
              onClick={() => onMovePriority('down')}
              disabled={isLast}
              className="p-1 text-gray-400 hover:text-gray-200 disabled:opacity-30 disabled:cursor-not-allowed"
              title="Move down"
            >
              ↓
            </button>
          </div>

          {/* Action Buttons */}
          <button
            onClick={onToggle}
            className={`px-3 py-1 rounded text-sm transition ${
              rule.enabled
                ? 'bg-green-900/40 text-green-300 hover:bg-green-900/60'
                : 'bg-gray-700 text-gray-400 hover:bg-gray-600'
            }`}
            title={rule.enabled ? 'Disable' : 'Enable'}
          >
            {rule.enabled ? '✓' : '○'}
          </button>
          <button
            onClick={onEdit}
            className="px-3 py-1 bg-blue-900/40 text-blue-300 rounded text-sm hover:bg-blue-900/60 transition"
          >
            Edit
          </button>
          <button
            onClick={onDelete}
            className="px-3 py-1 bg-red-900/40 text-red-300 rounded text-sm hover:bg-red-900/60 transition"
          >
            Delete
          </button>
        </div>
      </div>
    </div>
  );
}
