"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { useRef, useState } from "react";
import { LayoutDashboard, MessageSquare, ShoppingBag, BookOpen, Menu, X } from "lucide-react";

export function MobileBottomNav() {
  const pathname = usePathname();
  const { user } = useAuth();
  const dialog = useRef<HTMLDialogElement>(null);
  const [moreOpen, setMoreOpen] = useState(false);

  const navItems = [
    { name: "Overview", href: "/dashboard", icon: LayoutDashboard, exact: true },
    { name: "Inbox", href: "/dashboard/inbox", icon: MessageSquare },
    { name: "Orders", href: "/dashboard/orders", icon: ShoppingBag },
    { name: "Catalog", href: "/dashboard/knowledge-base", icon: BookOpen },
  ];
  const moreItems = user?.role === 'OWNER' ? [
    ['Test assistant', '/dashboard/ai-setup'], ['Assistant settings', '/dashboard/settings'],
    ['Customers', '/dashboard/customers'], ['Analytics', '/dashboard/analytics'],
    ['Payments', '/dashboard/payments'], ['Channels', '/dashboard/integrations'],
    ['Business assistant', '/dashboard/consultant'], ['Merchant Help', '/dashboard/help'],
  ] : [['Customers', '/dashboard/customers'], ['Merchant Help', '/dashboard/help']];

  return (
    <><nav aria-label="Main navigation" className="md:hidden fixed bottom-0 left-0 right-0 h-16 bg-white border-t border-slate-200/80 z-50 flex items-center justify-around px-2 pb-[env(safe-area-inset-bottom)] select-none">
      {navItems.filter(item => user?.role === 'OWNER' || ['/dashboard/inbox', '/dashboard/orders'].includes(item.href)).map((item) => {
        const Icon = item.icon;
        const currentPath = pathname || "";
        const isActive = item.exact 
          ? currentPath === item.href 
          : currentPath === item.href || (currentPath.startsWith(item.href) && item.href !== '/dashboard');

        return (
          <Link 
            key={item.name} 
            href={item.href} 
            aria-current={isActive ? 'page' : undefined}
            className="flex flex-col items-center justify-center w-full h-full relative py-1"
          >
            <div className={`p-1.5 rounded-xl transition-all duration-200 ${isActive ? 'bg-blue-50 text-[#1B38A6]' : 'text-slate-400'}`}>
              <Icon className={`w-4 h-4 transition-colors ${isActive ? 'text-[#1B38A6] stroke-[2.5]' : 'text-slate-400'}`} />
            </div>
            <span className={`text-[11px] transition-colors mt-0.5 ${isActive ? 'text-[#1B38A6] font-bold' : 'text-slate-600 font-medium'}`}>
              {item.name}
            </span>
          </Link>
        );
      })}
      <button type="button" aria-haspopup="dialog" aria-expanded={moreOpen} onClick={() => { dialog.current?.showModal(); setMoreOpen(true); }} className="flex h-full w-full flex-col items-center justify-center gap-1 text-slate-600"><Menu size={18}/><span className="text-[11px] font-medium">More</span></button>
    </nav>
    <dialog ref={dialog} aria-labelledby="mobile-pages-title" onClose={() => setMoreOpen(false)} className="fixed inset-x-0 bottom-0 top-auto m-0 max-h-[80dvh] w-full max-w-none overflow-y-auto rounded-t-2xl border border-slate-200 bg-white p-5 text-slate-900 backdrop:bg-slate-900/40">
      <div className="mb-3 flex items-center justify-between"><h2 id="mobile-pages-title" className="text-lg font-semibold">Your workspace</h2><button type="button" aria-label="Close navigation" className="inline-flex min-h-11 min-w-11 items-center justify-center rounded-xl hover:bg-slate-100" onClick={() => dialog.current?.close()}><X size={20}/></button></div>
      <div className="divide-y divide-slate-200">{moreItems.map(([label, href]) => <Link key={href} href={href} onClick={() => dialog.current?.close()} aria-current={pathname === href ? 'page' : undefined} className={`flex min-h-11 items-center rounded-lg px-3 py-3 text-sm ${pathname === href ? 'bg-blue-50 font-semibold text-primary' : 'text-slate-700 hover:bg-slate-50'}`}>{label}</Link>)}</div>
    </dialog></>
  );
}
