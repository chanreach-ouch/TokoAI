/** Dashboard contracts returned by the tenant-authorized backend. */
export interface ProductVariant { size?: string; color?: string; sku?: string; stock: number }
export interface Product {
  id: string; name: string; name_kh?: string | null; sku?: string | null; category?: string | null;
  description?: string | null; price: number; stock: number; variants?: ProductVariant[];
  min_negotiation_price?: number | null; cost_price_usd?: number | null; image_url?: string | null;
  status?: string; reorder_threshold?: number;
}
export interface FAQ { id: string; question: string; answer: string }
export interface OrderItem { name?: string; sku?: string; qty?: number; size?: string | null; color?: string | null; inventory_version?: number }
export interface OrderView {
  id: number; shop_id?: string; user_id?: number; status: string; order_status: string; payment_method: string;
  payment_status: string; shipment_status: string; cod_status: string; total_amount_usd: number;
  customer_phone?: string | null; delivery_address?: string | null; created_at?: string;
  items: OrderItem; legacy_shipping_unverified?: boolean; tracking_number?: string | null;
  shipment?: { id: string; mode: string; status: string; carrier: string; tracking_number?: string | null; error_code?: string | null } | null;
}
export interface CRMCustomer {
  id: string; name?: string; phone?: string | null; carrier?: string; landmark?: string | null; platform?: string;
  orders: number; ltv: number; lastActive?: string; isVIP?: boolean;
}
export interface SellerSummary { id: string; email: string; bot_tone?: string; is_active: boolean }
export interface ConversationSummary {
  id: string; customer_id: string; customer_name?: string; customer_phone?: string | null;
  customer_address?: string | null; customer_orders?: number; customer_ltv?: number; buyer_tier?: string;
  communication_style_notes?: string | null; is_human_takeover: boolean; takeover_reason?: string | null;
  last_message?: string; last_media_type?: string; last_delivery_status?: string; last_delivery_error?: string | null;
  channel?: string; updated_at: string; last_bargain_at?: string | null; bargain_offered_price?: number | null;
  unread_count?: number; assigned_to?: string | null;
}
export interface InboxMessage {
  id: string; role: string; content: string; is_draft?: boolean; delivery_status: string; created_at: string;
  media_type?: string; media_url?: string | null; audio_duration_sec?: number | null; transcription?: string | null;
  type?: string;
  provider_edited_at?: string | null; provider_deleted?: boolean;
  attachments?: { id: string; kind: string; status: string }[];
  delivery?: { outbox_id: string; error_code?: string | null; review_required?: boolean; reviewed_at?: string | null } | null;
}
export interface AutomationTurn { id: string; status: string; error_code?: string | null }
