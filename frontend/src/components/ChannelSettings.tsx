"use client";
import { useRef, useState, useEffect } from 'react';
import { useAuth } from '@/context/AuthContext';
import { useMerchantQuery } from '@/lib/merchant-query';
import { MerchantState } from './MerchantState';
import { Button, Card, Input } from './ui/design-system';
import { Channel, ChannelView, Provider, providerNames, channelStatus } from '@/lib/channels';
import api from '@/lib/api';

export function ChannelSettings() {
  const { token } = useAuth();
  return <ChannelSession key={token}/>;
}
function ChannelSession() {
  const query = useMerchantQuery<ChannelView>('/seller/channels');
  const [provider, setProvider] = useState<Provider | null>(null);
  return <section className="space-y-4" aria-labelledby="channel-heading">
    <div><h2 id="channel-heading" className="text-lg font-bold">Messaging channels</h2>
      <p className="text-sm text-slate-600">Live delivery is off. Verifying an account does not activate messages or register a webhook.</p></div>
    {!query.data ? <MerchantState {...query}/> : <>
      {!query.data.credential_storage_configured && <p role="status" className="text-sm text-amber-800">Encrypted credential storage needs operator configuration before channels can be saved.</p>}
      <div className="divide-y divide-slate-200 border-y border-slate-200">
        {(Object.keys(providerNames) as Provider[]).map(name => {
          const row = query.data!.channels.find(item => item.provider === name);
          return <div key={name} className="py-4 flex flex-wrap items-center justify-between gap-3">
            <div><h3 className="font-semibold">{providerNames[name]}</h3><p className="text-sm text-slate-600">{channelStatus(row)}</p>
              {row && <p className="text-xs text-slate-500">{row.label} · Account {row.account_id}</p>}</div>
            {name === 'tiktok' ? <p className="text-sm text-amber-800">Approved messaging contract required</p> : query.data!.can_manage &&
              <Button variant="outline" disabled={!query.data!.credential_storage_configured} onClick={() => setProvider(name)}>{row ? 'Manage channel' : 'Configure channel'}</Button>}
          </div>;
        })}
      </div>
      {!query.data.can_manage && <p className="text-sm text-slate-600">Only the shop owner can change channels.</p>}
      {provider && query.data.can_manage && <ChannelForm key={provider + ':' + (query.data.channels.find(c => c.provider === provider)?.version || 0)} provider={provider}
        row={query.data.channels.find(c => c.provider === provider)} platformConfigured={query.data.platform_webhook_configured}
        done={() => { setProvider(null); query.refresh(); }}/ >}
    </>}
  </section>;
}
function ChannelForm({ provider, row, platformConfigured, done }: { provider: Provider; row?: Channel; platformConfigured: boolean; done: () => void }) {
  const [account, setAccount] = useState(row?.account_id || '');
  const [label, setLabel] = useState(row?.label || providerNames[provider]);
  const [mode, setMode] = useState<'merchant' | 'platform'>(row?.webhook_mode || 'merchant');
  const [busy, setBusy] = useState(false), [notice, setNotice] = useState('');
  const form = useRef<HTMLFormElement>(null), alive = useRef(true);
  useEffect(() => { alive.current = true; return () => { alive.current = false; }; }, []);
  const action = async (operation: 'save' | 'verify' | 'disconnect') => {
    if (busy) return;
    setBusy(true); setNotice('');
    const fields = new FormData(form.current!);
    try {
      if (operation === 'save') {
        const credentials = Object.fromEntries(['access_token', ...(provider === 'telegram' ? ['webhook_secret'] : mode === 'merchant' ? ['app_secret', 'verify_token'] : [])].map(key => [key, String(fields.get(key) || '')]));
        if (row) await api.post(`/seller/channels/${row.id}/credentials`, { expected_version: row.version, credentials });
        else await api.post('/seller/channels', { provider, account_id: account, label, webhook_mode: mode, credentials });
      } else if (row) await api.post(`/seller/channels/${row.id}/${operation}`, operation === 'disconnect' ? { expected_version: row.version } : undefined);
      if (alive.current) done();
    } catch {
      if (alive.current) setNotice('Change was not confirmed. Refresh the channel list before retrying; check the account, permissions and operator configuration.');
    } finally {
      for (const input of form.current?.querySelectorAll<HTMLInputElement>('input[type="password"]') || []) input.value = '';
      if (alive.current) setBusy(false);
    }
  };
  return <Card className="p-6 space-y-4">
    <h3 className="font-bold">{providerNames[provider]} configuration</h3>
    <p className="text-sm text-slate-600">Use credentials issued for this merchant account. Secrets are cleared after each attempt and never returned by the server. OAuth onboarding and provider review are pending.</p>
    {notice && <p role="alert" className="text-sm text-rose-700">{notice}</p>}
    <form ref={form} onSubmit={event => { event.preventDefault(); void action('save'); }} className="space-y-4" autoComplete="off">
      <label className="block text-sm">Account ID<Input required pattern="[0-9]{1,32}" value={account} disabled={!!row || busy} onChange={e => setAccount(e.target.value)}/></label>
      {!row && <label className="block text-sm">Channel label<Input required maxLength={100} value={label} disabled={busy} onChange={e => setLabel(e.target.value)}/></label>}
      {provider !== 'telegram' && <label className="block text-sm">Webhook application<select className="block border border-slate-200 rounded-xl p-2" value={mode} disabled={!!row || busy} onChange={e => setMode(e.target.value as typeof mode)}><option value="merchant">Merchant-owned Meta app</option><option value="platform" disabled={!platformConfigured}>Operator-managed Meta app</option></select></label>}
      <label className="block text-sm">{provider === 'telegram' ? 'Bot token' : 'Account access token'}<Input name="access_token" type="password" required maxLength={4096} disabled={busy} autoComplete="new-password"/></label>
      {(provider === 'telegram' ? ['webhook_secret'] : mode === 'merchant' ? ['app_secret', 'verify_token'] : []).map(name => <label key={name} className="block text-sm">{name === 'app_secret' ? 'Meta app secret' : name === 'verify_token' ? 'Webhook verification token (32+ characters)' : 'Webhook secret (32+ URL-safe characters)'}<Input name={name} type="password" required minLength={name === 'app_secret' ? 1 : 32} maxLength={name === 'app_secret' ? 512 : 256} disabled={busy} autoComplete="new-password"/></label>)}
      <div className="flex flex-wrap gap-2"><Button type="submit" disabled={busy}>{busy ? 'Working…' : row ? 'Replace credentials and pause channel' : 'Save encrypted configuration'}</Button>
        {row && <Button type="button" variant="outline" disabled={busy || !row.credential_present} onClick={() => void action('verify')}>Verify account identity</Button>}
        {row && <Button type="button" variant="destructive" disabled={busy || row.status === 'disconnected'} onClick={() => void action('disconnect')}>Disconnect locally</Button>}
        <Button type="button" variant="ghost" disabled={busy} onClick={done}>Close and refresh</Button></div>
    </form>
    {row && <p className="text-sm text-slate-600 break-all">Webhook path: <code>{row.webhook_path}</code>. An operator must supply the HTTPS domain and approve sandbox registration. Inbound processing: {row.inbound_enabled ? 'enabled' : 'off'}.</p>}
    <p className="text-sm text-amber-800">Disconnect removes local credentials and pauses queued work. Revoke permissions or rotate tokens in the provider console separately; remote revocation is not performed here.</p>
  </Card>;
}
