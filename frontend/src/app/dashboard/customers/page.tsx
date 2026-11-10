"use client";
import { useState } from 'react';
import { Button, Card, Input } from '@/components/ui/design-system';
import { MerchantState } from '@/components/MerchantState';
import { useMerchantQuery } from '@/lib/merchant-query';
import { downloadCSV, usd } from '@/lib/merchant-report';
import type { CRMCustomer } from '@/lib/types';

export default function CustomersPage() {
  const query = useMerchantQuery<CRMCustomer[]>('/seller/customers');
  const [search, setSearch] = useState('');
  if (!query.data) return <MerchantState {...query}/>;
  const filtered = query.data.filter(c => [c.name,c.phone,c.landmark,c.platform,c.id].some(v => v?.toLowerCase().includes(search.toLowerCase())));
  const exportCustomers = () => downloadCSV('recorded-customers.csv', [
    ['Customer ID','Name','Recorded phone','Recorded address','Channel','Recorded orders','Owner-attested funds USD','Last active'],
    ...filtered.map(c => [c.id,c.name,c.phone,c.landmark,c.platform,c.orders,c.ltv,c.lastActive]),
  ]);
  return <div className="space-y-6 max-w-6xl pb-12">
    <div className="flex flex-wrap justify-between gap-4 border-b border-slate-200 pb-4"><div>
      <h1 className="text-2xl font-extrabold text-slate-900">Customer directory</h1>
      <p className="mt-1 text-sm text-slate-600">Recorded profiles and tenant-linked orders. Funds use owner-attested receipt evidence.</p>
    </div><div className="flex gap-3"><Button variant="secondary" onClick={query.refresh}>Refresh customers</Button><Button variant="secondary" disabled={!filtered.length} onClick={exportCustomers}>Download CSV</Button></div></div>
    <label className="block text-sm font-semibold">Search recorded customers<Input className="mt-2 max-w-md" value={search} onChange={e => setSearch(e.target.value)} placeholder="Name, phone, address or channel"/></label>
    <p className="text-sm text-slate-600">{query.data.length} recorded customers. Owner-attested funds: {usd(query.data.reduce((total,c) => total + c.ltv, 0))}.</p>
    <Card className="bg-white rounded-2xl border border-slate-200 overflow-hidden">
      {filtered.length === 0 ? <p className="p-8 text-sm text-slate-600">{search ? 'No matching customers.' : 'No customers recorded yet.'}</p>
        : <div className="overflow-x-auto"><table className="w-full text-left text-sm"><thead className="bg-slate-50 text-slate-600"><tr>{['Customer','Phone / address','Channel','Orders','Owner-attested funds','Last active'].map(label => <th key={label} className="p-4">{label}</th>)}</tr></thead>
          <tbody>{filtered.map(c => <tr key={c.id} className="border-t border-slate-100"><td className="p-4 font-khmer leading-relaxed">{c.name || 'Name not recorded'}</td><td className="p-4"><p>{c.phone || 'Phone not recorded'}</p><p className="font-khmer leading-relaxed text-slate-600">{c.landmark || 'Address not recorded'}</p></td><td className="p-4">{c.platform || 'Unknown'}</td><td className="p-4">{c.orders}</td><td className="p-4 tabular-nums">{usd(c.ltv)}</td><td className="p-4">{c.lastActive || 'Unknown'}</td></tr>)}</tbody></table></div>}
    </Card>
  </div>;
}
