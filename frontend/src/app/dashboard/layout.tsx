"use client";

import { Sidebar } from "@/components/Sidebar";
import { Topbar } from "@/components/Topbar";
import { MobileBottomNav } from "@/components/MobileBottomNav";

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  // AuthProvider restores from /auth/me; every protected API checks the current
  // database account. Transient operational errors must not trigger fake logout.
  return (
    <div className="merchant-workspace h-screen w-screen overflow-hidden bg-primary text-[#0F172A] font-sans flex flex-col md:flex-row selection:bg-blue-600/20 selection:text-blue-700">
      <a href="#main-content" className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-xl focus:bg-white focus:p-3">Skip to page content</a>
      {/* Desktop Royal Cobalt Navigation Shell — FIXED & PINNED, NEVER SCROLLS */}
      <Sidebar />

      {/* Main Content Area — ONLY THIS PANEL SCROLLS */}
      <div className="min-w-0 flex-1 flex flex-col h-screen overflow-y-auto bg-[#F1F5F9]">
        {/* Sticky Topbar pinned at top of content area */}
        <div className="sticky top-0 z-20 shrink-0 bg-[#F1F5F9]">
          <Topbar />
        </div>

        {/* Scrollable Page Body */}
        <main id="main-content" tabIndex={-1} className="min-w-0 flex-1 p-4 md:p-8 pb-24 md:pb-12 max-w-7xl mx-auto w-full">
          {children}
        </main>
      </div>

      {/* Mobile 1-Tap Bottom Navigation for Cambodian Merchants */}
      <MobileBottomNav />
    </div>
  );
}
