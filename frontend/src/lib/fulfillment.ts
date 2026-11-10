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

export function fulfillmentError(error: unknown): string {
  const detail = (error as { response?: { data?: { detail?: unknown } } })?.response?.data?.detail;
  if (typeof detail === 'string') return detail;
  if (detail && typeof detail === 'object' && 'message' in detail && typeof detail.message === 'string') return detail.message;
  return 'Action acknowledgment failed. Retry the same action to check its saved result.';
}
