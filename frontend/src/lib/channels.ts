export type Provider = 'messenger' | 'instagram' | 'telegram' | 'tiktok';
export const providerNames: Record<Provider, string> = { messenger: 'Facebook Messenger', instagram: 'Instagram', telegram: 'Telegram (optional)', tiktok: 'TikTok' };
export interface Channel {
  id: string; provider: Provider; account_id: string; label: string; status: string; version: number;
  identity_verified: boolean; inbound_enabled: boolean; delivery_enabled: boolean;
  credential_present: boolean; error_code: string | null; webhook_path: string; webhook_mode: 'merchant' | 'platform';
}
export interface ChannelView {
  channels: Channel[]; can_manage: boolean; credential_storage_configured: boolean; platform_webhook_configured: boolean;
  staff: { id: string; email: string }[];
}
export function channelStatus(row?: Channel) {
  if (!row) return 'Not configured';
  if (row.status === 'disconnected') return 'Disconnected locally';
  if (row.status === 'expired') return 'Credentials expired';
  if (row.status === 'error') return 'Identity verification failed';
  return row.identity_verified ? 'Identity verified; live delivery off' : 'Saved; identity unverified';
}
export function attachmentPath(conversation: string, attachment: string) {
  const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
  if (!uuid.test(conversation) || !uuid.test(attachment)) throw new Error('Invalid attachment identity');
  return `/seller/inbox/${conversation}/attachments/${attachment}`;
}
