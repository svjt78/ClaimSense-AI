'use client';

import { useState } from 'react';
import { TriageResponse } from '@/app/api/client';

interface ConsolidatedReportProps {
  results: TriageResponse;
}

export default function ConsolidatedReport({ results }: ConsolidatedReportProps) {
  const [isDownloading, setIsDownloading] = useState(false);

  // Get report data from results
  const report = results.report;

  // Handle document download
  const handleGenerateDocument = async () => {
    if (!report || !report.report_markdown) {
      alert('Report data not available');
      return;
    }

    setIsDownloading(true);

    try {
      // Get claim ID from intake data
      const claimId = results.intake?.structured_claim?.claimant_name?.replace(/\s+/g, '_') ||
                      results.run_id?.substring(0, 8) ||
                      'unknown';

      const filename = `claim_report_${claimId}.md`;

      // Create blob and download
      const blob = new Blob([report.report_markdown], { type: 'text/markdown' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = filename;

      // Trigger download
      document.body.appendChild(link);
      link.click();

      // Cleanup
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);

      // Show success message
      alert(`Report downloaded as ${filename}`);
    } catch (error) {
      console.error('Failed to generate document:', error);
      alert('Failed to download report. Please try again.');
    } finally {
      setIsDownloading(false);
    }
  };

  // Render loading state if report not available
  if (!report) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-gray-400">Generating consolidated report...</p>
        </div>
      </div>
    );
  }

  // Parse markdown for better rendering
  const renderMarkdown = (markdown: string) => {
    // Simple markdown rendering - you could use a library like react-markdown for better rendering
    const lines = markdown.split('\n');

    return lines.map((line, index) => {
      // Headers
      if (line.startsWith('### ')) {
        return <h3 key={index} className="text-xl font-bold text-blue-700 mt-6 mb-3">{line.replace('### ', '')}</h3>;
      }
      if (line.startsWith('## ')) {
        return <h2 key={index} className="text-2xl font-bold text-blue-800 mt-8 mb-4 pb-2 border-b border-gray-300">{line.replace('## ', '')}</h2>;
      }
      if (line.startsWith('# ')) {
        return <h1 key={index} className="text-3xl font-bold text-blue-900 mb-6">{line.replace('# ', '')}</h1>;
      }

      // Bold text
      if (line.includes('**')) {
        const parts = line.split('**');
        return (
          <p key={index} className="text-gray-900 mb-2 leading-relaxed">
            {parts.map((part, i) => i % 2 === 1 ? <strong key={i} className="font-bold text-black">{part}</strong> : part)}
          </p>
        );
      }

      // Lists
      if (line.trim().startsWith('- ')) {
        return <li key={index} className="text-gray-900 ml-6 mb-1">{line.replace(/^\s*-\s*/, '')}</li>;
      }
      if (/^\d+\.\s/.test(line.trim())) {
        return <li key={index} className="text-gray-900 ml-6 mb-1 list-decimal">{line.replace(/^\d+\.\s*/, '')}</li>;
      }

      // Empty lines
      if (line.trim() === '') {
        return <div key={index} className="h-2"></div>;
      }

      // Regular paragraphs
      return <p key={index} className="text-gray-900 mb-2 leading-relaxed">{line}</p>;
    });
  };

  return (
    <div className="space-y-6">
      {/* Header with Download Button */}
      <div className="flex items-center justify-between mb-6 pb-4 border-b border-gray-700">
        <div>
          <h2 className="text-2xl font-bold text-white">Consolidated Claim Report</h2>
          <p className="text-sm text-gray-400 mt-1">
            Comprehensive analysis for claims management decision-making
          </p>
        </div>
        <button
          onClick={handleGenerateDocument}
          disabled={isDownloading}
          className="px-6 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 text-white font-semibold rounded-lg shadow-lg transition-all duration-200 flex items-center space-x-2"
        >
          <svg
            className="w-5 h-5"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
            />
          </svg>
          <span>{isDownloading ? 'Generating...' : 'Generate Document'}</span>
        </button>
      </div>

      {/* Executive Summary Card */}
      {report.executive_summary && (
        <div className="bg-gradient-to-r from-blue-900/30 to-purple-900/30 border border-blue-500/30 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-blue-300 mb-3 flex items-center">
            <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            Executive Summary
          </h3>
          <p className="text-gray-200 text-base leading-relaxed">{report.executive_summary}</p>
        </div>
      )}

      {/* Key Metrics Grid */}
      {report.key_metrics && (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
          <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-4">
            <div className="text-xs text-gray-400 uppercase mb-1">Severity</div>
            <div className="text-lg font-bold text-white">{report.key_metrics.estimated_severity}</div>
          </div>
          <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-4">
            <div className="text-xs text-gray-400 uppercase mb-1">Complexity</div>
            <div className="text-lg font-bold text-white">{report.key_metrics.complexity_level}</div>
          </div>
          <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-4">
            <div className="text-xs text-gray-400 uppercase mb-1">Reserve Band</div>
            <div className="text-lg font-bold text-white">{report.key_metrics.recommended_reserve_band}</div>
          </div>
          <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-4">
            <div className="text-xs text-gray-400 uppercase mb-1">Fraud Risk</div>
            <div className="text-lg font-bold text-white">{report.key_metrics.fraud_risk_indicator}</div>
          </div>
          <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-4">
            <div className="text-xs text-gray-400 uppercase mb-1">Priority</div>
            <div className="text-lg font-bold text-white">{report.key_metrics.priority_level}</div>
          </div>
        </div>
      )}

      {/* Critical Flags */}
      {report.critical_flags && report.critical_flags.length > 0 && (
        <div className="bg-red-900/20 border border-red-500/30 rounded-lg p-4">
          <h3 className="text-lg font-semibold text-red-300 mb-3 flex items-center">
            <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
            Critical Flags
          </h3>
          <ul className="space-y-1">
            {report.critical_flags.map((flag: string, index: number) => (
              <li key={index} className="text-red-200 flex items-start">
                <span className="mr-2">⚠️</span>
                <span>{flag}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Main Report Content - PDF-like formatting */}
      <div className="bg-white text-gray-900 rounded-lg shadow-2xl p-8 md:p-12 min-h-[800px]"
           style={{
             fontFamily: 'Georgia, serif',
             boxShadow: '0 10px 40px rgba(0, 0, 0, 0.3)'
           }}>
        <div className="prose prose-lg max-w-none">
          {renderMarkdown(report.report_markdown)}
        </div>
      </div>

      {/* Footer Info */}
      <div className="text-center text-sm text-gray-500 pb-4">
        <p>This report was automatically generated by ClaimSense AI</p>
        <p className="mt-1">Run ID: {results.run_id}</p>
      </div>
    </div>
  );
}
