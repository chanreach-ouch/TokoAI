"use client";

import Link from "next/link";
import { useAuth } from "@/context/AuthContext";
import { Card } from "@/components/ui/design-system";

export default function MerchantHelp() {
  const { user } = useAuth();
  const owner = user?.role === "OWNER";
  return <div className="mx-auto max-w-3xl space-y-6 py-8">
    <header className="space-y-2">
      <h1 className="text-2xl font-extrabold text-slate-900">Merchant help</h1>
      <p className="text-sm leading-relaxed text-slate-600">Review your setup, understand recorded payments and take over a conversation safely.</p>
    </header>
    <Card className="space-y-6 p-6">
      <section aria-labelledby="help-workspace" className="space-y-3">
        <h2 id="help-workspace" className="text-lg font-bold">Your workspace</h2>
        {owner ? <><p className="text-sm leading-relaxed text-slate-600">One shop belongs to each owner. Review product prices, stock and every size/color count before saving. Multiple variants need a reviewed catalog update; quick stock buttons are unavailable for those products.</p>
          <nav aria-label="Owner setup guides" className="flex flex-wrap gap-4 text-sm text-blue-700 underline underline-offset-4 [&_a]:inline-flex [&_a]:min-h-11 [&_a]:items-center">
            <Link href="/dashboard/onboarding">Shop setup</Link><Link href="/dashboard/knowledge-base">Catalog</Link><Link href="/dashboard/settings">AI settings and staff</Link><Link href="/dashboard/integrations">Channel and payment configuration</Link>
          </nav></> : <p className="text-sm leading-relaxed text-slate-600">Your shop owner manages catalog, staff access, channels and AI settings. Ask the owner about changes to these settings.</p>}
        <nav aria-label="Daily merchant work" className="flex flex-wrap gap-4 text-sm text-blue-700 underline underline-offset-4 [&_a]:inline-flex [&_a]:min-h-11 [&_a]:items-center"><Link href="/dashboard/inbox">Conversation inbox</Link><Link href="/dashboard/orders">Order records</Link></nav>
      </section>
      <section aria-labelledby="help-messages" className="space-y-2 border-t border-slate-200 pt-6">
        <h2 id="help-messages" className="text-lg font-bold">Messages and takeover</h2>
        <p className="text-sm leading-relaxed text-slate-600">Use the inbox takeover control before handling a buyer yourself. Saved or pending means recorded, not delivered. An uncertain send needs owner review before another attempt. Channel details saved in settings do not prove provider approval or live connectivity.</p>
      </section>
      <section aria-labelledby="help-payment" className="space-y-2 border-t border-slate-200 pt-6">
        <h2 id="help-payment" className="text-lg font-bold">Payments and delivery</h2>
        <p className="text-sm leading-relaxed text-slate-600">A QR code or receipt image does not confirm payment. The owner must review the exact bank receipt or COD collection. Delivery does not settle COD. Carrier booking and automatic bank verification are unavailable; do not promise them to buyers.</p>
      </section>
      <section aria-labelledby="help-support" className="space-y-2 border-t border-slate-200 pt-6">
        <h2 id="help-support" className="text-lg font-bold">Support and privacy requests</h2>
        <p className="text-sm leading-relaxed text-slate-600">For an unexpected payment, stock change or unfamiliar conversation, pause AI processing and ask the shop owner to review the recorded action. Keep the order reference and time; do not share passwords, provider keys, payment images or customer messages in a support report.</p>
        <p className="text-sm leading-relaxed text-slate-600">External support contact details are not yet configured. Account exports, customer privacy requests and deletion require an authorized manual review; this page does not submit a request. Backup copies may need separate retention review.</p>
      </section>
    </Card>
  </div>;
}
