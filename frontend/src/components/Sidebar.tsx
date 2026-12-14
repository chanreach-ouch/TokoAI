"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { LayoutDashboard, MessageSquare, BookOpen, BarChart3, ShoppingBag, Link2, Settings, Users, LogOut, Shield, Sparkles, QrCode, Bot, CircleHelp, CreditCard, type LucideIcon } from "lucide-react";
type Item = { name: string; href: string; icon: LucideIcon; owner?: boolean; admin?: boolean };
const groups: { title: string; items: Item[] }[] = [
  { title: "Commerce", items: [
    { name: "Overview", href: "/dashboard", icon: LayoutDashboard, owner: true },
    { name: "Inbox", href: "/dashboard/inbox", icon: MessageSquare },
    { name: "Orders", href: "/dashboard/orders", icon: ShoppingBag },
    { name: "Payments", href: "/dashboard/payments", icon: QrCode, owner: true },
    { name: "Customers", href: "/dashboard/customers", icon: Users },
  ] },
  { title: "Your assistant", items: [
    { name: "Products & answers", href: "/dashboard/knowledge-base", icon: BookOpen, owner: true },
    { name: "Test assistant", href: "/dashboard/ai-setup", icon: Sparkles, owner: true },
    { name: "Assistant settings", href: "/dashboard/settings", icon: Settings, owner: true },
    { name: "Channels", href: "/dashboard/integrations", icon: Link2, owner: true },
  ] },
  { title: "Workspace", items: [
    { name: "Analytics", href: "/dashboard/analytics", icon: BarChart3, owner: true },
    { name: "Business assistant", href: "/dashboard/consultant", icon: Bot, owner: true },
    { name: "Billing & plan", href: "/dashboard/billing", icon: CreditCard, owner: true },
    { name: "Merchant Help", href: "/dashboard/help", icon: CircleHelp },
    { name: "Platform Admin", href: "/dashboard/admin", icon: Shield, admin: true },
  ] },
];
export function Sidebar() {
  const pathname = usePathname();
  const { user, logout } = useAuth();
  return <aside className="hidden h-screen w-60 shrink-0 flex-col bg-primary text-primary-foreground md:flex">
    <Link href="/dashboard" className="flex h-20 shrink-0 items-center gap-3 px-6 text-white">
      <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-white text-primary"><Bot size={21}/></span>
      <span className="text-lg font-semibold tracking-tight">TokoAI</span><span className="ml-auto text-xs text-blue-100">KH</span>
    </Link>
    <nav aria-label="Workspace navigation" className="min-h-0 flex-1 space-y-6 overflow-y-auto px-3 pb-5">
      {groups.map(group => {
        const items = group.items.filter(item => (!item.owner || user?.role === "OWNER") && (!item.admin || user?.is_superadmin));
        return items.length > 0 && <div key={group.title}><p className="px-3 pb-2 text-xs font-medium text-blue-100">{group.title}</p><div className="space-y-1">{items.map(item => {
          const selected = pathname === item.href || (item.href !== "/dashboard" && pathname?.startsWith(item.href + "/"));
          const Icon = item.icon;
          return <Link key={item.href} href={item.href} aria-current={selected ? "page" : undefined} className={`flex min-h-11 items-center gap-3 rounded-lg px-3 text-sm transition-colors ${selected ? "bg-white font-semibold text-primary" : "text-blue-50 hover:bg-white/10 hover:text-white"}`}><Icon size={18} strokeWidth={1.75} className="shrink-0"/>{item.name}</Link>;
        })}</div></div>;
      })}
    </nav>
    <div className="shrink-0 border-t border-white/20 px-5 py-4">
      <p className="text-xs text-blue-100">Live delivery disabled</p>
      <div className="mt-3 flex items-center gap-3"><div className="min-w-0 flex-1"><p className="truncate text-xs font-medium" title={user?.email}>{user?.email || "Account unavailable"}</p><p className="mt-1 text-xs text-blue-100">{user?.role === "OWNER" ? "Shop owner" : user?.role || "Role unavailable"}</p></div><button onClick={logout} title="Log out" aria-label="Log out" className="inline-flex min-h-11 min-w-11 items-center justify-center rounded-lg text-blue-50 hover:bg-white/10"><LogOut size={18}/></button></div>
    </div>
  </aside>;
}
