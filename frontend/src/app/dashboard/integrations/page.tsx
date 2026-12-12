"use client";
import { useAuth } from '@/context/AuthContext';
import { useMerchantQuery } from '@/lib/merchant-query';
import { MerchantState } from '@/components/MerchantState';
import { IntegrationSettings, IntegrationView } from '@/components/IntegrationSettings';
import { ChannelSettings } from '@/components/ChannelSettings';

export default function IntegrationsPage() {
  const query = useMerchantQuery<IntegrationView>('/seller/integrations', true);
  const { token } = useAuth();
  return <div className="max-w-4xl space-y-6 pb-12">
    <div className="border-b border-slate-200 pb-4"><h1 className="text-2xl font-extrabold text-slate-900">Channel &amp; payment integrations</h1>
      <p className="mt-1 text-sm text-slate-600">Saved configuration and verified connectivity are separate.</p></div>
    <ChannelSettings/>
    {query.data ? <IntegrationSettings key={`${token}:${JSON.stringify(query.data)}`} data={query.data} refresh={query.refresh}/> : <MerchantState {...query}/>}
  </div>;
}
