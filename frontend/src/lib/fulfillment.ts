import api from './api';

export type FulfillmentCommand = {
  action: 'prepare' | 'dispatch' | 'deliver' | 'fail' | 'collect_cod';
  note: string;
  carrier?: 'MANUAL' | 'J&T' | 'VET';
  tracking_number?: string;
  handover_confirmed?: boolean;
  delivery_confirmed?: boolean;
  funds_received?: boolean;
  amount?: string;
  currency?: 'USD';
  collection_reference?: string;
};

export function makeFulfillmentSender(client: Pick<typeof api, 'post'> = api, nextId = () => crypto.randomUUID()) {
  const commands = new Map<number, { hash: string; key: string; pending: Promise<unknown> | null }>();
  return (order: number, body: FulfillmentCommand): Promise<unknown> => {
    const hash = JSON.stringify(body);
    const prior = commands.get(order);
    if (prior?.pending) return prior.hash === hash ? prior.pending : Promise.reject(new Error('Wait for the current action to finish'));
    const command = prior?.hash === hash ? prior : { hash, key: nextId(), pending: null };
    commands.set(order, command);
    command.pending = client.post(`/orders/${order}/fulfillment`, body, { headers: { 'Idempotency-Key': command.key } })
      .then(({ data }) => { commands.delete(order); return data; })
      .catch((error: unknown) => { command.pending = null; throw error; });
    return command.pending;
  };
}

const paymentLabels: Record<string, string> = {
  OWNER_ATTESTED_KHQR: 'KHQR funds attested by owner', OWNER_ATTESTED_COD: 'COD funds attested by owner',
  UNCOLLECTED: 'COD funds not collected', UNVERIFIED: 'Payment requires review', UNPAID: 'Payment not confirmed',
};
export function paymentLabel(status: string) {
  return Object.prototype.hasOwnProperty.call(paymentLabels, status) ? paymentLabels[status] : 'Payment unknown';
}

export function isFundsAttested(order: { payment_status?: string; status?: string }) {
  return order.status !== 'CANCELLED' && ['OWNER_ATTESTED_KHQR', 'OWNER_ATTESTED_COD'].includes(order.payment_status || '');
}
export function shipmentLabel(status: string) {
  const labels: Record<string, string> = { NONE: 'No shipment', PREPARED: 'Prepared manually', DISPATCHED: 'Handover recorded',
    DELIVERED: 'Delivery recorded manually', FAILED: 'Fulfillment failed', REVIEW_REQUIRED: 'Shipment requires review',
    LEGACY_UNKNOWN: 'Legacy shipping unverified', CANCELLED: 'Shipment cancelled' };
  return Object.prototype.hasOwnProperty.call(labels, status) ? labels[status] : 'Shipment unknown';
}

export type KhqrPaymentAttestation = {
  buyer_id: number;
  merchant_id: string;
  amount: string | number;
  currency: 'USD';
  bank_name: string;
  transaction_reference: string;
  funds_received: boolean;
};

const TRANSACTION_REF_PATTERN = /^[A-Za-z0-9][A-Za-z0-9._:/-]*$/;

function normalizeUsdAmount(value: string | number): string | null {
  const raw = typeof value === 'number'
    ? (Number.isFinite(value) ? String(value) : '')
    : typeof value === 'string'
    ? value.trim()
    : '';
  const match = /^(\d+)(?:\.(\d{1,2}))?$/.exec(raw);
  if (!match) return null;
  const whole = match[1].replace(/^0+(?=\d)/, '');
  const cents = (match[2] ?? '').padEnd(2, '0');
  if (whole.length > 10 || (whole === '0' && cents === '00')) return null;
  return `${whole}.${cents}`;
}

export async function confirmKhqrPayment(
  shopId: string,
  orderId: number,
  payload: KhqrPaymentAttestation,
  client: Pick<typeof api, 'post'> = api,
): Promise<unknown> {
  const cleanShopId = typeof shopId === 'string' ? shopId.trim() : '';
  if (!cleanShopId) throw new Error('Shop identifier is required to attest KHQR payment.');
  if (typeof orderId !== 'number' || !Number.isInteger(orderId) || orderId <= 0) {
    throw new Error('Order identifier is invalid.');
  }
  if (payload.funds_received !== true) {
    throw new Error('Confirm that you checked your bank account directly and received the full stated USD funds.');
  }
  if (typeof payload.buyer_id !== 'number' || !Number.isInteger(payload.buyer_id) || payload.buyer_id <= 0) {
    throw new Error('Order buyer identifier is missing or invalid.');
  }
  const merchantId = typeof payload.merchant_id === 'string' ? payload.merchant_id.trim() : '';
  if (!merchantId || merchantId.length > 128) {
    throw new Error('Enter the shop Bakong Merchant ID (1 to 128 characters).');
  }
  const bankName = typeof payload.bank_name === 'string' ? payload.bank_name.trim() : '';
  if (!bankName || bankName.length > 80) {
    throw new Error('Enter the bank name where funds were received (1 to 80 characters).');
  }
  const transactionReference = typeof payload.transaction_reference === 'string' ? payload.transaction_reference.trim() : '';
  if (!transactionReference || transactionReference.length > 128 || !TRANSACTION_REF_PATTERN.test(transactionReference)) {
    throw new Error('Enter a valid bank transaction reference (letters, numbers, and . _ : / -).');
  }
  if (payload.currency !== 'USD') {
    throw new Error('Only USD payments are supported for manual KHQR attestation.');
  }
  const amount = normalizeUsdAmount(payload.amount);
  if (!amount) {
    throw new Error('Enter a valid USD amount with up to two decimal places.');
  }
  const body = {
    buyer_id: payload.buyer_id,
    merchant_id: merchantId,
    amount,
    currency: 'USD' as const,
    bank_name: bankName,
    transaction_reference: transactionReference,
    funds_received: true,
  };
  const { data } = await client.post(
    `/seller/shops/${encodeURIComponent(cleanShopId)}/orders/${orderId}/confirm-payment`,
    body,
  );
  return data;
}

export function fulfillmentError(error: unknown): string {
  const detail = (error as { response?: { data?: { detail?: unknown } } })?.response?.data?.detail;
  if (typeof detail === 'string') return detail;
  if (detail && typeof detail === 'object' && 'message' in detail && typeof detail.message === 'string') return detail.message;
  return 'Action acknowledgment failed. Retry the same action to check its saved result.';
}
