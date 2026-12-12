import api from './api';

type ReplyReceipt = { status: string; outbox_id: string; message_id: string; delivery_enabled: boolean; notice?: string };

// One instance per authenticated UI session. Lost HTTP responses retain the
// request ID; a deliberate new reply after an acknowledgment gets a new ID.
export function makeReplySender(client: Pick<typeof api, 'post'> = api, nextId = () => crypto.randomUUID()) {
  const commands = new Map<string, { text: string; key: string; promise: Promise<ReplyReceipt> | null }>();
  return (conversation: string, text: string): Promise<ReplyReceipt> => {
    const previous = commands.get(conversation);
    if (previous?.promise) {
      return previous.text === text ? previous.promise : Promise.reject(new Error('Wait for the current reply to finish'));
    }
    const command = previous?.text === text ? previous : { text, key: nextId(), promise: null };
    commands.set(conversation, command);
    const request = client.post<ReplyReceipt>(`/seller/inbox/${encodeURIComponent(conversation)}/reply`, { content: text },
      { headers: { 'Idempotency-Key': command.key } }).then(({ data }) => {
        if (commands.get(conversation) === command) commands.delete(conversation);
        return data;
      }).catch((error: unknown) => {
        command.promise = null;
        throw error;
      });
    command.promise = request;
    return request;
  };
}

export function deliveryLabel(status: string, code?: string | null): string {
  if (code === 'provider_disabled') return 'Saved; live delivery disabled';
  const labels: Record<string, string> = {
    draft: 'Draft; not sent', pending: 'Saved; awaiting submission', sending: 'Submission in progress',
    sent: 'Provider accepted; delivery unconfirmed', delivered: 'Provider reports delivered', read: 'Provider reports read', failed: 'Submission failed', retryable: 'Retry scheduled',
    blocked: 'Stopped after a permission or policy change', review_required: 'Outcome unknown; owner review required',
    submitted: 'Legacy submission; unverified', legacy_unknown: 'Legacy delivery unknown', received: 'Received',
  };
  return Object.prototype.hasOwnProperty.call(labels, status) ? labels[status] : 'Delivery unknown';
}
