"use client";
import type { OrderView } from "@/lib/types";

import { useEffect, useRef, useState } from 'react';
import { Button, Input } from '@/components/ui/design-system';
import api from '@/lib/api';
import { FulfillmentCommand, fulfillmentError, paymentLabel, shipmentLabel } from '@/lib/fulfillment';

export function OrderFulfillment({ order, owner, send, onClose, onSaved }: {
  order: OrderView; owner: boolean; send: (id: number, body: FulfillmentCommand) => Promise<unknown>;
  onClose: () => void; onSaved: () => Promise<void>;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [note, setNote] = useState('');
  const [carrier, setCarrier] = useState<'MANUAL' | 'J&T' | 'VET'>('MANUAL');
  const [tracking, setTracking] = useState('');
  const [reference, setReference] = useState('');
  const [amount, setAmount] = useState('');
  const [confirmed, setConfirmed] = useState(false);
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState('');
  const [error, setError] = useState('');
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

  const changeStatus = async (next: string) => {
    setBusy(true); setError(''); setFeedback('');
    try { await api.patch(`/orders/${order.id}`, { status: next }); await onSaved(); setFeedback(next === 'CANCELLED' ? 'Order cancelled and its exact reservation released.' : 'COD order confirmed. Funds remain uncollected.'); }
    catch (cause) { setError(fulfillmentError(cause)); }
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
    className="w-full max-w-lg rounded-2xl bg-white p-6 text-slate-900 backdrop:bg-slate-900/50">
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
    {confirmCod && <Button className="mt-4" disabled={busy} onClick={() => changeStatus('CONFIRMED')}>Confirm COD order</Button>}
    {actions.length > 0 && order.status !== 'CANCELLED' && !order.legacy_shipping_unverified && !confirmCod && <form onSubmit={submit} className="mt-6 space-y-4">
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
        <p className="text-sm">Attest the full ${Number(order.total_amount_usd).toFixed(2)} USD only after you receive it. Parcel delivery alone does not confirm payment. Batch remittances and partial collections require separate reconciliation.</p>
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
