'use client';

import Link from 'next/link';
import { useEffect, useMemo, useState } from 'react';
import { ArrowRight, BarChart3, BookOpen, Bot, Users } from 'lucide-react';
import { api } from '@/lib/api';
import { useAuth } from '@/components/auth/AuthProvider';

type Summary = {
  users?: any[];
  modules?: any[];
  usage?: any[];
};

function StatCard({ title, value, hint }: { title: string; value: string | number; hint: string }) {
  return (
    <div className="rounded-lg border border-slate-200 bg-white p-5">
      <p className="text-sm font-medium text-slate-500">{title}</p>
      <p className="mt-2 text-3xl font-semibold text-slate-900">{value}</p>
      <p className="mt-1 text-xs text-slate-500">{hint}</p>
    </div>
  );
}

export default function DashboardPage() {
  const { user, role, organization, enabledModules } = useAuth();
  const [summary, setSummary] = useState<Summary>({});
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    Promise.allSettled([
      role === 'ORG_ADMIN' || role === 'SUPER_ADMIN' ? api.get<any[]>('/api/platform/users') : Promise.resolve([]),
      api.get<any[]>('/api/platform/modules/enabled'),
      role === 'ORG_ADMIN' || role === 'SUPER_ADMIN' ? api.get<any[]>('/api/platform/usage/summary') : Promise.resolve([]),
    ]).then((results) => {
      if (cancelled) return;
      const [users, modules, usage] = results;
      setSummary({
        users: users.status === 'fulfilled' ? users.value : [],
        modules: modules.status === 'fulfilled' ? modules.value : enabledModules,
        usage: usage.status === 'fulfilled' ? usage.value : [],
      });
      if (results.some((r) => r.status === 'rejected')) setError('Some dashboard data could not be loaded.');
    });
    return () => {
      cancelled = true;
    };
  }, [role, enabledModules]);

  const totalTokens = useMemo(
    () => (summary.usage || []).reduce((sum, item) => sum + Number(item.total_tokens || 0), 0),
    [summary.usage],
  );

  const cards =
    role === 'SUPER_ADMIN'
      ? [
          ['Organizations', 'All tenants', 'Open organization management'],
          ['Total users', summary.users?.length || 0, 'Across visible organizations'],
          ['Active subscriptions', 'Manual', 'Managed in database records'],
          ['AI usage', totalTokens, 'Tokens logged'],
          ['Estimated AI cost', `$${((summary.usage || []).reduce((s, i) => s + Number(i.cost_cents || 0), 0) / 100).toFixed(2)}`, 'Usage logs'],
        ]
      : role === 'ORG_ADMIN'
        ? [
            ['Total students', summary.users?.filter((u) => u.role === 'STUDENT').length || 0, 'Organization learners'],
            ['Active students', summary.users?.filter((u) => u.status === 'active').length || 0, 'Active users'],
            ['Average IELTS band', 'N/A', 'Appears after scored attempts'],
            ['Total attempts', 'N/A', 'IELTS attempts'],
            ['AI usage this month', totalTokens, 'Tokens logged'],
          ]
        : role === 'TEACHER'
          ? [
              ['Students', 'Organization', 'Assigned learners'],
              ['Recent attempts', 'N/A', 'Appears after practice'],
              ['IELTS overview', summary.modules?.some((m) => m.slug === 'ielts') ? 'Enabled' : 'Disabled', 'Module access'],
            ]
          : [
              ['Welcome', user?.full_name || user?.email || 'Student', organization?.name || 'Your organization'],
              ['Enabled modules', summary.modules?.length || enabledModules.length, 'Available now'],
              ['IELTS progress', 'Start', 'Practice to build history'],
              ['Recent attempts', 'None yet', 'Attempts appear after submission'],
            ];

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="mb-8 flex flex-col justify-between gap-4 md:flex-row md:items-end">
        <div>
          <h1 className="text-3xl font-semibold text-slate-900">Dashboard</h1>
          <p className="mt-2 text-sm text-slate-600">
            {organization?.name || 'Platform'} workspace for {(role || 'STUDENT').replace('_', ' ').toLowerCase()} access.
          </p>
        </div>
        <Link href="/modules/ielts/avatar-coach" className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white">
          <Bot className="h-4 w-4" />
          AI avatar coach
        </Link>
      </div>

      {error && <div className="mb-6 rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-800">{error}</div>}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-5">
        {cards.map(([title, value, hint]) => (
          <StatCard key={String(title)} title={String(title)} value={value as any} hint={String(hint)} />
        ))}
      </div>

      <div className="mt-8 grid grid-cols-1 gap-6 xl:grid-cols-3">
        <section className="rounded-lg border border-slate-200 bg-white p-5 xl:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-semibold text-slate-900">{role === 'SUPER_ADMIN' ? 'Organizations' : role === 'ORG_ADMIN' ? 'Student progress' : 'Recent attempts'}</h2>
            <Link href="/reports" className="inline-flex items-center gap-1 text-sm font-medium text-blue-700">
              Reports <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
          {(summary.users || []).length > 0 ? (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="text-xs uppercase text-slate-500">
                  <tr><th className="py-2">Name</th><th>Email</th><th>Role</th><th>Status</th></tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {(summary.users || []).slice(0, 8).map((row) => (
                    <tr key={`${row.id}-${row.organization_id}`}><td className="py-3">{row.full_name || '-'}</td><td>{row.email}</td><td>{row.role}</td><td>{row.status}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="rounded-lg bg-slate-50 p-6 text-sm text-slate-500">No recent data yet. IELTS attempts and users will appear here as your organization starts using the platform.</p>
          )}
        </section>

        <section className="rounded-lg border border-slate-200 bg-white p-5">
          <h2 className="mb-4 font-semibold text-slate-900">Continue practice</h2>
          <div className="space-y-3">
            {[
              { label: 'Reading', href: '/modules/ielts/reading', Icon: BookOpen },
              { label: 'Writing', href: '/modules/ielts/writing', Icon: BarChart3 },
              { label: 'Listening', href: '/modules/ielts/listening', Icon: Users },
              { label: 'Speaking', href: '/modules/ielts/speaking', Icon: Bot },
            ].map(({ label, href, Icon }) => (
              <Link key={label} href={href} className="flex items-center justify-between rounded-lg border border-slate-200 p-3 text-sm font-medium hover:bg-slate-50">
                <span className="flex items-center gap-2"><Icon className="h-4 w-4 text-blue-600" />{label}</span>
                <ArrowRight className="h-4 w-4 text-slate-400" />
              </Link>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
