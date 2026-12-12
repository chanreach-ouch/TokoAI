"use client";
import { reviewedProductDraft } from "@/lib/product-draft";
import { useRef, useState } from 'react';
import Link from 'next/link';
import ProductImage from './ProductImage';
import { Button, Card, Input } from './ui/design-system';
import { MerchantState } from './MerchantState';
import type { IntegrationView } from './IntegrationSettings';
import type { Product } from '@/lib/types';
import { useMerchantQuery } from '@/lib/merchant-query';
import { useAuth } from '@/context/AuthContext';
import api from '@/lib/api';
import { apiErrorMessage } from '@/lib/errors';

export default function MerchantOnboarding() {
  const query = useMerchantQuery<IntegrationView>('/seller/integrations', true);
  const { token } = useAuth();
  return <div className="mx-auto max-w-2xl space-y-6 py-8">
    <h1 className="text-2xl font-extrabold text-slate-900">Merchant setup</h1>
    <p className="text-sm text-slate-600 leading-relaxed">Save your real shop and review a first product. One shop per owner. Live messaging, bank verification and carrier booking remain disabled.</p>
    <Link href="/dashboard/help" className="inline-flex min-h-11 items-center text-sm text-blue-700 underline underline-offset-4">Read setup, payment and support guidance</Link>
    {query.data ? <Setup key={`${token}:${query.data.shop_id}`} shop={query.data} refresh={query.refresh}/> : <MerchantState {...query}/>}
  </div>;
}
function Setup({ shop, refresh }: { shop: IntegrationView; refresh: () => void }) {
  const [step, setStep] = useState(shop.shop_exists ? 2 : 1);
  const [name, setName] = useState('');
  const [page, setPage] = useState('');
  const [merchant, setMerchant] = useState('');
  const [tone, setTone] = useState('Professional');
  const [draft, setDraft] = useState<Partial<Product>>({ name: '' });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [uncertain, setUncertain] = useState(false);
  const inFlight = useRef(false);
  const createShop = async (event: React.FormEvent) => {
    event.preventDefault(); if (inFlight.current || uncertain) return;
    inFlight.current = true; setBusy(true); setError('');
    try {
      await api.post('/seller/shop', { name: name.trim(), tiktok_page_id: page.trim() || null, bakong_merchant_id: merchant.trim() || null });
      await api.post('/seller/settings', { bot_tone: tone });
      refresh();
    } catch (cause) {
      setError(apiErrorMessage(cause, 'Setup was not confirmed complete. Review saved shop settings before retrying.')); setUncertain(true);
    } finally { inFlight.current = false; setBusy(false); }
  };
  const extract = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]; if (!file) return;
    if (inFlight.current) return;
    inFlight.current = true;
    setBusy(true); setError('');
    try {
      const form = new FormData(); form.append('file', file);
      const { data } = await api.post<Partial<Product>>('/products/extract-vision', form, { headers: { 'Content-Type': 'multipart/form-data' } });
      setDraft(previous => ({ ...previous, ...data }));
    } catch (cause) { setError(apiErrorMessage(cause, 'Image extraction failed. Try a JPEG, PNG or WebP image under 5 MiB.')); }
    finally { inFlight.current = false; setBusy(false); }
  };
  const saveProduct = async (event: React.FormEvent) => {
    event.preventDefault(); if (inFlight.current || uncertain) return;
    inFlight.current = true; setBusy(true); setError('');
    try {
      if (!reviewedProductDraft(draft)) throw new Error('Invalid product');
      await api.post('/products', draft);
      setStep(3);
    } catch (cause) {
      setError(apiErrorMessage(cause, 'Product save was not confirmed. Check the catalog before retrying to avoid duplicates.')); setUncertain(true);
    } finally { inFlight.current = false; setBusy(false); }
  };
  return <Card className="p-6 bg-white rounded-2xl border border-slate-200 space-y-5">
    <p className="text-sm font-semibold">Step {step} of 3 · {step === 1 ? 'Shop details' : step === 2 ? 'Review a product' : 'Saved setup'}</p>
    {error && <div role="alert" className="space-y-2 text-sm text-rose-700"><p>{error}</p>{uncertain && <p>Some operations may already be saved. <Link className="underline" href="/dashboard/integrations">Review shop</Link> or <Link className="underline" href="/dashboard/knowledge-base">check catalog</Link> before another save. <Button variant="secondary" onClick={refresh}>Reload saved setup</Button></p>}</div>}
    {step === 1 && <form className="space-y-4" onSubmit={createShop}>
      <label className="block text-sm font-semibold">Shop name<Input required maxLength={200} value={name} disabled={busy} onChange={e=>setName(e.target.value)}/></label>
      <label className="block text-sm font-semibold">TikTok business page identifier (optional)<Input maxLength={256} value={page} disabled={busy} onChange={e=>setPage(e.target.value)}/></label>
      <label className="block text-sm font-semibold">Bakong merchant identifier (optional)<Input value={merchant} disabled={busy} onChange={e=>setMerchant(e.target.value)}/></label>
      <label className="block text-sm font-semibold">Khmer reply tone<select className="mt-2 w-full rounded-xl border border-slate-200 p-3" value={tone} disabled={busy} onChange={e=>setTone(e.target.value)}><option>Professional</option><option>Friendly</option></select></label>
      <Button type="submit" disabled={busy || uncertain}>{busy ? 'Saving shop…' : 'Save shop details'}</Button>
    </form>}
    {step === 2 && <form className="space-y-4" onSubmit={saveProduct}>
      <p className="text-sm text-slate-600">{shop.shop_name || 'Shop'} is recorded. Identifiers do not prove connectivity. Skip this step if your catalog already has products.</p>
      <label className="block text-sm font-semibold">Extract an image draft (optional)<Input type="file" accept="image/jpeg,image/png,image/webp" disabled={busy} onChange={extract}/></label>
      <p className="text-xs text-slate-600">AI extraction is a draft. Confirm every value before saving.</p>
      {draft.image_url && <ProductImage src={draft.image_url} alt="Product draft" className="h-32 w-32 object-cover rounded-xl bg-slate-100"/>}
      <label className="block text-sm font-semibold">Product name<Input required value={draft.name || ''} disabled={busy} onChange={e=>setDraft(value=>({...value,name:e.target.value}))}/></label>
      <div className="grid gap-4 sm:grid-cols-2"><label className="block text-sm font-semibold">Price USD<Input type="number" min="0.01" step="0.01" required value={draft.price ?? ''} disabled={busy} onChange={e=>setDraft(value=>({...value,price:e.target.value === '' ? undefined : Number(e.target.value)}))}/></label>
        <label className="block text-sm font-semibold">Available stock<Input type="number" min="0" step="1" required value={draft.stock ?? ''} disabled={busy} onChange={e=>setDraft(value=>({...value,stock:e.target.value === '' ? undefined : Number(e.target.value)}))}/></label></div>
      <div className="flex flex-wrap gap-3"><Button type="submit" disabled={busy || uncertain}>{busy ? 'Saving product…' : 'Save reviewed product'}</Button><Link className="text-sm text-blue-700 underline" href="/dashboard/knowledge-base">Open existing catalog</Link><Button variant="secondary" type="button" disabled={busy} onClick={()=>setStep(3)}>Skip product setup</Button></div>
    </form>}
    {step === 3 && <div className="space-y-4 text-sm leading-relaxed"><h2 className="text-lg font-bold">Review your recorded configuration</h2><p>Shop details are saved. Product setup is complete or was explicitly skipped. No sale, payment, provider connection or delivery was simulated.</p><p>Review AI pause and trust policies before processing. Live delivery remains disabled.</p><div className="flex flex-wrap gap-4"><Link className="text-blue-700 underline" href="/dashboard/settings">AI safeguards</Link><Link className="text-blue-700 underline" href="/dashboard/integrations">Integration status</Link><Link className="text-blue-700 underline" href="/dashboard">Open dashboard</Link></div></div>}
  </Card>;
}
