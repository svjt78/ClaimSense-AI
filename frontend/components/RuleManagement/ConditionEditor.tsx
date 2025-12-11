'use client';

import React, { useState, useEffect } from 'react';
import type { Condition, AvailableField } from '@/app/api/rules';
import { getAvailableFields } from '@/app/api/rules';

interface ConditionEditorProps {
  condition: Condition;
  onChange: (condition: Condition) => void;
  onDelete: () => void;
}

export function ConditionEditor({ condition, onChange, onDelete }: ConditionEditorProps) {
  const [fields, setFields] = useState<AvailableField[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadFields = async () => {
      try {
        const data = await getAvailableFields();
        setFields(data.fields);
      } catch (error) {
        console.error('Failed to load available fields:', error);
      } finally {
        setLoading(false);
      }
    };

    loadFields();
  }, []);

  const selectedField = fields.find((f) => f.path === condition.field);

  // Get appropriate operators based on field type
  const getOperatorsForField = (fieldType: string) => {
    const baseOperators = [
      { value: 'equals', label: 'Equals (=)' },
      { value: 'not_equals', label: 'Not Equals (≠)' },
    ];

    if (fieldType === 'number') {
      return [
        ...baseOperators,
        { value: 'greater_than', label: 'Greater Than (>)' },
        { value: 'less_than', label: 'Less Than (<)' },
        { value: 'greater_than_or_equal', label: 'Greater Than or Equal (≥)' },
        { value: 'less_than_or_equal', label: 'Less Than or Equal (≤)' },
      ];
    }

    if (fieldType === 'string') {
      return [
        ...baseOperators,
        { value: 'contains', label: 'Contains' },
        { value: 'in_array', label: 'In Array' },
      ];
    }

    if (fieldType === 'array') {
      return baseOperators;
    }

    return baseOperators;
  };

  const operators = getOperatorsForField(selectedField?.type || 'string');

  const renderValueInput = () => {
    if (loading) {
      return (
        <input
          type="text"
          value={condition.value}
          disabled
          className="w-full px-3 py-2 bg-gray-800 border border-gray-600 rounded text-gray-400"
        />
      );
    }

    // If field has predefined values, show dropdown
    if (selectedField?.values && selectedField.values.length > 0) {
      return (
        <select
          value={condition.value}
          onChange={(e) => onChange({ ...condition, value: e.target.value })}
          className="w-full px-3 py-2 bg-gray-900 border border-gray-600 rounded text-gray-100 focus:border-blue-500 focus:outline-none"
        >
          {selectedField.values.map((val) => (
            <option key={val} value={val}>
              {val}
            </option>
          ))}
        </select>
      );
    }

    // For number fields
    if (selectedField?.type === 'number') {
      return (
        <input
          type="number"
          value={condition.value}
          onChange={(e) =>
            onChange({ ...condition, value: parseFloat(e.target.value) || 0 })
          }
          className="w-full px-3 py-2 bg-gray-900 border border-gray-600 rounded text-gray-100 focus:border-blue-500 focus:outline-none"
          placeholder="Enter number"
        />
      );
    }

    // For in_array operator, allow comma-separated values
    if (condition.operator === 'in_array') {
      const arrayValue = Array.isArray(condition.value)
        ? condition.value.join(', ')
        : condition.value;

      return (
        <input
          type="text"
          value={arrayValue}
          onChange={(e) => {
            const values = e.target.value.split(',').map((v) => v.trim());
            onChange({ ...condition, value: values });
          }}
          className="w-full px-3 py-2 bg-gray-900 border border-gray-600 rounded text-gray-100 focus:border-blue-500 focus:outline-none"
          placeholder="Enter values separated by commas"
        />
      );
    }

    // Default text input
    return (
      <input
        type="text"
        value={condition.value}
        onChange={(e) => onChange({ ...condition, value: e.target.value })}
        className="w-full px-3 py-2 bg-gray-900 border border-gray-600 rounded text-gray-100 focus:border-blue-500 focus:outline-none"
        placeholder="Enter value"
      />
    );
  };

  return (
    <div className="bg-gray-900/50 border border-gray-600 rounded-lg p-4">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        {/* Field Selector */}
        <div>
          <label className="block text-xs font-medium text-gray-400 mb-1">Field</label>
          <select
            value={condition.field}
            onChange={(e) => onChange({ ...condition, field: e.target.value })}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-600 rounded text-gray-100 focus:border-blue-500 focus:outline-none text-sm"
          >
            {loading ? (
              <option>Loading...</option>
            ) : (
              fields.map((field) => (
                <option key={field.path} value={field.path}>
                  {field.path}
                </option>
              ))
            )}
          </select>
          {selectedField && (
            <p className="text-xs text-gray-500 mt-1">{selectedField.description}</p>
          )}
        </div>

        {/* Operator Selector */}
        <div>
          <label className="block text-xs font-medium text-gray-400 mb-1">Operator</label>
          <select
            value={condition.operator}
            onChange={(e) => onChange({ ...condition, operator: e.target.value as any })}
            className="w-full px-3 py-2 bg-gray-900 border border-gray-600 rounded text-gray-100 focus:border-blue-500 focus:outline-none text-sm"
          >
            {operators.map((op) => (
              <option key={op.value} value={op.value}>
                {op.label}
              </option>
            ))}
          </select>
        </div>

        {/* Value Input */}
        <div>
          <label className="block text-xs font-medium text-gray-400 mb-1">Value</label>
          <div className="flex gap-2">
            <div className="flex-1">{renderValueInput()}</div>
            <button
              onClick={onDelete}
              className="px-3 py-2 bg-red-900/40 text-red-300 rounded hover:bg-red-900/60 transition"
              title="Delete condition"
            >
              🗑️
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
