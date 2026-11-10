"use client";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Button, Card } from '@/components/ui/design-system';
import { MerchantState } from '@/components/MerchantState';
import { useMerchantQuery } from '@/lib/merchant-query';
import { MerchantSummary, downloadCSV, usd } from '@/lib/merchant-report';

export default function AnalyticsPage() {
  const query = useMerchantQuery<MerchantSummary>('/seller/analytics', true);
  const data = query.data;
  if (!data) return <MerchantState {...query}/>;
  const exportReport = () => downloadCSV('owner-attested-funds-30d.csv', [
    ['Cambodia date', 'Owner-attested USD', 'AI-assisted USD', 'Unattributed USD'],
    ...data.daily_receipts.map(day => [day.date, day.attested_usd, day.ai_assisted_usd, day.unattributed_usd]),
  ]);
  return <div className="space-y-6 max-w-6xl pb-12">
    <div className="flex flex-wrap justify-between gap-4 border-b border-slate-200 pb-4">
      <div><h1 className="text-2xl font-extrabold text-slate-900">Merchant analytics</h1><p className="mt-1 text-sm text-slate-600">Owner-attested receipts by receipt date in Cambodia time.</p></div>
      <div className="flex gap-3"><Button variant="secondary" onClick={query.refresh}>Refresh</Button><Button variant="secondary" onClick={exportReport}>Download CSV</Button></div>
    </div>
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {[
        ['Owner-attested funds · all time', usd(data.total_sales_usd)], ['AI-assisted funds · all time', usd(data.ai_assisted_sales_usd)],
        ['Recorded conversations', data.total_chats], ['Message quota used', `${data.ai_messages_used} / ${data.ai_message_limit}`],
      ].map(([label,value]) => <Card key={label} className="p-5 bg-white rounded-2xl border border-slate-200"><p className="text-sm text-slate-600">{label}</p><p className="mt-2 text-2xl font-bold tabular-nums">{value}</p></Card>)}
    </div>
    <Card className="p-6 bg-white rounded-2xl border border-slate-200 space-y-4">
      <h2 className="text-lg font-bold">Owner-attested funds · last 30 days</h2>
      <p className="text-sm text-slate-600 leading-relaxed">{data.attribution_note} Amounts include delivery fees. These are owner attestations, not bank verification.</p>
      {data.daily_receipts.every(day => day.attested_usd === 0) ? <p className="py-12 text-center text-sm text-slate-600">No owner-attested receipts in the last 30 days.</p>
        : <div className="h-80 w-full" role="img" aria-label="Owner-attested receipts split into AI-assisted and unattributed funds">
          <ResponsiveContainer width="100%" height="100%"><BarChart data={data.daily_receipts}>
            <CartesianGrid stroke="#E2E8F0" vertical={false}/><XAxis dataKey="date" tickFormatter={value => String(value).slice(5)} fontSize={11}/><YAxis fontSize={11}/>
            <Tooltip/><Legend/><Bar dataKey="ai_assisted_usd" name="AI-assisted USD" stackId="funds" fill="#1B38A6"/><Bar dataKey="unattributed_usd" name="Unattributed USD" stackId="funds" fill="#CBD5E1"/>
          </BarChart></ResponsiveContainer>
        </div>}
      <p className="text-xs text-slate-600">Updated {new Date(data.as_of).toLocaleString()}. Profit is unavailable without historical cost evidence. CSV includes the underlying daily values.</p>
    </Card>
  </div>;
}
