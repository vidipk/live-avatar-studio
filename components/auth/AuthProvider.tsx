'use client';

import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { API_BASE_URL, api, clearAuthToken, getAuthToken } from '@/lib/api';

export type Role = 'SUPER_ADMIN' | 'ORG_ADMIN' | 'TEACHER' | 'STUDENT' | string;

export type User = {
  id?: string | number;
  email?: string;
  username?: string;
  name?: string;
  full_name?: string;
  organization_id?: number;
  organization_name?: string;
  role?: Role;
};

export type Organization = {
  id: number;
  name: string;
  status?: string;
};

export type EnabledModule = {
  id: number;
  slug: string;
  name: string;
  status: string;
};

type AuthContextValue = {
  user: User | null;
  organization: Organization | null;
  role: Role | null;
  enabledModules: EnabledModule[];
  token: string | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  signup: (email: string, password: string, full_name?: string) => Promise<void>;
  logout: () => void;
  refreshUser: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | undefined>(undefined);
const USER_KEY = 'user';

function cacheUser(user: User | null) {
  if (typeof window === 'undefined') return;
  if (!user) localStorage.removeItem(USER_KEY);
  else localStorage.setItem(USER_KEY, JSON.stringify(user));
}

function storeLogin(token: string, user: User | null) {
  if (typeof window === 'undefined') return;
  localStorage.setItem('auth_token', token);
  if (user?.email) {
    localStorage.setItem('email', user.email);
    localStorage.setItem('userId', String(user.id || user.email));
  }
  cacheUser(user);
}

function normalizeUser(raw: any): User {
  const email = String(raw?.email || '').trim();
  const username = raw?.username || (email ? email.split('@')[0] : undefined);
  return {
    ...raw,
    email,
    username,
    name: raw?.name || raw?.full_name || username,
    full_name: raw?.full_name || raw?.name || username,
  };
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [organization, setOrganization] = useState<Organization | null>(null);
  const [enabledModules, setEnabledModules] = useState<EnabledModule[]>([]);
  const [token, setToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = useCallback(async () => {
    const nextToken = getAuthToken();
    setToken(nextToken);

    if (!nextToken) {
      setUser(null);
      setOrganization(null);
      setEnabledModules([]);
      setLoading(false);
      return;
    }

    let me: User;
    try {
      me = normalizeUser(await api.get<User>('/api/auth/me'));
    } catch {
      clearAuthToken();
      setUser(null);
      setOrganization(null);
      setEnabledModules([]);
      setLoading(false);
      return;
    }
    setUser(me);
    cacheUser(me);
    setOrganization(
      me.organization_id
        ? { id: me.organization_id, name: me.organization_name || 'Organization' }
        : null,
    );

    try {
      const modules = await api.get<EnabledModule[]>('/api/platform/modules/enabled');
      setEnabledModules(Array.isArray(modules) ? modules : []);
    } catch {
      setEnabledModules([]);
    }
    setLoading(false);
  }, []);

  useEffect(() => {
    let cancelled = false;
    refreshUser().finally(() => {
      if (!cancelled) setLoading(false);
    });
    return () => {
      cancelled = true;
    };
  }, [refreshUser]);

  async function login(email: string, password: string) {
    const cleanEmail = email.trim();
    if (!cleanEmail) throw new Error('Email is required');
    if (!password) throw new Error('Password is required');

    const res = await fetch(`${API_BASE_URL}/api/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: cleanEmail, password }),
    });
    if (!res.ok) throw new Error((await res.text()) || 'Invalid credentials');

    const data = await res.json();
    const accessToken = data?.access_token || data?.token;
    if (!accessToken) throw new Error('Login failed: token missing');

    storeLogin(accessToken, normalizeUser(data?.user || { email: cleanEmail }));
    await refreshUser();
  }

  async function signup(email: string, password: string, full_name?: string) {
    const cleanEmail = email.trim();
    if (!cleanEmail) throw new Error('Email is required');
    if (!password) throw new Error('Password is required');

    const res = await fetch(`${API_BASE_URL}/api/auth/signup`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: cleanEmail, password, full_name: full_name?.trim() || null }),
    });
    if (!res.ok) throw new Error((await res.text()) || 'Signup failed');

    const data = await res.json();
    const accessToken = data?.access_token || data?.token;
    if (accessToken) {
      storeLogin(accessToken, normalizeUser(data?.user || { email: cleanEmail, full_name }));
      await refreshUser();
    }
  }

  function logout() {
    clearAuthToken();
    setToken(null);
    setUser(null);
    setOrganization(null);
    setEnabledModules([]);
  }

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      organization,
      role: user?.role || null,
      enabledModules,
      token,
      loading,
      login,
      signup,
      logout,
      refreshUser,
    }),
    [user, organization, enabledModules, token, loading, refreshUser],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
