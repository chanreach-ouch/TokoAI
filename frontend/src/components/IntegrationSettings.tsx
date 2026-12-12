"use client";
import { useState } from 'react';
import Link from 'next/link';
import { Button, Card, Input } from '@/components/ui/design-system';
import api from '@/lib/api';
import { apiErrorMessage } from '@/lib/errors';
import { useToast } from '@/context/ToastContext';

export interface IntegrationView {
  shop_exists: boolean; shop_id: string | null; shop_name: string | null;
  tiktok_page_id: string; bakong_merchant_id: string;
  tiktok: { configured: boolean; connection_verified: boolean; delivery_enabled: boolean; status: string };
  bakong: { configured: boolean; connection_verified: boolean; verification_enabled: boolean; status: string };
  carrier: { booking_enabled: boolean; status: string };
}
export function IntegrationSettings({ data, refresh }: { data: IntegrationView; refresh: () => void }) {
  const [tiktokId, setTiktokId] = useState(data.tiktok_page_id);
  const [bakongId, setBakongId] = useState(data.bakong_merchant_id);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const toast = useToast();
  const save = async (event: React.FormEvent) => {
    event.preventDefault(); setBusy(true); setError('');
    try {
      await api.post('/seller/integrations', { tiktok_page_id: tiktokId.trim() || undefined, bakong_merchant_id: bakongId.trim() });
      toast.success('Identifiers saved. Connectivity has not been verified.'); refresh();
    } catch (cause) { setError(apiErrorMessage(cause, 'Identifiers were not confirmed saved. Retry after checking your connection.')); }
    finally { setBusy(false); }
  };
  if (!data.shop_exists) return <Card className="bg-white p-6 rounded-2xl border border-slate-200 space-y-3"><p>No shop recorded for this owner.</p><Link className="text-blue-700 underline" href="/onboarding">Set up your shop</Link></Card>;
  return <form onSubmit={save} className="space-y-6">
    {error && <p role="alert" className="text-sm text-rose-700">{error}</p>}
    <div className="grid gap-6 md:grid-cols-2">
      <Card className="p-6 bg-white rounded-2xl border border-slate-200 space-y-4">
        <h2 className="text-lg font-bold">TikTok messaging</h2>
        <p className="text-sm font-semibold">{data.tiktok.configured ? 'Identifier saved · connection unverified' : 'Identifier not configured'}</p>
        <p className="text-sm text-slate-600 leading-relaxed">Live delivery is disabled. Saving a page identifier does not complete a handshake or establish connectivity.</p>
        <label className="block text-sm font-semibold">TikTok business page identifier<Input className="mt-2" maxLength={256} value={tiktokId} disabled={busy} onChange={e => setTiktokId(e.target.value)}/></label>
      </Card>
      <Card className="p-6 bg-white rounded-2xl border border-slate-200 space-y-4">
        <h2 className="text-lg font-bold">Bakong KHQR</h2>
        <p className="text-sm font-semibold">{data.bakong.configured ? 'Merchant ID saved · bank unverified' : 'Merchant ID not configured'}</p>
        <p className="text-sm text-slate-600 leading-relaxed">Bank verification is disabled. QR generation does not prove bank acceptance or payment. Receipts require owner attestation.</p>
        <label className="block text-sm font-semibold">Bakong merchant account identifier<Input className="mt-2" maxLength={256} value={bakongId} disabled={busy} onChange={e => setBakongId(e.target.value)}/></label>
      </Card>
    </div>
    <p className="text-sm text-slate-600">Carrier booking is disabled; fulfillment is manual. Manage encrypted messaging credentials and account identity in Messaging channels above. Provider sandbox approval is still required.</p>
    <Button type="submit" disabled={busy}>{busy ? 'Saving identifiers…' : 'Save identifiers'}</Button>
  </form>;
}
