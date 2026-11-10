"use client";
import { useCallback, useEffect, useState } from 'react';
import { useAuth } from '@/context/AuthContext';
import api from './api';
import { apiErrorMessage } from './errors';

/** Never display another session's response, or translate an API failure to zero. */
export function useMerchantQuery<T>(path: string, ownerOnly = false) {
  const { token, user } = useAuth();
  const [revision, setRevision] = useState(0);
  const [result, setResult] = useState<{ key: string; data: T | null; error: string; status: number } | null>(null);
  const key = `${token}:${path}:${revision}`;
  const allowed = !!token && (!ownerOnly || user?.role === 'OWNER');
  useEffect(() => {
    if (!allowed) return;
    const controller = new AbortController();
    let active = true;
    void api.get<T>(path, { signal: controller.signal }).then(({ data }) => {
      if (data === null || data === undefined) throw new Error('Missing response');
      if (active) setResult({ key, data, error: '', status: 200 });
    }).catch(error => {
      if (!active) return;
      const status = error?.response?.status || 0;
      setResult({ key, data: null, status, error: status === 401 || status === 403
        ? 'Access denied. Sign in with a current authorized account.'
        : apiErrorMessage(error, 'Records could not be loaded. Retry to check actual data.') });
    });
    return () => { active = false; controller.abort(); };
  }, [allowed, key, path]);
  const refresh = useCallback(() => setRevision(value => value + 1), []);
  const current = result?.key === key ? result : null;
  return { data: allowed ? current?.data ?? null : null, loading: allowed && !current,
    error: allowed ? current?.error || '' : 'Access denied. This view requires an authorized account.',
    status: allowed ? current?.status || 0 : 403, refresh };
}
