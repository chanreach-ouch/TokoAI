"use client";
import { useState } from 'react';
import Link from 'next/link';
import { Button, Card } from '@/components/ui/design-system';
import { MerchantState } from '@/components/MerchantState';
import { useMerchantQuery } from '@/lib/merchant-query';
import { MerchantSummary, Receipt, receiptLabel, usd } from '@/lib/merchant-report';

export default function PaymentsPage() {
  const [page, setPage] = useState(0);
  const query = useMerchantQuery<{summary: MerchantSummary; data: Receipt[]}>(`/seller/analytics/payments?skip=${page*50}&limit=50`, true);
  const report = query.data;
  if (!report) return <MerchantState {...query}/>;
  const data = report.summary;
  return <div className="space-y-6 max-w-6xl pb-12">
    <div className="flex flex-wrap justify-between gap-4 border-b border-slate-200 pb-4"><div><h1 className="text-2xl font-extrabold text-slate-900">Payments &amp; COD receipts</h1><p className="mt-1 text-sm text-slate-600">Actual owner-attested funds. Bank verification and automatic collection are disabled.</p></div><Button variant="secondary" onClick={query.refresh}>Refresh ledger</Button></div>
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {[
        ['Owner-attested funds · all time', usd(data.total_sales_usd)], ['Owner-attested bank receipts', data.owner_attested_bank_receipts],
        ['Owner-attested COD collections', data.owner_attested_cod_receipts], ['Bank-verified receipts', data.bank_verified_receipts],
      ].map(([label,value]) => <Card key={label} className="p-5 bg-white rounded-2xl border border-slate-200"><p className="text-sm text-slate-600">{label}</p><p className="mt-2 text-2xl font-bold tabular-nums">{value}</p></Card>)}
    </div>
    <Card className="p-6 bg-white rounded-2xl border border-slate-200 space-y-2 text-sm leading-relaxed">
      <p>{data.pending_orders} unpaid pending / confirmed orders. {data.cod_uncollected_orders} COD orders awaiting funds. {data.legacy_orders} legacy orders require reconciliation.</p>
      <p className="text-slate-600">A QR payload, uploaded receipt, saved merchant ID, dispatch or delivery is not payment verification. Only the owner can attest full USD funds after checking the actual account or receiving COD funds.</p>
      <Link className="text-blue-700 underline" href="/dashboard/orders">Review order receipts and fulfillment</Link>
    </Card>
    <Card className="bg-white rounded-2xl border border-slate-200 overflow-hidden">
      <h2 className="p-5 text-lg font-bold">Recorded receipt ledger</h2>
      {report.data.length === 0 ? <p className="p-6 text-sm text-slate-600">No owner-attested receipts recorded.</p>
        : <div className="overflow-x-auto"><table className="w-full text-left text-sm"><thead className="bg-slate-50 text-slate-600"><tr>{['Actual receipt reference','Order','Evidence','Amount USD','Receipt date','Attribution'].map(label => <th key={label} className="p-4">{label}</th>)}</tr></thead><tbody>{report.data.map(receipt => <tr key={`${receipt.source}:${receipt.reference}`} className="border-t border-slate-100"><td className="p-4 break-all">{receipt.reference}</td><td className="p-4">ORD-{receipt.order_id}</td><td className="p-4">{receiptLabel(receipt.source)}</td><td className="p-4 tabular-nums">{usd(Number(receipt.amount_usd))}</td><td className="p-4">{new Date(receipt.received_at).toLocaleString()}</td><td className="p-4">{receipt.ai_assisted ? 'AI-assisted checkout' : 'Unattributed'}</td></tr>)}</tbody></table></div>}
    </Card>
    <div className="flex justify-between gap-3"><Button variant="secondary" disabled={page===0} onClick={() => setPage(value=>value-1)}>Previous</Button><span className="text-sm text-slate-600">Page {page+1} · {data.paid_orders} receipts total</span><Button variant="secondary" disabled={(page+1)*50>=data.paid_orders} onClick={() => setPage(value=>value+1)}>Next</Button></div>
  </div>;
}
