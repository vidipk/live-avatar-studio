'use client';

import { useEffect, useState } from 'react';
import { api } from '@/lib/api';

export default function UsersPage() {
  const [users, setUsers] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.get<any[]>('/api/platform/users')
      .then(setUsers)
      .catch((e) => setError(e?.message || 'Unable to load users'))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-semibold text-slate-900">Users</h1>
          <p className="mt-2 text-sm text-slate-600">Manage learners, teachers, and organization admins.</p>
        </div>
        <button className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white" type="button">Invite user</button>
      </div>
      {loading ? <p className="text-sm text-slate-500">Loading users...</p> : error ? (
        <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>
      ) : users.length === 0 ? (
        <div className="rounded-lg border border-slate-200 bg-white p-8 text-sm text-slate-500">No users found.</div>
      ) : (
        <div className="overflow-hidden rounded-lg border border-slate-200 bg-white">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase text-slate-500">
              <tr><th className="px-4 py-3">Name</th><th>Email</th><th>Role</th><th>Status</th></tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users.map((u) => <tr key={`${u.id}-${u.organization_id}`}><td className="px-4 py-3">{u.full_name || '-'}</td><td>{u.email}</td><td>{u.role}</td><td>{u.status}</td></tr>)}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
