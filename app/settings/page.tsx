'use client';

import { useAuth } from '@/components/auth/AuthProvider';

export default function SettingsPage() {
  const { user, organization } = useAuth();
  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <h1 className="text-3xl font-semibold text-slate-900">Settings</h1>
      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <section className="rounded-lg border border-slate-200 bg-white p-5">
          <h2 className="font-semibold text-slate-900">Profile</h2>
          <dl className="mt-4 space-y-3 text-sm"><div><dt className="text-slate-500">Email</dt><dd>{user?.email || '-'}</dd></div><div><dt className="text-slate-500">Role</dt><dd>{user?.role || '-'}</dd></div></dl>
        </section>
        <section className="rounded-lg border border-slate-200 bg-white p-5">
          <h2 className="font-semibold text-slate-900">Organization</h2>
          <dl className="mt-4 space-y-3 text-sm"><div><dt className="text-slate-500">Name</dt><dd>{organization?.name || '-'}</dd></div><div><dt className="text-slate-500">ID</dt><dd>{organization?.id || '-'}</dd></div></dl>
        </section>
      </div>
    </div>
  );
}
