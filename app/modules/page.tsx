'use client';

import { motion } from 'framer-motion';
import ModuleCard from '@/components/ui/ModuleCard';
import { useRequireAuth } from '@/hooks/useRequireAuth';
import { useAuth } from '@/components/auth/AuthProvider';
import { useEffect, useState } from 'react';
import { api } from '@/lib/api';

type PlatformModule = {
  id: number;
  slug: string;
  name: string;
  status: string;
};

export default function ModulesPage() {
  useRequireAuth();
  const { token } = useAuth();
  const [modules, setModules] = useState<PlatformModule[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!token) return;
    api.get<PlatformModule[]>('/api/platform/modules/enabled')
      .then((data) => setModules(Array.isArray(data) ? data : []))
      .finally(() => setLoading(false));
  }, [token]);

  return (
    <div className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
      <motion.div
        initial={{ opacity: 0, y: -16 }}
        animate={{ opacity: 1, y: 0 }}
        className="mb-10"
      >
        <h1 className="text-4xl font-bold text-slate-900">Modules</h1>
        <p className="mt-3 max-w-2xl text-slate-600">
          Enable and manage learning modules for your organization.
        </p>
      </motion.div>

      {loading ? (
        <p className="text-sm text-slate-500">Loading modules...</p>
      ) : (
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2 xl:grid-cols-3">
          {modules.map((module) => (
            <ModuleCard
              key={module.id}
              title={module.name}
              description={
                module.slug === 'ielts'
                  ? 'Reading, Writing, Listening, Speaking, and Avatar Coach practice.'
                  : 'Enabled learning module.'
              }
              icon={
                <svg className="h-12 w-12" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                </svg>
              }
              isActive={module.status === 'active'}
              href={module.slug === 'ielts' ? '/modules/ielts' : undefined}
              comingSoon={module.status !== 'active'}
            />
          ))}
        </div>
      )}
    </div>
  );
}
