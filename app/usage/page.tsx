'use client';

import { useEffect, useState } from 'react';
import { api } from '@/lib/api';

export default function UsagePage() {
  const [summary, setSummary] = useState<any[]>([]);
  const [logs, setLogs] = useState<any[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([api.get<any[]>('/api/platform/usage/summary'), api.get<any[]>('/api/platform/usage/logs')])
      .then(([nextSummary, nextLogs]) => { setSummary(nextSummary); setLogs(nextLogs); })
      .catch((e) => setError(e?.message || 'Unable to load usage'));
  }, []);

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <h1 className="text-3xl font-semibold text-slate-900">Usage</h1>
      <p className="mt-2 text-sm text-slate-600">AI consumption and operational usage by module.</p>
      {error && <div className="mt-6 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>}
      <div className="mt-6 grid grid-cols-1 gap-4 md:grid-cols-3">
        <div className="rounded-lg border border-slate-200 bg-white p-5"><p className="text-sm text-slate-500">Requests</p><p className="mt-2 text-3xl font-semibold">{summary.reduce((s, i) => s + Number(i.requests || 0), 0)}</p></div>
        <div className="rounded-lg border border-slate-200 bg-white p-5"><p className="text-sm text-slate-500">Tokens</p><p className="mt-2 text-3xl font-semibold">{summary.reduce((s, i) => s + Number(i.total_tokens || 0), 0)}</p></div>
        <div className="rounded-lg border border-slate-200 bg-white p-5"><p className="text-sm text-slate-500">Cost</p><p className="mt-2 text-3xl font-semibold">${(summary.reduce((s, i) => s + Number(i.cost_cents || 0), 0) / 100).toFixed(2)}</p></div>
      </div>
      <div className="mt-6 rounded-lg border border-slate-200 bg-white p-5">
        <h2 className="font-semibold text-slate-900">Recent logs</h2>
        {logs.length === 0 ? <p className="mt-4 text-sm text-slate-500">No usage logs yet.</p> : <pre className="mt-4 overflow-auto rounded-lg bg-slate-50 p-4 text-xs">{JSON.stringify(logs.slice(0, 20), null, 2)}</pre>}
      </div>
    </div>
  );
}
