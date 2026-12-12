"use client";
import { useCallback, useEffect, useState } from 'react';
import { useAuth } from '@/context/AuthContext';
import api from './api';
import { apiErrorMessage } from './errors';

function parseTotalCount(headers: Record<string, unknown> | undefined): number | null {
  if (!headers) return null;
  const raw = headers['x-total-count'] ?? headers['X-Total-Count'];
  if (raw === undefined || raw === null || raw === '') return null;
  const parsed = Number(raw);
  return Number.isInteger(parsed) && parsed >= 0 ? parsed : null;
}

/** Never display another session's response, or translate an API failure to zero. */
export function useMerchantQuery<T>(path: string, ownerOnly = false, keepPrevious = false) {
  const { token, user } = useAuth();
  const [revision, setRevision] = useState(0);
  const [result, setResult] = useState<{ token: string; key: string; data: T | null; totalCount: number | null; error: string; status: number } | null>(null);
  const key = `${token}:${path}:${revision}`;
  const allowed = !!token && (!ownerOnly || user?.role === 'OWNER');
  useEffect(() => {
    if (!allowed || !token) return;
    const controller = new AbortController();
    let active = true;
    void api.get<T>(path, { signal: controller.signal }).then(({ data, headers }) => {
      if (data === null || data === undefined) throw new Error('Missing response');
      if (active) setResult({ token, key, data, totalCount: parseTotalCount(headers as Record<string, unknown>), error: '', status: 200 });
    }).catch(error => {
      if (!active) return;
      const status = error?.response?.status || 0;
      setResult({ token, key, data: null, totalCount: null, status, error: status === 401 || status === 403
        ? 'Access denied. Sign in with a current authorized account.'
        : apiErrorMessage(error, 'Records could not be loaded. Retry to check actual data.') });
    });
    return () => { active = false; controller.abort(); };
  }, [allowed, key, path, token]);
  const refresh = useCallback(() => setRevision(value => value + 1), []);
  const exact = result?.key === key ? result : null;
  const retained = !exact && keepPrevious && result?.token === token && result.data !== null ? result : null;
  const activeResult = exact ?? retained;
  return { data: allowed ? activeResult?.data ?? null : null, totalCount: allowed ? activeResult?.totalCount ?? null : null, loading: allowed && !exact,
    error: allowed ? exact?.error || '' : 'Access denied. This view requires an authorized account.',
    status: allowed ? activeResult?.status || 0 : 403, refresh };
}
