"use client";
import type { ConversationSummary } from "@/lib/types";

import { useState, useEffect } from "react";
import { useMerchantQuery } from "@/lib/merchant-query";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { AlertTriangle, ChevronRight, CircleHelp } from "lucide-react";
import api from "@/lib/api";
import { useAuth } from "@/context/AuthContext";

export function Topbar() {
  const settings = useMerchantQuery<{ai_enabled: boolean}>('/seller/settings', true);
  const inbox = useMerchantQuery<ConversationSummary[]>('/seller/inbox');
  const isAiActive = settings.data?.ai_enabled ?? null;
  const urgentCount = inbox.data?.filter(c => c.is_human_takeover).length ?? null;
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const pathname = usePathname();
  const { user } = useAuth();

  // Generate dynamic breadcrumb from pathname
  const getBreadcrumb = () => {
    const currentPath = pathname || "";
    if (currentPath === '/dashboard') return { section: 'Workspace', page: 'Overview' };
    if (currentPath.includes('/inbox')) return { section: 'Commerce', page: 'Live Inbox' };
    if (currentPath.includes('/knowledge-base')) return { section: 'Catalog', page: 'Product & Rules' };
    if (currentPath.includes('/orders')) return { section: 'Fulfillment', page: 'Orders & Dispatch' };
    if (currentPath.includes('/payments')) return { section: 'Finance', page: 'Bakong KHQR' };
    if (currentPath.includes('/customers')) return { section: 'CRM', page: 'Customer Directory' };
    if (currentPath.includes('/ai-setup')) return { section: 'Your assistant', page: 'Test assistant' };
    if (currentPath.includes('/analytics')) return { section: 'Workspace', page: 'Analytics' };
    if (currentPath.includes('/settings')) return { section: 'Store', page: 'Settings & Tone' };
    if (currentPath.includes('/integrations')) return { section: 'Connect', page: 'Channels' };
    if (currentPath.includes('/help')) return { section: 'Support', page: 'Merchant Help' };
    if (currentPath.includes('/consultant')) return { section: 'Workspace', page: 'Business assistant' };
    if (currentPath.includes('/admin')) return { section: 'Workspace', page: 'Platform administration' };
    return { section: 'Workspace', page: 'Merchant setup' };
  };

  const breadcrumb = getBreadcrumb();
  const refreshInbox = inbox.refresh, refreshSettings = settings.refresh;

  useEffect(() => {
    const interval = setInterval(() => { if (document.visibilityState !== 'visible') return; if (pathname !== '/dashboard/inbox') refreshInbox(); refreshSettings(); }, 6000);
    return () => clearInterval(interval);
  }, [refreshInbox, refreshSettings, pathname]);

  const handleToggleAi = async () => {
    if (user?.role !== 'OWNER' || isAiActive === null || busy) return;
    setBusy(true); setError('');
    try { await api.post('/seller/settings', { ai_enabled: !isAiActive }); settings.refresh(); }
    catch { setError('AI setting was not confirmed saved. Reload settings before retrying.'); }
    finally { setBusy(false); }
  };

  return (
    <header className="flex min-h-16 items-center justify-between gap-3 border-b border-slate-200 bg-white px-4 py-2 md:px-8">
      
      {/* Left: Breadcrumbs matching Rubick Reference ("Application > Dashboard") */}
      <div className="hidden sm:flex items-center gap-2 text-xs">
        <span className="text-slate-400 font-medium hover:text-slate-600 transition-colors">
          {breadcrumb.section}
        </span>
        <ChevronRight size={13} className="text-slate-300" />
        <span className="text-[#0F172A] font-bold">
          {breadcrumb.page}
        </span>
      </div>

      {error && <p role="alert" className="text-xs text-rose-700 max-w-xs">{error}</p>}
      {/* Right Controls */}
      <div className="ml-auto flex items-center gap-1 sm:gap-3">
        <Link href="/dashboard/help" aria-label="Open merchant help" className="inline-flex min-h-11 min-w-11 items-center justify-center rounded-lg text-slate-600 hover:bg-slate-100 focus-visible:outline-2 focus-visible:outline-blue-600"><CircleHelp size={20}/></Link>
        
        {/* Urgent Human Escalation Badge */}
        {urgentCount !== null && urgentCount > 0 && (
          <Link 
            href="/dashboard/inbox"
            className="flex items-center gap-1 sm:gap-2 bg-amber-500/10 border border-amber-500/30 text-amber-800 px-2 sm:px-3 py-1.5 rounded-full text-xs font-bold hover:bg-amber-500/20 transition-all shadow-xs"
          >
            <AlertTriangle size={14} className="text-amber-600 shrink-0" />
            <span className="hidden sm:inline font-extrabold">{urgentCount} Takeover</span>
            <span className="text-[10px] bg-amber-600 text-white px-2 py-0.5 rounded-full font-bold">
              Reply
            </span>
          </Link>
        )}

        {/* AI Autopilot Live Pill */}
        <div className="flex items-center gap-2 bg-white border border-slate-200/80 px-3 py-1.5 rounded-full shadow-xs">
          <div className="flex items-center gap-1.5">
            <span className="relative flex h-2 w-2">
              <span className={`relative inline-flex rounded-full h-2 w-2 ${isAiActive ? 'bg-emerald-500' : 'bg-rose-500'}`}></span>
            </span>
            <span className="text-[11px] font-bold text-slate-800 hidden sm:inline">
              {isAiActive === null ? "AI status unavailable" : isAiActive ? "AI processing enabled" : "AI Paused"}
            </span>
          </div>
          <button 
            onClick={handleToggleAi}
            aria-label={isAiActive === null ? 'AI processing status unavailable' : isAiActive ? 'Pause AI processing' : 'Resume AI processing'}
            disabled={user?.role !== "OWNER" || isAiActive === null || busy}
            className="inline-flex min-h-11 items-center px-2 text-xs font-semibold text-slate-600 hover:text-primary"
          >
            {isAiActive ? "Pause" : "Resume"}
          </button>
        </div>

        {/* User Profile Avatar */}
        <div className="flex items-center gap-2 pl-1">
          <div title={user?.email || 'Account'} className="flex h-9 w-9 items-center justify-center rounded-lg bg-slate-100 text-xs font-semibold text-slate-700">
            {user?.email?.charAt(0).toUpperCase() || 'A'}
          </div>
        </div>

      </div>
    </header>
  );
}
