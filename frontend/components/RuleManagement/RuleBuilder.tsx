'use client';

import React, { useState } from 'react';
import type { Rule, Condition } from '@/app/api/rules';
import { ConditionEditor } from './ConditionEditor';

interface RuleBuilderProps {
  rule: Rule;
  onSave: (rule: Rule) => void;
  onCancel: () => void;
}

export function RuleBuilder({ rule: initialRule, onSave, onCancel }: RuleBuilderProps) {
  const [rule, setRule] = useState<Rule>(initialRule);
  const [errors, setErrors] = useState<string[]>([]);

  const handleAddCondition = () => {
    const newCondition: Condition = {
      field: 'coverage.coverage_applicability',
      operator: 'equals',
      value: 'Applicable',
    };

    setRule({
      ...rule,
      conditions: {
        ...rule.conditions,
        criteria: [...rule.conditions.criteria, newCondition],
      },
    });
  };

  const handleUpdateCondition = (index: number, condition: Condition) => {
    const newCriteria = [...rule.conditions.criteria];
    newCriteria[index] = condition;

    setRule({
      ...rule,
      conditions: {
        ...rule.conditions,
        criteria: newCriteria,
      },
    });
  };

  const handleDeleteCondition = (index: number) => {
    const newCriteria = rule.conditions.criteria.filter((_, i) => i !== index);

    setRule({
      ...rule,
      conditions: {
        ...rule.conditions,
        criteria: newCriteria,
      },
    });
  };

  const validateRule = (): boolean => {
    const newErrors: string[] = [];

    if (!rule.name.trim()) {
      newErrors.push('Rule name is required');
    }

    if (rule.conditions.criteria.length === 0) {
      newErrors.push('At least one condition is required');
    }

    if (rule.adjustment.value === 0 && rule.adjustment.type !== 'set') {
      newErrors.push('Adjustment value should not be zero');
    }

    setErrors(newErrors);
    return newErrors.length === 0;
  };

  const handleSave = () => {
    if (validateRule()) {
      onSave(rule);
    }
  };

  return (
    <div className="p-6 max-w-4xl mx-auto">
      {/* Header */}
      <div className="mb-6">
        <button
          onClick={onCancel}
          className="text-blue-400 hover:text-blue-300 mb-2 flex items-center gap-2"
        >
          ← Back
        </button>
        <h1 className="text-2xl font-bold text-gray-100">
          {initialRule.id.startsWith('rule-') && initialRule.name === 'New Rule'
            ? 'Create New Rule'
            : 'Edit Rule'}
        </h1>
      </div>

      {/* Errors */}
      {errors.length > 0 && (
        <div className="bg-red-900/30 border border-red-700 rounded-lg p-4 mb-6">
          <h3 className="font-semibold text-red-100 mb-2">⚠️ Validation Errors:</h3>
          <ul className="list-disc list-inside text-red-200 text-sm space-y-1">
            {errors.map((error, i) => (
              <li key={i}>{error}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Rule Name & Priority */}
      <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-6 mb-6">
        <h2 className="text-lg font-semibold text-gray-100 mb-4">Basic Info</h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Rule Name *
            </label>
            <input
              type="text"
              value={rule.name}
              onChange={(e) => setRule({ ...rule, name: e.target.value })}
              className="w-full px-3 py-2 bg-gray-900 border border-gray-600 rounded text-gray-100 focus:border-blue-500 focus:outline-none"
              placeholder="e.g., Clear Coverage Boost"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Priority
            </label>
            <input
              type="number"
              value={rule.priority}
              onChange={(e) =>
                setRule({ ...rule, priority: parseInt(e.target.value) || 1 })
              }
              min={1}
              className="w-full px-3 py-2 bg-gray-900 border border-gray-600 rounded text-gray-100 focus:border-blue-500 focus:outline-none"
            />
            <p className="text-xs text-gray-500 mt-1">Lower number = higher priority</p>
          </div>
        </div>
      </div>

      {/* Conditions */}
      <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-6 mb-6">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-lg font-semibold text-gray-100">
            Conditions ({rule.conditions.criteria.length})
          </h2>

          <div className="flex items-center gap-4">
            {/* AND/OR Toggle */}
            <div className="flex items-center gap-2">
              <span className="text-sm text-gray-400">Operator:</span>
              <button
                onClick={() =>
                  setRule({
                    ...rule,
                    conditions: {
                      ...rule.conditions,
                      operator: rule.conditions.operator === 'AND' ? 'OR' : 'AND',
                    },
                  })
                }
                className={`px-3 py-1 rounded text-sm font-medium transition ${
                  rule.conditions.operator === 'AND'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-700 text-gray-300'
                }`}
              >
                AND
              </button>
              <button
                onClick={() =>
                  setRule({
                    ...rule,
                    conditions: {
                      ...rule.conditions,
                      operator: rule.conditions.operator === 'OR' ? 'AND' : 'OR',
                    },
                  })
                }
                className={`px-3 py-1 rounded text-sm font-medium transition ${
                  rule.conditions.operator === 'OR'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-700 text-gray-300'
                }`}
              >
                OR
              </button>
            </div>

            <button
              onClick={handleAddCondition}
              className="px-3 py-1 bg-green-600 text-white rounded text-sm hover:bg-green-700 transition"
            >
              + Add Condition
            </button>
          </div>
        </div>

        {rule.conditions.criteria.length === 0 ? (
          <div className="text-center py-8 text-gray-400">
            No conditions. Click &quot;Add Condition&quot; to create one.
          </div>
        ) : (
          <div className="space-y-3">
            {rule.conditions.criteria.map((condition, index) => (
              <div key={index} className="relative">
                {index > 0 && (
                  <div className="absolute -top-2 left-4 px-2 py-0.5 bg-gray-700 text-gray-300 text-xs rounded">
                    {rule.conditions.operator}
                  </div>
                )}
                <ConditionEditor
                  condition={condition}
                  onChange={(updated) => handleUpdateCondition(index, updated)}
                  onDelete={() => handleDeleteCondition(index)}
                />
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Adjustment */}
      <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-6 mb-6">
        <h2 className="text-lg font-semibold text-gray-100 mb-4">Adjustment</h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Type
            </label>
            <select
              value={rule.adjustment.type}
              onChange={(e) =>
                setRule({
                  ...rule,
                  adjustment: {
                    ...rule.adjustment,
                    type: e.target.value as any,
                  },
                })
              }
              className="w-full px-3 py-2 bg-gray-900 border border-gray-600 rounded text-gray-100 focus:border-blue-500 focus:outline-none"
            >
              <option value="add">Add (+)</option>
              <option value="subtract">Subtract (-)</option>
              <option value="multiply">Multiply (×)</option>
              <option value="set">Set (=)</option>
              <option value="percentage">Percentage (%)</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Value
            </label>
            <input
              type="number"
              value={rule.adjustment.value}
              onChange={(e) =>
                setRule({
                  ...rule,
                  adjustment: {
                    ...rule.adjustment,
                    value: parseFloat(e.target.value) || 0,
                  },
                })
              }
              step={rule.adjustment.type === 'multiply' ? 0.1 : 1}
              className="w-full px-3 py-2 bg-gray-900 border border-gray-600 rounded text-gray-100 focus:border-blue-500 focus:outline-none"
            />
          </div>
        </div>

        {/* Adjustment Preview */}
        <div className="mt-4 p-3 bg-gray-900/50 rounded border border-gray-600">
          <div className="text-sm text-gray-400">Preview:</div>
          <div className="text-gray-200 font-mono mt-1">
            {rule.adjustment.type === 'add' && `score + ${rule.adjustment.value}`}
            {rule.adjustment.type === 'subtract' && `score - ${rule.adjustment.value}`}
            {rule.adjustment.type === 'multiply' && `score × ${rule.adjustment.value}`}
            {rule.adjustment.type === 'set' && `score = ${rule.adjustment.value}`}
            {rule.adjustment.type === 'percentage' &&
              `score × (1 + ${rule.adjustment.value}%)`}
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="flex justify-end gap-3">
        <button
          onClick={onCancel}
          className="px-6 py-2 bg-gray-700 text-white rounded hover:bg-gray-600 transition"
        >
          Cancel
        </button>
        <button
          onClick={handleSave}
          className="px-6 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition font-medium"
        >
          Save Rule
        </button>
      </div>
    </div>
  );
}
