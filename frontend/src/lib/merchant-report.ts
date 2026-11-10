export interface MerchantSummary {
  as_of: string; evidence: string; total_sales_usd: number; total_orders: number;
  paid_orders: number; pending_orders: number; cod_uncollected_orders: number; legacy_orders: number;
  owner_attested_bank_receipts: number; owner_attested_cod_receipts: number; bank_verified_receipts: number;
  ai_assisted_receipts: number; ai_assisted_sales_usd: number; total_chats: number; total_products: number;
  total_customers: number; ai_messages_used: number; ai_message_limit: number; ai_enabled: boolean;
  ai_trust_mode: string; subscription_tier: string; attribution_note: string;
  daily_receipts: { date: string; attested_usd: number; ai_assisted_usd: number; unattributed_usd: number }[];
}
export interface Receipt {
  order_id: number; amount_usd: number; reference: string; source: string; received_at: string; ai_assisted: boolean;
}
export const usd = (value: number) => new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value);
export const receiptLabel = (source: string) => source === 'OWNER_ATTESTED_KHQR' ? 'Bank funds attested by owner'
  : source === 'OWNER_ATTESTED_COD' ? 'COD funds attested by owner' : 'Unverified evidence';

/** CSV downloads contain recorded values; formula-like customer input stays text. */
export function csvText(rows: unknown[][]): string {
  return rows.map(row => row.map(value => {
    const text = value === null || value === undefined ? '' : String(value);
    const safe = typeof value === 'string' && /^[\s]*[=+\-@\t\r]/.test(text) ? "'" + text : text;
    return '"' + safe.replaceAll('"', '""') + '"';
  }).join(',')).join('\r\n');
}
export function downloadCSV(filename: string, rows: unknown[][]) {
  const url = URL.createObjectURL(new Blob(['\ufeff', csvText(rows)], { type: 'text/csv;charset=utf-8' }));
  try {
    const anchor = document.createElement('a'); anchor.href = url; anchor.download = filename;
    document.body.appendChild(anchor); anchor.click(); anchor.remove();
  } finally { setTimeout(() => URL.revokeObjectURL(url), 1000); }
}
