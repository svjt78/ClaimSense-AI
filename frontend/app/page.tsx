'use client';

import { useState, useEffect, useRef } from 'react';
import TriageForm from '@/components/TriageForm';
import ResultsDisplay from '@/components/ResultsDisplay';
import LogPanel from '@/components/LogPanel';
import { TriageResponse, getTriageStatus, TriageStatusResponse } from './api/client';

export default function Home() {
  const [results, setResults] = useState<TriageResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Polling state
  const [runId, setRunId] = useState<string | null>(null);
  const [statusData, setStatusData] = useState<TriageStatusResponse | null>(null);
  const pollingIntervalRef = useRef<NodeJS.Timeout | null>(null);

  // Handle form submission - receives run_id
  const handleFormSubmit = (data: { run_id: string }) => {
    setRunId(data.run_id);
    setLoading(true);
    setResults(null);
    setError(null);
    setStatusData(null);  // Reset status data for new run
  };

  // SSE streaming effect (replaces polling)
  useEffect(() => {
    if (!runId || !loading) {
      return;
    }

    // Connect to SSE stream
    const eventSource = new EventSource(`http://localhost:8008/claims/triage/stream/${runId}`);

    eventSource.onopen = () => {
      console.log('[SSE] Connected to stream');
    };

    eventSource.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        console.log('[SSE] Received event:', data.event_type, data);

        // Handle different event types
        if (data.event_type === 'log') {
          // New log message - append to logs
          setStatusData((prev) => {
            if (!prev) {
              // Initialize with first log
              return {
                run_id: runId,
                status: 'processing',
                progress_percentage: 0,
                current_agent: null,
                logs: [data.message],
                agent_statuses: []
              };
            }
            return {
              ...prev,
              logs: [...prev.logs, data.message]
            };
          });
        } else if (data.event_type === 'progress') {
          // Progress update - update agent statuses and progress bar
          console.log('[SSE] Updating progress:', data.progress_percentage + '%');
          setStatusData((prev) => {
            const updated = {
              run_id: runId,
              status: data.status,
              progress_percentage: data.progress_percentage,
              current_agent: data.current_agent,
              logs: prev?.logs || [],
              agent_statuses: data.agent_statuses
            };
            console.log('[SSE] New statusData:', updated);
            return updated;
          });
        } else if (data.event_type === 'status_update') {
          // Final status - processing completed or failed
          if (data.status === 'completed' && data.result) {
            setResults(data.result);
            setLoading(false);
            setRunId(null);
            eventSource.close();
          } else if (data.status === 'failed') {
            setError(data.error_message || 'Triage processing failed');
            setLoading(false);
            setRunId(null);
            eventSource.close();
          }
        } else if (data.event_type === 'error') {
          setError(data.message || 'Stream error');
          setLoading(false);
          setRunId(null);
          eventSource.close();
        }
      } catch (err) {
        console.error('[SSE] Error parsing event:', err);
      }
    };

    eventSource.onerror = (err) => {
      console.error('[SSE] Connection error:', err);
      eventSource.close();
      setError('Connection to server lost');
      setLoading(false);
      setRunId(null);
    };

    // Cleanup on unmount or when dependencies change
    return () => {
      console.log('[SSE] Closing connection');
      eventSource.close();
    };
  }, [runId, loading]);

  return (
    <main className="min-h-screen bg-gray-900 text-gray-100 p-8">
      <div className="max-w-7xl mx-auto">
        <header className="mb-8">
          <h1 className="text-4xl font-bold text-blue-400 mb-2">
            ClaimSense AI
          </h1>
          <p className="text-gray-400">
            Multi-Agent Claims Triage System
          </p>
        </header>

        <TriageForm
          onSubmit={handleFormSubmit}
          onLoading={setLoading}
          onError={setError}
        />

        {error && (
          <div className="mt-6 p-4 bg-red-900/50 border border-red-700 rounded-lg">
            <p className="text-red-200">{error}</p>
          </div>
        )}

        {loading && !statusData && (
          <div className="mt-6 text-center">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-4 border-blue-400 border-t-transparent"></div>
            <p className="mt-4 text-gray-400">Starting triage...</p>
          </div>
        )}

        {loading && statusData && (
          <LogPanel
            logs={statusData.logs}
            agentStatuses={statusData.agent_statuses}
            progressPercentage={statusData.progress_percentage}
            currentAgent={statusData.current_agent}
          />
        )}

        {results && !loading && (
          <ResultsDisplay results={results} />
        )}
      </div>
    </main>
  );
}
