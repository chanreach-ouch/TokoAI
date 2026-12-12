"use client";
import Link from 'next/link';
import ProductImage from '@/components/ProductImage';
import { Button, Card, MetricStrip } from '@/components/ui/design-system';
import { MerchantState } from '@/components/MerchantState';
import { useMerchantQuery } from '@/lib/merchant-query';
import { MerchantSummary, usd } from '@/lib/merchant-report';
import { paymentLabel, shipmentLabel } from '@/lib/fulfillment';
import type { Product, OrderView } from '@/lib/types';

export default function DashboardPage() {
  const metrics = useMerchantQuery<MerchantSummary>('/seller/analytics', true);
  const products = useMerchantQuery<Product[]>('/products?limit=5', true);
  const orders = useMerchantQuery<{data: OrderView[]}>('/orders/?limit=6', true);
  const data = metrics.data;
  return <div className="space-y-6 max-w-6xl pb-12">
    <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-200 pb-4">
      <div><h1 className="text-2xl font-extrabold text-slate-900">Merchant dashboard</h1>
        <p className="mt-1 text-sm text-slate-600">Recorded orders, conversations and owner-attested funds.</p></div>
      <Button variant="secondary" onClick={() => { metrics.refresh(); products.refresh(); orders.refresh(); }}>Refresh dashboard</Button>
    </div>
    {!data ? <MerchantState {...metrics} /> : <>
      <MetricStrip items={[
          ['Owner-attested funds', usd(data.total_sales_usd)], ['Recorded orders', data.total_orders],
          ['Conversations', data.total_chats], ['Customers', data.total_customers],
        ].map(([label,value]) => ({label: String(label), value}))}/>
      <section aria-labelledby="next-actions" className="border-y border-slate-200 py-5">
        <h2 id="next-actions" className="text-base font-semibold text-slate-900">Your next steps</h2>
        <div className="mt-3 grid gap-3 sm:grid-cols-3">
          <Link href="/dashboard/orders" className="rounded-xl p-3 text-sm hover:bg-white"><strong className="block font-semibold text-primary">Review {data.pending_orders} unpaid orders</strong><span className="mt-1 block text-slate-600">Check details and prepare the next action.</span></Link>
          <Link href="/dashboard/inbox" className="rounded-xl p-3 text-sm hover:bg-white"><strong className="block font-semibold text-primary">Open your inbox</strong><span className="mt-1 block text-slate-600">Find customer questions and human takeovers.</span></Link>
          <Link href="/dashboard/ai-setup" className="rounded-xl p-3 text-sm hover:bg-white"><strong className="block font-semibold text-primary">Try your assistant</strong><span className="mt-1 block text-slate-600">Check answers with your saved products.</span></Link>
        </div>
      </section>
      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="p-6 bg-white rounded-2xl border border-slate-200 space-y-3">
          <h2 className="text-lg font-bold">Funds and pending work</h2>
          <dl className="space-y-2 text-sm">
            {[
              ['Bank receipts attested by owner', data.owner_attested_bank_receipts], ['COD collections attested by owner', data.owner_attested_cod_receipts],
              ['Unpaid pending / confirmed orders', data.pending_orders], ['COD orders awaiting funds', data.cod_uncollected_orders],
              ['Legacy orders requiring reconciliation', data.legacy_orders],
            ].map(([label,value]) => <div key={label} className="flex justify-between gap-4"><dt className="text-slate-600">{label}</dt><dd className="font-semibold tabular-nums">{value}</dd></div>)}
          </dl>
          <p className="text-xs text-slate-600 leading-relaxed">Bank verification is disabled. Handover and delivery do not confirm COD funds.</p>
          <Link className="text-sm text-blue-700 underline" href="/dashboard/payments">Review actual receipts</Link>
        </Card>
        <Card className="p-6 bg-white rounded-2xl border border-slate-200 space-y-3">
          <h2 className="text-lg font-bold">AI assistance</h2>
          <p className="text-sm">{usd(data.ai_assisted_sales_usd)} across {data.ai_assisted_receipts} owner-attested receipts linked to AI checkout.</p>
          <p className="text-xs text-slate-600 leading-relaxed">{data.attribution_note}</p>
          <p className="text-sm">AI processing: <strong>{data.ai_enabled ? 'Enabled' : 'Paused'}</strong> · {data.ai_trust_mode}</p>
          <p className="text-sm">Message quota used: {data.ai_messages_used} / {data.ai_message_limit}. Live message delivery is disabled.</p>
          <Link className="text-sm text-blue-700 underline" href="/dashboard/settings">Review AI safeguards</Link>
        </Card>
      </div>
    </>}
    <Card className="p-6 bg-white rounded-2xl border border-slate-200 space-y-4">
      <div className="flex justify-between gap-3"><h2 className="text-lg font-bold">Catalog preview</h2><Link className="text-sm text-blue-700 underline" href="/dashboard/knowledge-base">Manage products</Link></div>
      {!products.data ? <MerchantState {...products} /> : products.data.length === 0 ? <p className="text-sm text-slate-600">No products recorded. Add your first product to the catalog.</p>
        : <div className="overflow-x-auto"><table className="w-full text-left text-sm"><thead className="border-b border-slate-200 text-slate-600"><tr><th className="py-3">Product</th><th>Price</th><th>Available stock</th></tr></thead>
          <tbody>{products.data.slice(0,5).map(p => <tr key={p.id} className="border-b border-slate-100"><td className="py-3 flex items-center gap-3"><ProductImage src={p.image_url || ''} alt={p.name} className="h-10 w-10 rounded-lg object-cover bg-slate-100"/><span className="font-khmer leading-relaxed">{p.name}</span></td><td>{usd(p.price)}</td><td>{p.stock}</td></tr>)}</tbody></table></div>}
    </Card>
    <Card className="p-6 bg-white rounded-2xl border border-slate-200 space-y-4">
      <div className="flex justify-between gap-3"><h2 className="text-lg font-bold">Recent orders</h2><Link className="text-sm text-blue-700 underline" href="/dashboard/orders">Manage orders</Link></div>
      {!orders.data ? <MerchantState {...orders}/> : orders.data.data.length === 0 ? <p className="text-sm text-slate-600">No orders recorded.</p>
        : <div className="space-y-3">{orders.data.data.map(order => <div key={order.id} className="flex flex-wrap justify-between gap-3 border-b border-slate-100 pb-3 text-sm"><p>ORD-{order.id} · {usd(Number(order.total_amount_usd))}</p><p className="text-slate-600">{paymentLabel(order.payment_status)} · {shipmentLabel(order.shipment_status)}</p></div>)}</div>}
    </Card>
  </div>;
}
