'use client';

interface AuditTrailProps {
  trail: Array<{
    stage: string;
    input_data: string;
    decision: string;
    rationale: string;
  }>;
}

export default function AuditTrail({ trail }: AuditTrailProps) {
  if (!trail || trail.length === 0) {
    return (
      <div className="text-sm text-gray-500 italic">
        No audit trail data available
      </div>
    );
  }

  return (
    <div className="relative">
      {/* Timeline line */}
      <div className="absolute left-4 top-0 bottom-0 w-0.5 bg-gradient-to-b from-blue-600 via-purple-600 to-pink-600" />

      {/* Trail items */}
      <div className="space-y-6">
        {trail.map((item, idx) => (
          <div key={idx} className="relative pl-12">
            {/* Timeline dot */}
            <div className="absolute left-2.5 top-2 w-3 h-3 rounded-full bg-blue-500 border-2 border-gray-900" />

            {/* Card */}
            <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-4">
              {/* Stage */}
              <div className="font-bold text-blue-300 mb-2">{item.stage}</div>

              {/* Input Data */}
              <div className="mb-2">
                <span className="text-xs text-gray-500 uppercase tracking-wide">Input:</span>
                <div className="text-sm text-gray-400 mt-1 italic">
                  "{item.input_data}"
                </div>
              </div>

              {/* Decision */}
              <div className="mb-2">
                <span className="text-xs text-gray-500 uppercase tracking-wide">Decision:</span>
                <div className="text-sm text-green-400 font-semibold mt-1">
                  {item.decision}
                </div>
              </div>

              {/* Rationale */}
              <div>
                <span className="text-xs text-gray-500 uppercase tracking-wide">Rationale:</span>
                <div className="text-sm text-gray-300 mt-1">
                  {item.rationale}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
