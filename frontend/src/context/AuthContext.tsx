"use client";
import React, {createContext, useContext, useEffect, useRef, useState} from 'react';
import {usePathname, useRouter} from 'next/navigation';
import api, {browserCsrf, setBrowserSession} from '@/lib/api';

interface Profile {
  sub: string; email: string; role: 'OWNER' | 'AGENT'; shop_id: string | null; is_superadmin: boolean; exp: number;
  email_verified?: boolean; subscription_tier?: string; subscription_expires_at?: string | null;
}
interface Session {user: Omit<Profile,'sub'|'exp'> & {id: string}; expires_at: number; session_id: string; csrf_token: string}
interface AuthContextType {
  /** Opaque view identifier, never a JWT or an authentication credential. */
  token: string | null; user: Profile | null; isLoading: boolean;
  login: (nextPath?: string) => Promise<void>; logout: () => Promise<void>;
}
const AuthContext = createContext<AuthContextType | undefined>(undefined);
let restoring: Promise<Session | null> | null = null;
function restoreSession() {
  if (!restoring) restoring = (async () => {
    if (sessionStorage.getItem('tokoai_logout_pending')) {
      await api.post('/auth/browser-clear'); sessionStorage.removeItem('tokoai_logout_pending'); return null;
    }
    const legacy = localStorage.getItem('tokoai_token');
    if (legacy) {
      try { await api.post('/auth/browser-exchange', undefined, {headers:{Authorization:`Bearer ${legacy}`}}); }
      finally { localStorage.removeItem('tokoai_token'); }
    }
    return (await api.get<Session>('/auth/session')).data;
  })().finally(() => { restoring = null; });
  return restoring;
}
export function AuthProvider({children}: {children: React.ReactNode}) {
  const [token, setToken] = useState<string | null>(null);
  const [user, setUser] = useState<Profile | null>(null);
  const [isLoading, setLoading] = useState(true);
  const generation = useRef(0), redirected = useRef(false);
  const router = useRouter(), pathname = usePathname();
  const apply = (session: Session) => {
    setBrowserSession(session.csrf_token, session.session_id);
    setToken(session.session_id); setUser({...session.user, sub:session.user.id, exp:session.expires_at});
  };
  useEffect(() => {
    let active = true;
    const epoch = generation.current;
    void restoreSession().then(session => {
      if (active && epoch === generation.current && session) {
        setBrowserSession(session.csrf_token, session.session_id); setToken(session.session_id);
        setUser({...session.user, sub:session.user.id, exp:session.expires_at});
      }
    }).catch(() => {}).finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);
  useEffect(() => {
    if (isLoading) return;
    const publicPath = ['/', '/login', '/register', '/forgot-password', '/reset-password', '/verify-email'].includes(pathname || '');
    if (!token && !publicPath) router.replace('/login');
    else if (token && ['/login','/register'].includes(pathname || '') && !redirected.current) {
      router.replace(user?.is_superadmin ? '/dashboard/admin' : user?.role === 'AGENT' ? '/dashboard/inbox' : '/dashboard');
    }
  }, [isLoading,token,user,pathname,router]);
  const login = async (nextPath?: string) => {
    const current = ++generation.current;
    setBrowserSession('', '');
    const {data} = await api.get<Session>('/auth/session');
    if (current !== generation.current) return;
    apply(data); redirected.current = true; sessionStorage.removeItem('tokoai_logout_pending');
    localStorage.setItem('tokoai_session_epoch', crypto.randomUUID());
    router.push(nextPath || (data.user.is_superadmin ? '/dashboard/admin' : data.user.role === 'AGENT' ? '/dashboard/inbox' : '/dashboard'));
  };
  const logout = async () => {
    ++generation.current;
    sessionStorage.setItem('tokoai_logout_pending','1');
    const revoke = api.post('/auth/logout', undefined, {headers:{'X-CSRF-Token':browserCsrf()}});
    setBrowserSession('', ''); setToken(null); setUser(null);
    localStorage.setItem('tokoai_session_epoch',crypto.randomUUID()); router.push('/login');
    try { await revoke; sessionStorage.removeItem('tokoai_logout_pending'); }
    catch { try { await api.post('/auth/browser-clear'); sessionStorage.removeItem('tokoai_logout_pending'); } catch {} router.replace('/login?logout=local'); }
  };
  useEffect(() => {
    const clear = () => { ++generation.current; setBrowserSession('', ''); setToken(null); setUser(null); };
    const sync = (event: StorageEvent) => { if (event.key === 'tokoai_session_epoch') clear(); };
    window.addEventListener('storage',sync); window.addEventListener('tokoai-session-invalid',clear);
    const timer = user ? setTimeout(clear,Math.max(0,user.exp*1000-Date.now())) : undefined;
    return () => { window.removeEventListener('storage',sync); window.removeEventListener('tokoai-session-invalid',clear); if (timer !== undefined) clearTimeout(timer); };
  },[user]);
  return <AuthContext.Provider value={{token,user,isLoading,login,logout}}>{!isLoading && children}</AuthContext.Provider>;
}
export function useAuth() { const value=useContext(AuthContext); if (!value) throw new Error('useAuth requires AuthProvider'); return value; }
