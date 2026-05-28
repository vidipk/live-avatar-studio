'use client';

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { useState } from 'react';
import {
  BarChart3,
  BookOpen,
  Building2,
  Gauge,
  LayoutDashboard,
  LogOut,
  Menu,
  Settings,
  Users,
  X,
} from 'lucide-react';
import { useAuth } from '@/components/auth/AuthProvider';

const navByRole = {
  STUDENT: [
    ['Dashboard', '/dashboard', LayoutDashboard],
    ['Modules', '/modules', BookOpen],
    ['IELTS', '/modules/ielts', Gauge],
    ['Reports', '/reports', BarChart3],
    ['Settings', '/settings', Settings],
  ],
  TEACHER: [
    ['Dashboard', '/dashboard', LayoutDashboard],
    ['Modules', '/modules', BookOpen],
    ['IELTS', '/modules/ielts', Gauge],
    ['Reports', '/reports', BarChart3],
    ['Settings', '/settings', Settings],
  ],
  ORG_ADMIN: [
    ['Dashboard', '/dashboard', LayoutDashboard],
    ['Modules', '/modules', BookOpen],
    ['Users', '/users', Users],
    ['Reports', '/reports', BarChart3],
    ['Usage', '/usage', Gauge],
    ['Settings', '/settings', Settings],
  ],
  SUPER_ADMIN: [
    ['Dashboard', '/dashboard', LayoutDashboard],
    ['Organizations', '/organizations', Building2],
    ['Modules', '/modules', BookOpen],
    ['Usage', '/usage', Gauge],
    ['Settings', '/settings', Settings],
  ],
} as const;

function initials(name?: string) {
  return (name || 'User')
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0])
    .join('')
    .toUpperCase();
}

export default function Navigation() {
  const pathname = usePathname();
  const router = useRouter();
  const { user, organization, role, logout } = useAuth();
  const [open, setOpen] = useState(false);
  const activeRole = (role || 'STUDENT') as keyof typeof navByRole;
  const links = navByRole[activeRole] || navByRole.STUDENT;

  const handleLogout = () => {
    logout();
    router.push('/login');
  };

  const sidebar = (
    <aside className="flex h-full w-72 flex-col border-r border-slate-200 bg-white">
      <div className="flex h-16 items-center gap-3 border-b border-slate-200 px-5">
        <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-blue-600 text-sm font-bold text-white">
          S
        </div>
        <div>
          <p className="text-sm font-semibold text-slate-900">Skillentia</p>
          <p className="text-xs text-slate-500">{organization?.name || 'AI learning platform'}</p>
        </div>
      </div>

      <nav className="flex-1 space-y-1 px-3 py-4">
        {links.map(([label, href, Icon]) => {
          const active = href === '/modules/ielts' ? pathname?.startsWith('/modules/ielts') : pathname === href;
          return (
            <Link
              key={href}
              href={href}
              onClick={() => setOpen(false)}
              className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition ${
                active ? 'bg-blue-50 text-blue-700' : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
              }`}
            >
              <Icon className="h-4 w-4" />
              {label}
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-slate-200 p-4">
        <div className="mb-3 flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-full bg-slate-100 text-xs font-bold text-slate-700">
            {initials(user?.full_name || user?.email)}
          </div>
          <div className="min-w-0">
            <p className="truncate text-sm font-medium text-slate-900">{user?.full_name || user?.email || 'Guest'}</p>
            <p className="text-xs text-slate-500">{role || 'STUDENT'}</p>
          </div>
        </div>
        {user ? (
          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-left text-sm font-medium text-slate-600 hover:bg-slate-100"
          >
            <LogOut className="h-4 w-4" />
            Logout
          </button>
        ) : (
          <Link className="block rounded-lg bg-blue-600 px-3 py-2 text-center text-sm font-medium text-white" href="/login">
            Login
          </Link>
        )}
      </div>
    </aside>
  );

  return (
    <>
      <div className="hidden lg:fixed lg:inset-y-0 lg:left-0 lg:z-40 lg:block">{sidebar}</div>
      <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/95 backdrop-blur lg:ml-72">
        <div className="flex h-16 items-center justify-between px-4 sm:px-6">
          <button
            type="button"
            aria-label="Open navigation"
            className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 lg:hidden"
            onClick={() => setOpen(true)}
          >
            <Menu className="h-5 w-5" />
          </button>
          <div>
            <p className="text-sm font-semibold text-slate-900">{organization?.name || 'Skillentia'}</p>
            <p className="text-xs text-slate-500">Modular AI tutoring platform</p>
          </div>
          <div className="rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600">{role || 'Guest'}</div>
        </div>
      </header>

      {open && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <button
            type="button"
            aria-label="Close navigation"
            className="absolute inset-0 bg-slate-900/30"
            onClick={() => setOpen(false)}
          />
          <div className="relative h-full w-72 bg-white shadow-xl">
            <button className="absolute right-3 top-3 rounded-lg p-2 text-slate-500" onClick={() => setOpen(false)} type="button">
              <X className="h-5 w-5" />
            </button>
            {sidebar}
          </div>
        </div>
      )}
    </>
  );
}
