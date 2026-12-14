"use client";
import type { OrderView } from "@/lib/types";

import Link from 'next/link';
import { useEffect, useRef, useState } from 'react';
import { Button, Input } from '@/components/ui/design-system';
import api from '@/lib/api';
import { confirmKhqrPayment, FulfillmentCommand, fulfillmentError, paymentLabel, shipmentLabel } from '@/lib/fulfillment';

const KHQR_BANKS = ['ABA Bank', 'ACLEDA Bank', 'Bakong', 'Wing Bank', 'Other'] as const;

function khqrAttestationError(cause: unknown): string {
  const detail = (cause as { response?: { data?: { detail?: unknown } } })?.response?.data?.detail;
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail)) {
    const first = detail.find(
      (item): item is { msg: string } => Boolean(item && typeof item === 'object' && 'msg' in item && typeof item.msg === 'string'),
    );
    if (first) return first.msg;
  }
  if (detail && typeof detail === 'object' && 'message' in detail && typeof detail.message === 'string') return detail.message;
  if (cause instanceof Error && !('response' in cause) && !('isAxiosError' in cause) && !('code' in cause)) {
    return cause.message;
  }
  return fulfillmentError(cause);
}

export function OrderFulfillment({ order, owner, merchantId, shopId, send, onClose, onSaved }: {
  order: OrderView; owner: boolean; merchantId?: string; shopId?: string;
  send: (id: number, body: FulfillmentCommand) => Promise<unknown>;
  onClose: () => void; onSaved: () => Promise<void>;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [note, setNote] = useState('');
  const [carrier, setCarrier] = useState<'MANUAL' | 'J&T' | 'VET'>('MANUAL');
  const [tracking, setTracking] = useState('');
  const [reference, setReference] = useState('');
  const [amount, setAmount] = useState('');
  const [confirmed, setConfirmed] = useState(false);
  const [khqrBank, setKhqrBank] = useState<(typeof KHQR_BANKS)[number]>('ABA Bank');
  const [khqrCustomBank, setKhqrCustomBank] = useState('');
  const [khqrMerchantInput, setKhqrMerchantInput] = useState<string | null>(null);
  const [khqrAmount, setKhqrAmount] = useState('');
  const [khqrReference, setKhqrReference] = useState('');
  const [khqrConfirmed, setKhqrConfirmed] = useState(false);
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState('');
  const [error, setError] = useState('');
  const khqrMerchantId = khqrMerchantInput ?? (merchantId || '');
  const status = order.shipment_status;
  const actions: FulfillmentCommand['action'][] = status === 'NONE' || status === 'FAILED' ? ['prepare']
    : status === 'PREPARED' ? ['dispatch', 'fail'] : status === 'DISPATCHED' ? ['deliver', 'fail']
    : status === 'DELIVERED' && order.payment_method === 'COD' && order.cod_status === 'UNCOLLECTED' && owner ? ['collect_cod'] : [];
  const initialAction = actions[0] || 'prepare';
  const [action, setAction] = useState<FulfillmentCommand['action']>(initialAction);
  const selectionKey = `${initialAction}:${status}:${order.cod_status}`;
  const [previousSelectionKey, setPreviousSelectionKey] = useState(selectionKey);
  if (previousSelectionKey !== selectionKey) {
    setPreviousSelectionKey(selectionKey);
    setAction(initialAction);
    setConfirmed(false);
  }
  useEffect(() => { dialog.current?.showModal(); }, []);
  const labels = { prepare: 'Record parcel preparation', dispatch: 'Record physical handover', deliver: 'Record delivery',
    fail: 'Record fulfillment problem', collect_cod: 'Attest receipt of COD funds' };
  const canCancel = ['PENDING', 'CONFIRMED'].includes(order.status) && ['NONE', 'PREPARED', 'FAILED'].includes(status) && !order.legacy_shipping_unverified;
  const confirmCod = order.payment_method === 'COD' && order.status === 'PENDING' && status === 'NONE';
  const needsKhqrAttestation = order.payment_method === 'KHQR'
    && order.payment_status === 'UNPAID'
    && order.status === 'PENDING'
    && !order.legacy_shipping_unverified;
  const expectedTotal = Number(order.total_amount_usd).toFixed(2);

  const changeStatus = async (next: string) => {
    setBusy(true); setError(''); setFeedback('');
    try { await api.patch(`/orders/${order.id}`, { status: next }); await onSaved(); setFeedback(next === 'CANCELLED' ? 'Order cancelled and its exact reservation released.' : 'COD order confirmed. Funds remain uncollected.'); }
    catch (cause) { setError(fulfillmentError(cause)); }
    finally { setBusy(false); }
  };

  const submitKhqr = async (event: React.FormEvent) => {
    event.preventDefault();
    setBusy(true); setError(''); setFeedback('');
    try {
      const resolvedShopId = order.shop_id || shopId || '';
      const resolvedBank = khqrBank === 'Other' ? khqrCustomBank.trim() : khqrBank;
      await confirmKhqrPayment(resolvedShopId, order.id, {
        buyer_id: order.user_id ?? 0,
        merchant_id: khqrMerchantId,
        amount: khqrAmount,
        currency: 'USD',
        bank_name: resolvedBank,
        transaction_reference: khqrReference,
        funds_received: khqrConfirmed,
      });
      await onSaved();
      setKhqrAmount('');
      setKhqrReference('');
      setKhqrConfirmed(false);
      setFeedback('Owner KHQR attestation saved. This records your manual bank check — not an automated bank webhook.');
    }
    catch (cause) { setError(khqrAttestationError(cause)); }
    finally { setBusy(false); }
  };

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    setBusy(true); setError(''); setFeedback('');
    const body: FulfillmentCommand = { action, note };
    if (action === 'prepare') { body.carrier = carrier; if (tracking) body.tracking_number = tracking; }
    if (action === 'dispatch') body.handover_confirmed = confirmed;
    if (action === 'deliver') body.delivery_confirmed = confirmed;
    if (action === 'collect_cod') Object.assign(body, { funds_received: confirmed, amount, currency: 'USD', collection_reference: reference });
    try { await send(order.id, body); await onSaved(); setFeedback('Merchant record saved. No carrier or bank confirmation was implied.'); }
    catch (cause) { setError(fulfillmentError(cause)); }
    finally { setBusy(false); }
  };

  return <dialog ref={dialog} onCancel={onClose} onClose={onClose} aria-labelledby="fulfillment-title"
    className="max-h-[90vh] w-full max-w-lg overflow-y-auto rounded-2xl bg-white p-6 text-slate-900 backdrop:bg-slate-900/50">
    <div className="flex items-center justify-between gap-4">
      <h2 id="fulfillment-title" className="text-lg font-bold">Fulfillment for ORD-{order.id}</h2>
      <Button variant="ghost" disabled={busy} onClick={onClose}>Close</Button>
    </div>
    <div className="mt-4 space-y-2 text-sm leading-relaxed">
      <p>{shipmentLabel(status)}. {paymentLabel(order.payment_status)}.</p>
      <p>Live carrier booking is disabled. Record only actions that happened outside TokoAI. No shipping label will be generated.</p>
      <p className="font-khmer">{order.customer_phone || 'Phone missing'} · {order.delivery_address || 'Address missing'}</p>
      <p className="font-khmer">{order.items?.name || order.items?.sku || 'Item details unavailable'} · Qty {order.items?.qty ?? 'unknown'}</p>
      {order.shipment?.tracking_number && <p>Merchant-entered tracking: {order.shipment.tracking_number}</p>}
      {order.shipment?.error_code && <p role="status">Last outcome: {order.shipment.error_code}. Stock has not been restored automatically.</p>}
      {order.legacy_shipping_unverified && <p role="alert">Legacy tracking is unverified. Reconcile it before creating another shipment.</p>}
      {status === 'REVIEW_REQUIRED' && <p role="alert">The parcel or booking outcome is uncertain. Reconcile it before retrying, collecting funds or releasing stock.</p>}
    </div>
    {needsKhqrAttestation && !owner && (
      <p role="status" className="mt-5 rounded-xl border border-amber-200/80 bg-amber-50 p-3.5 text-sm leading-relaxed text-amber-900">
        Only the shop owner can attest KHQR bank funds received before parcel preparation.
      </p>
    )}
    {needsKhqrAttestation && owner && (
      <form onSubmit={submitKhqr} className="mt-6 space-y-4 rounded-2xl border border-slate-200 bg-slate-50/70 p-4">
        <div className="space-y-1">
          <h3 className="text-sm font-bold text-[#0F172A]">Owner KHQR Bank Receipt Attestation</h3>
          <p className="text-xs leading-relaxed text-slate-600">
            KHQR orders require settled payment before parcel preparation. Attest the full ${expectedTotal} USD only after checking your bank account directly.
          </p>
        </div>
        <label className="block space-y-1.5 text-sm font-semibold text-[#0F172A]">Bank name
          <select
            className="h-11 w-full rounded-xl border border-[#E2E8F0] bg-white px-3.5 text-sm text-[#0F172A] focus-visible:outline-none focus-visible:border-[#1B38A6] focus-visible:ring-2 focus-visible:ring-[#1B38A6]/15"
            value={khqrBank}
            disabled={busy}
            onChange={event => setKhqrBank(event.target.value as (typeof KHQR_BANKS)[number])}
          >
            {KHQR_BANKS.map(bank => <option key={bank} value={bank}>{bank}</option>)}
          </select>
        </label>
        {khqrBank === 'Other' && (
          <label className="block space-y-1.5 text-sm font-semibold text-[#0F172A]">Custom bank name
            <Input
              required
              maxLength={80}
              disabled={busy}
              placeholder="e.g., Canadia Bank"
              value={khqrCustomBank}
              onChange={(event: React.ChangeEvent<HTMLInputElement>) => setKhqrCustomBank(event.target.value)}
            />
          </label>
        )}
        <label className="block space-y-1.5 text-sm font-semibold text-[#0F172A]">Bakong Merchant ID
          <Input
            required
            maxLength={128}
            disabled={busy}
            placeholder="Configured Bakong merchant ID"
            value={khqrMerchantId}
            onChange={(event: React.ChangeEvent<HTMLInputElement>) => setKhqrMerchantInput(event.target.value)}
          />
          {!khqrMerchantId.trim() && (
            <span className="block text-xs font-normal text-amber-800">
              No Bakong Merchant ID found. Configure it in{' '}
              <Link href="/dashboard/integrations" className="font-semibold text-[#1B38A6] underline">
                /dashboard/integrations
              </Link>{' '}
              so it matches your shop record.
            </span>
          )}
        </label>
        <label className="block space-y-1.5 text-sm font-semibold text-[#0F172A]">USD amount received
          <Input
            required
            inputMode="decimal"
            disabled={busy}
            placeholder={expectedTotal}
            value={khqrAmount}
            onChange={(event: React.ChangeEvent<HTMLInputElement>) => setKhqrAmount(event.target.value)}
          />
          <span className="block text-xs font-normal text-slate-500">
            Enter the exact full order total: ${expectedTotal} USD.
          </span>
        </label>
        <label className="block space-y-1.5 text-sm font-semibold text-[#0F172A]">Bank transaction reference
          <Input
            required
            maxLength={128}
            pattern="^[A-Za-z0-9][A-Za-z0-9._:/-]*$"
            disabled={busy}
            placeholder="e.g., ABA-20261110-001"
            value={khqrReference}
            onChange={(event: React.ChangeEvent<HTMLInputElement>) => setKhqrReference(event.target.value)}
          />
        </label>
        <label className="flex items-start gap-2.5 text-sm leading-relaxed text-[#0F172A]">
          <input
            type="checkbox"
            required
            disabled={busy}
            className="mt-1 h-4 w-4 shrink-0 accent-[#1B38A6]"
            checked={khqrConfirmed}
            onChange={event => setKhqrConfirmed(event.target.checked)}
          />
          I checked my bank account directly and received the full stated USD funds. Chat screenshots do not confirm payment.
        </label>
        <Button type="submit" disabled={busy}>{busy ? 'Saving…' : 'Attest KHQR funds received'}</Button>
      </form>
    )}
    {confirmCod && <Button className="mt-4" disabled={busy} onClick={() => changeStatus('CONFIRMED')}>Confirm COD order</Button>}
    {actions.length > 0 && order.status !== 'CANCELLED' && !order.legacy_shipping_unverified && !confirmCod && !needsKhqrAttestation && <form onSubmit={submit} className="mt-6 space-y-4">
      <label className="block space-y-2 text-sm font-semibold">Action
        <select className="h-10 w-full rounded-xl border border-slate-200 bg-white px-3 text-sm" value={action}
          onChange={event => { setAction(event.target.value as FulfillmentCommand['action']); setConfirmed(false); }}>
          {actions.map(value => <option key={value} value={value}>{labels[value]}</option>)}
        </select>
      </label>
      {action === 'prepare' && <>
        <label className="block space-y-2 text-sm font-semibold">Carrier used outside TokoAI
          <select className="h-10 w-full rounded-xl border border-slate-200 bg-white px-3 text-sm" value={carrier} onChange={event => setCarrier(event.target.value as typeof carrier)}>
            <option value="MANUAL">Other / own delivery</option><option value="J&T">J&amp;T</option><option value="VET">VET</option>
          </select>
        </label>
        <label className="block space-y-2 text-sm font-semibold">Actual tracking number (optional)
          <Input value={tracking} maxLength={128} onChange={(event: React.ChangeEvent<HTMLInputElement>) => setTracking(event.target.value)} />
        </label>
      </>}
      {action === 'collect_cod' && <>
        <p className="text-sm">Attest the full ${expectedTotal} USD only after you receive it. Parcel delivery alone does not confirm payment. Batch remittances and partial collections require separate reconciliation.</p>
        <label className="block space-y-2 text-sm font-semibold">USD amount actually received
          <Input required inputMode="decimal" value={amount} onChange={(event: React.ChangeEvent<HTMLInputElement>) => setAmount(event.target.value)} />
        </label>
        <label className="block space-y-2 text-sm font-semibold">Per-parcel collection receipt reference
          <Input required maxLength={128} value={reference} onChange={(event: React.ChangeEvent<HTMLInputElement>) => setReference(event.target.value)} />
        </label>
      </>}
      <label className="block space-y-2 text-sm font-semibold">Evidence or operational note
        <Input required maxLength={500} value={note} onChange={(event: React.ChangeEvent<HTMLInputElement>) => setNote(event.target.value)} />
      </label>
      {['dispatch', 'deliver', 'collect_cod'].includes(action) && <label className="flex items-start gap-2 text-sm leading-relaxed">
        <input type="checkbox" required checked={confirmed} onChange={event => setConfirmed(event.target.checked)} />
        {action === 'dispatch' ? 'I physically handed this parcel to the courier.' : action === 'deliver' ? 'I checked evidence that this parcel reached the buyer.' : 'I received the full stated funds and checked the collection reference.'}
      </label>}
      <Button type="submit" disabled={busy}>{busy ? 'Saving…' : labels[action]}</Button>
    </form>}
    {canCancel && <Button className="mt-4" variant="destructive" disabled={busy} onClick={() => changeStatus('CANCELLED')}>Cancel and release reserved stock</Button>}
    {feedback && <p role="status" className="mt-4 text-sm text-emerald-800">{feedback}</p>}
    {error && <p role="alert" className="mt-4 text-sm text-rose-700">{error}</p>}
  </dialog>;
}
