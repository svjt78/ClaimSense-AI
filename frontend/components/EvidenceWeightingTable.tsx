'use client';

interface EvidenceWeightingTableProps {
  items: Array<{
    fact: string;
    impact: string;
    weight: string;
  }>;
}

export default function EvidenceWeightingTable({ items }: EvidenceWeightingTableProps) {
  const getWeightBadge = (weight: string) => {
    switch (weight?.toLowerCase()) {
      case 'high':
        return (
          <span className="px-2 py-1 rounded text-xs font-bold bg-red-600/20 text-red-400 border border-red-600/50">
            HIGH
          </span>
        );
      case 'medium':
        return (
          <span className="px-2 py-1 rounded text-xs font-semibold bg-yellow-600/20 text-yellow-400 border border-yellow-600/50">
            MEDIUM
          </span>
        );
      case 'low':
        return (
          <span className="px-2 py-1 rounded text-xs font-medium bg-green-600/20 text-green-400 border border-green-600/50">
            LOW
          </span>
        );
      default:
        return (
          <span className="px-2 py-1 rounded text-xs bg-gray-600/20 text-gray-400 border border-gray-600/50">
            {weight}
          </span>
        );
    }
  };

  if (!items || items.length === 0) {
    return (
      <div className="text-sm text-gray-500 italic">
        No evidence weighting data available
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full border border-gray-700 rounded-lg overflow-hidden">
        <thead className="bg-gray-800">
          <tr>
            <th className="px-4 py-3 text-left text-xs font-semibold text-gray-300 border-b border-gray-700">
              Fact / Evidence
            </th>
            <th className="px-4 py-3 text-left text-xs font-semibold text-gray-300 border-b border-gray-700">
              Impact on Decision
            </th>
            <th className="px-4 py-3 text-center text-xs font-semibold text-gray-300 border-b border-gray-700">
              Weight
            </th>
          </tr>
        </thead>
        <tbody className="bg-gray-900/30">
          {items.map((item, idx) => (
            <tr
              key={idx}
              className="border-b border-gray-700/50 last:border-0 hover:bg-gray-800/30 transition-colors"
            >
              <td className="px-4 py-3 text-sm text-gray-300">
                <span className="italic text-blue-300">"{item.fact}"</span>
              </td>
              <td className="px-4 py-3 text-sm text-gray-400">{item.impact}</td>
              <td className="px-4 py-3 text-center">{getWeightBadge(item.weight)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
