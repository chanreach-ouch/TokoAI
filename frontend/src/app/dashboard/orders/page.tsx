"use client";
import type { OrderView } from "@/lib/types";

import { useState, useEffect, useLayoutEffect, useMemo, useRef, useCallback } from "react";
import { Button, Input, Badge } from "@/components/ui/design-system";
import { Package, Truck, RefreshCw, QrCode, Phone, MapPin, LayoutGrid, Table as TableIcon, ShieldCheck, Clock, Search } from "lucide-react";
import api from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { OrderFulfillment } from "@/components/OrderFulfillment";
import { makeFulfillmentSender, paymentLabel, shipmentLabel } from "@/lib/fulfillment";
import { MerchantState } from "@/components/MerchantState";
import { apiErrorMessage } from "@/lib/errors";
import { useMerchantQuery } from "@/lib/merchant-query";

const formatDateSafe = (dateStr?: string) => {
  if (!dateStr) return "Recent";
  try {
    const d = new Date(dateStr);
    return isNaN(d.getTime()) ? "Recent" : d.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
  } catch {
    return "Recent";
  }
};

const detectCarrier = (phone?: string | null): string => {
  if (!phone) return "Local";
  const cleaned = phone.replace(/[\s\-\+]/g, '');
  const prefix = cleaned.slice(0, 3);
  const smart = ["010", "015", "016", "081", "086", "087", "093", "096", "098", "070"];
  const cellcard = ["011", "012", "014", "017", "061", "076", "077", "078", "079", "085", "089", "092", "095", "099"];
  const metfone = ["031", "060", "066", "067", "068", "071", "088", "090", "097"];

  if (smart.includes(prefix)) return "Smart";
  if (cellcard.includes(prefix)) return "Cellcard";
  if (metfone.includes(prefix)) return "Metfone";
  return "Cambodia";
};

export default function OrdersPage() {
  const { token } = useAuth();
  return token ? <OrdersSession key={token} /> : null;
}

function OrdersSession() {
  const [orders, setOrders] = useState<OrderView[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState('');
  const [loadStatus, setLoadStatus] = useState(0);
  const requestSequence = useRef(0);
  const { token, user } = useAuth();
  const isOwner = user?.role === 'OWNER';
  const integrations = useMerchantQuery<{ shop_id?: string | null; bakong_merchant_id?: string }>('/seller/integrations', true);
  const sendFulfillment = useMemo(() => ({ token, send: makeFulfillmentSender() }), [token]).send;
  const sessionRef = useRef(token);
  useLayoutEffect(() => { sessionRef.current = token; return () => { sessionRef.current = null; }; }, [token]);
  const [page, setPage] = useState(0);
  const [total, setTotal] = useState(0);
  const [viewMode, setViewMode] = useState<'cards' | 'table'>('cards');
  const [fulfillmentOrder, setFulfillmentOrder] = useState<OrderView | null>(null);
  const [activeTab, setActiveTab] = useState<'ALL' | 'PAID' | 'PENDING' | 'COD' | 'SHIPPED'>('ALL');
  const [searchQuery, setSearchQuery] = useState("");
  const limit = 50;

  const fetchOrders = useCallback((pageIndex: number) => {
    const requestToken = token;
    const sequence = ++requestSequence.current;
    return api.get(`/orders/?skip=${pageIndex * limit}&limit=${limit}`).then(({ data }) => {
      if (sessionRef.current !== requestToken || requestSequence.current !== sequence) return;
      if (!Array.isArray(data?.data) || !Number.isInteger(data?.total) || data.total < 0) throw new Error('The order response was incomplete.');
      const latest = data.data;
      setOrders(latest);
      setFulfillmentOrder(previous => previous ? latest.find((o: OrderView) => o.id === previous.id) || null : null);
      setTotal(data.total); setLoadStatus(200); setLoadError('');
    }).catch(cause => { if (sessionRef.current === requestToken && requestSequence.current === sequence) { setLoadError(apiErrorMessage(cause, 'Orders could not be loaded. Retry to check the actual records.')); setLoadStatus((cause as { response?: { status?: number } })?.response?.status ?? 0); } })
      .finally(() => { if (sessionRef.current === requestToken && requestSequence.current === sequence) setIsLoading(false); });
  }, [token]);

  useEffect(() => { void fetchOrders(page); }, [page, fetchOrders]);

  const isSettled = (order: OrderView) => ['OWNER_ATTESTED_KHQR', 'OWNER_ATTESTED_COD'].includes(order.payment_status);
  const needsOwnerKhqrAttestation = (order: OrderView) =>
    isOwner &&
    order.payment_method === 'KHQR' &&
    order.payment_status === 'UNPAID' &&
    order.status === 'PENDING' &&
    !order.legacy_shipping_unverified;
  const getStatusBadge = (order: OrderView) => <div className="space-y-1 text-[10px] leading-relaxed whitespace-normal">
    <Badge>{order.order_status || 'LEGACY_UNKNOWN'}</Badge>
    <p>{paymentLabel(order.payment_status)}</p><p>{shipmentLabel(order.shipment_status)}</p>
  </div>;

  const paidCount = orders.filter(o => isSettled(o) && ['NONE', 'PREPARED'].includes(o.shipment_status)).length;
  const shippedCount = orders.filter(o => ['DISPATCHED', 'DELIVERED'].includes(o.shipment_status)).length;
  const pendingCount = orders.filter(o => !isSettled(o) && o.payment_method !== 'COD' && o.status !== 'CANCELLED').length;
  const codCount = orders.filter(o => o.payment_method === 'COD').length;
  const totalVolume = orders.filter(isSettled).reduce((sum, o) => sum + Number(o.total_amount_usd || 0), 0);

  // Filter orders by tab and search query
  const filteredOrders = orders.filter(order => {
    // 1. Tab filter
    if (activeTab === 'PAID' && (!isSettled(order) || !['NONE', 'PREPARED'].includes(order.shipment_status))) return false;
    if (activeTab === 'SHIPPED' && !['DISPATCHED', 'DELIVERED'].includes(order.shipment_status)) return false;
    if (activeTab === 'PENDING' && (isSettled(order) || order.payment_method === 'COD' || order.status === 'CANCELLED')) return false;
    if (activeTab === 'COD' && order.payment_method !== 'COD') return false;

    // 2. Search query filter
    if (!searchQuery.trim()) return true;
    const q = searchQuery.toLowerCase();
    const orderIdStr = `ord-${order.id.toString().padStart(4, '0')}`.toLowerCase();
    const phone = (order.customer_phone || '').toLowerCase();
    const addr = (order.delivery_address || '').toLowerCase();
    const itemName = typeof order.items === 'object' ? JSON.stringify(order.items).toLowerCase() : '';
    
    return orderIdStr.includes(q) || phone.includes(q) || addr.includes(q) || itemName.includes(q);
  });

  if (isLoading || loadError) return <MerchantState loading={isLoading} error={loadError} status={loadStatus} refresh={() => { setIsLoading(true); void fetchOrders(page); }}/>;

  return (
    <div className="space-y-6 animate-in fade-in duration-300 max-w-6xl pb-16">
      
      {/* Header with Title & Batch Actions */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h1 className="text-2xl font-extrabold tracking-tight text-[#0F172A]">
              Orders &amp; Dispatch Deck
            </h1>
            <span className="text-[10px] font-bold bg-teal-50 text-[#00938C] border border-teal-200/80 px-2 py-0.5 rounded-full flex items-center gap-1">
              <ShieldCheck size={11} /> Merchant fulfillment records
            </span>
          </div>
          <p className="text-xs md:text-sm text-slate-500 mt-1">
            Live carrier booking is disabled. Record manual preparation, handover, delivery and receipt of COD funds separately.
          </p>
        </div>

        <div className="flex items-center gap-2.5 flex-wrap">
          {/* View Toggle */}
          <div className="flex items-center bg-slate-100 p-1 rounded-xl border border-slate-200/80 shadow-2xs">
            <button
              onClick={() => setViewMode('cards')}
              className={`p-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5 transition-all ${
                viewMode === 'cards' 
                  ? 'bg-white text-[#1B38A6] shadow-xs' 
                  : 'text-slate-500 hover:text-slate-800'
              }`}
              title="Packing Deck View"
            >
              <LayoutGrid size={14} /> <span className="hidden sm:inline">Cards</span>
            </button>
            <button
              onClick={() => setViewMode('table')}
              className={`p-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5 transition-all ${
                viewMode === 'table' 
                  ? 'bg-white text-[#1B38A6] shadow-xs' 
                  : 'text-slate-500 hover:text-slate-800'
              }`}
              title="Data Table View"
            >
              <TableIcon size={14} /> <span className="hidden sm:inline">Table</span>
            </button>
          </div>

          <button 
            className="h-9 px-3.5 rounded-full bg-white hover:bg-slate-50 border border-slate-200 text-[#0F172A] text-xs font-semibold gap-1.5 shadow-xs transition-all flex items-center" 
            onClick={() => { setIsLoading(true); void fetchOrders(page); }}
          >
            <RefreshCw size={13} className={isLoading ? "animate-spin text-[#1B38A6]" : ""} /> Sync
          </button>
        </div>
      </div>

      {/* Fulfillment Operations Telemetry */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-sm flex items-center justify-between">
          <div>
            <span className="text-[10px] font-extrabold uppercase tracking-widest text-slate-400">Ready for Packing</span>
            <p className="text-2xl font-extrabold text-[#1B38A6] mt-1 tabular-nums">{paidCount} Paid Orders</p>
            <span className="text-[11px] text-slate-500 font-medium">Full funds attested by the owner</span>
          </div>
          <div className="w-11 h-11 rounded-2xl bg-blue-50 border border-blue-200/80 flex items-center justify-center text-[#1B38A6] shadow-xs">
            <Package size={22} />
          </div>
        </div>

        <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-sm flex items-center justify-between">
          <div>
            <span className="text-[10px] font-extrabold uppercase tracking-widest text-slate-400">Dispatched &amp; In Transit</span>
            <p className="text-2xl font-extrabold text-[#00938C] mt-1 tabular-nums">{shippedCount} Parcels</p>
            <span className="text-[11px] text-slate-500 font-medium">Handover or delivery recorded manually</span>
          </div>
          <div className="w-11 h-11 rounded-2xl bg-teal-50 border border-teal-200/80 flex items-center justify-center text-[#00938C] shadow-xs">
            <Truck size={22} />
          </div>
        </div>

        <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-sm flex items-center justify-between">
          <div>
            <span className="text-[10px] font-extrabold uppercase tracking-widest text-slate-400">Funds attested on this page</span>
            <p className="text-2xl font-extrabold text-[#0F172A] mt-1 tabular-nums">${totalVolume.toFixed(2)}</p>
          </div>
          <div className="w-11 h-11 rounded-2xl bg-slate-50 border border-slate-200 flex items-center justify-center text-[#0F172A] shadow-xs">
            <QrCode size={22} />
          </div>
        </div>
      </div>

      {/* Filter Tabs & Search Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 bg-white p-3 rounded-2xl border border-slate-200 shadow-xs">
        
        {/* Status Filter Tabs */}
        <div className="flex items-center gap-1 overflow-x-auto text-xs font-bold select-none">
          {[
            { id: 'ALL', label: 'All Orders', count: orders.length },
            { id: 'PAID', label: 'Ready to Ship', count: paidCount, highlight: paidCount > 0 },
            { id: 'PENDING', label: 'Pending KHQR', count: pendingCount },
            { id: 'COD', label: 'Cash on Delivery', count: codCount },
            { id: 'SHIPPED', label: 'Dispatched', count: shippedCount },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as typeof activeTab)}
              className={`px-3 py-1.5 rounded-full transition-all shrink-0 flex items-center gap-1.5 ${
                activeTab === tab.id
                  ? 'bg-[#1B38A6] text-white shadow-xs'
                  : 'text-slate-600 hover:bg-slate-100 hover:text-[#0F172A]'
              }`}
            >
              <span>{tab.label}</span>
              <span className={`text-[10px] px-1.5 py-0.2 rounded-full font-mono ${
                activeTab === tab.id
                  ? 'bg-white/20 text-white font-bold'
                  : tab.highlight
                  ? 'bg-amber-100 text-amber-800 font-bold'
                  : 'bg-slate-100 text-slate-500'
              }`}>
                {tab.count}
              </span>
            </button>
          ))}
        </div>

        {/* Search input */}
        <div className="relative w-full sm:w-64">
          <Search className="absolute left-3 top-2.5 h-3.5 w-3.5 text-slate-400" />
          <Input 
            placeholder="Search phone, order ID, or address..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-9 h-8.5 text-xs bg-slate-50 border-slate-200 rounded-xl focus:bg-white"
          />
        </div>

      </div>
      
      {/* View Mode 1: Cards View */}
      {viewMode === 'cards' && (
        <div className="space-y-4">
          {isLoading ? (
            <div className="p-12 text-center text-slate-400 bg-white rounded-3xl border border-slate-200 shadow-sm">
              <RefreshCw className="w-6 h-6 animate-spin mx-auto mb-2 text-[#1B38A6]" />
              <p className="text-xs font-bold text-[#0F172A]">Loading Transaction Deck...</p>
            </div>
          ) : filteredOrders.length === 0 ? (
            <div className="p-12 text-center text-slate-500 bg-white rounded-3xl border border-slate-200 shadow-sm">
              <Package className="w-10 h-10 mx-auto mb-2 text-slate-300" />
              <h3 className="font-extrabold text-sm text-[#0F172A]">No Matching Orders Found</h3>
              <p className="text-xs text-slate-400 mt-1 max-w-sm mx-auto leading-relaxed">
                {searchQuery ? `No orders matched query "${searchQuery}".` : "No orders found under this status filter."}
              </p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {filteredOrders.map(order => {

                const customerPhone = order.customer_phone || 'Phone missing';
                const customerAddr = order.delivery_address || 'Address missing';
                const customerCarrier = detectCarrier(customerPhone);


                return (
                  <div 
                    key={order.id} 
                    className="p-5 bg-white rounded-3xl border border-slate-200 hover:border-slate-300 transition-all shadow-sm hover:shadow-md flex flex-col justify-between gap-4"
                  >
                    {/* Waybill Card Top */}
                    <div className="space-y-3">
                      <div className="flex items-center justify-between pb-2.5 border-b border-[#FAF9F5]">
                        <div className="flex items-center gap-1.5">
                          <span className="font-mono text-xs font-extrabold text-[#0F172A]">
                            ORD-{String(order?.id ?? '0').padStart(4, '0')}
                          </span>
                          <span className="text-[10px] text-slate-400 flex items-center gap-1 font-medium">
                            <Clock size={10} /> <span suppressHydrationWarning>{formatDateSafe(order?.created_at)}</span>
                          </span>
                        </div>
                        {getStatusBadge(order)}
                      </div>

                      {/* Recipient Details */}
                      <div className="space-y-1.5">
                        <p className="text-xs font-khmer leading-relaxed">{order.items?.name || order.items?.sku || 'Item details unavailable'} · Qty {order.items?.qty ?? 'unknown'}</p>
                        <div className="flex items-center justify-between">
                          <span className="text-sm font-extrabold text-[#0F172A] font-khmer">
                            {`Buyer #${order.user_id}`}
                          </span>
                          <span className="text-[10px] font-bold px-2 py-0.5 rounded-md bg-slate-50 border border-slate-200 text-slate-700">
                            {customerCarrier}
                          </span>
                        </div>

                        <div className="flex items-center gap-1.5 text-xs text-slate-600 font-mono">
                          <Phone size={12} className="text-[#1B38A6] shrink-0" />
                          <a href={order.customer_phone ? `tel:${order.customer_phone}` : undefined} className="hover:underline font-bold text-[#0F172A]">
                            {customerPhone}
                          </a>
                        </div>

                        <div className="flex items-start gap-1.5 text-[11px] text-slate-500 font-khmer leading-relaxed pt-1">
                          <MapPin size={12} className="text-[#00938C] shrink-0 mt-0.5" />
                          <span>{customerAddr}</span>
                        </div>
                      </div>
                    </div>

                    {/* Waybill Card Bottom: Price & Dispatch Trigger */}
                    <div className="pt-3 border-t border-[#FAF9F5] space-y-3">
                      <div className="flex items-center justify-between">
                        <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">Order total</span>
                        <div className="text-right">
                          <span className="text-sm font-extrabold text-[#0F172A] tabular-nums">
                            ${Number(order.total_amount_usd).toFixed(2)}
                          </span>
                          
                        </div>
                      </div>

                      {needsOwnerKhqrAttestation(order) && (
                        <p className="flex items-center gap-1.5 rounded-xl border border-amber-200/80 bg-amber-50 px-2.5 py-1.5 text-[11px] font-semibold text-amber-800">
                          <QrCode size={12} className="shrink-0 text-[#00938C]" />
                          Owner KHQR bank attestation required before packing
                        </p>
                      )}
                      <Button variant="secondary" onClick={() => setFulfillmentOrder(order)}>Manage fulfillment</Button>
                      {order.shipment?.error_code && <p className="text-xs text-rose-700">{order.shipment.error_code}</p>}
                    </div>

                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* View Mode 2: Table View */}
      {viewMode === 'table' && (
        <div className="overflow-hidden border border-slate-200 bg-white shadow-sm rounded-3xl">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs whitespace-nowrap">
              <thead className="bg-slate-50 border-b border-slate-200 text-[11px] uppercase tracking-wider text-slate-500 font-extrabold">
                <tr>
                  <th className="px-5 py-3.5">Order ID</th>
                  <th className="px-5 py-3.5">Date</th>
                  <th className="px-5 py-3.5">Customer &amp; Phone</th>
                  <th className="px-5 py-3.5">Delivery Landmark</th>
                  <th className="px-5 py-3.5">Amount (USD)</th>
                  <th className="px-5 py-3.5">Status</th>
                  <th className="px-5 py-3.5">Carrier Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {isLoading ? (
                  <tr>
                    <td colSpan={7} className="px-6 py-12 text-center text-slate-400">
                      <RefreshCw className="w-5 h-5 animate-spin mx-auto mb-2 text-[#1B38A6]" />
                      Loading transaction ledger...
                    </td>
                  </tr>
                ) : filteredOrders.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="px-6 py-12 text-center text-slate-400">
                      <Package className="w-8 h-8 mx-auto mb-2 text-slate-300" />
                      <span className="font-semibold text-slate-700">No matching orders.</span>
                    </td>
                  </tr>
                ) : (
                  filteredOrders.map(order => {

                    const phone = order.customer_phone || 'Phone missing';
                    const carrier = detectCarrier(phone);
                    const addr = order.delivery_address || 'Address missing';


                    return (
                      <tr key={order.id} className="hover:bg-slate-50/80 transition-colors">
                        <td className="px-5 py-3.5 font-bold font-mono text-[#0F172A]">
                          ORD-{String(order?.id ?? '0').padStart(4, '0')}
                        </td>
                        <td className="px-5 py-3.5 text-slate-500 tabular-nums">
                          <span suppressHydrationWarning>{formatDateSafe(order?.created_at)}</span>
                        </td>
                        <td className="px-5 py-3.5">
                          <div className="flex flex-col">
                            <span className="font-extrabold text-[#0F172A] font-khmer">{`Buyer #${order.user_id}`}</span>
                            <span className="text-[10px] text-slate-400 font-mono">{phone} ({carrier})</span>
                          </div>
                        </td>
                        <td className="px-5 py-3.5 max-w-xs truncate text-[11px] text-slate-500 font-khmer">
                          {addr}
                        </td>
                        <td className="px-5 py-3.5 tabular-nums">
                          <span className="text-[#0F172A] font-extrabold">${Number(order.total_amount_usd).toFixed(2)}</span>
                        </td>
                        <td className="px-5 py-3.5">
                          {getStatusBadge(order)}
                        </td>
                        <td className="px-5 py-3.5">
                          <div className="flex flex-col items-start gap-1">
                            <Button variant="secondary" onClick={() => setFulfillmentOrder(order)}>Manage fulfillment</Button>
                            {needsOwnerKhqrAttestation(order) && (
                              <span className="text-[10px] font-semibold text-amber-800">
                                Attest KHQR receipt before packing
                              </span>
                            )}
                          </div>
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      <div className="flex items-center justify-between gap-4 text-xs text-slate-600">
        <span>{total === 0 ? 'No orders' : `${page * limit + 1}–${Math.min((page + 1) * limit, total)} of ${total} orders`}</span>
        <div className="flex gap-2">
          <Button variant="secondary" disabled={isLoading || page === 0} onClick={() => { setIsLoading(true); setPage(previous => previous - 1); }}>Previous</Button>
          <Button variant="secondary" disabled={isLoading || (page + 1) * limit >= total} onClick={() => { setIsLoading(true); setPage(previous => previous + 1); }}>Next</Button>
        </div>
      </div>
      {fulfillmentOrder && <OrderFulfillment key={fulfillmentOrder.id} order={fulfillmentOrder} owner={isOwner}
        merchantId={integrations.data?.bakong_merchant_id || undefined}
        shopId={user?.shop_id || integrations.data?.shop_id || undefined}
        send={sendFulfillment} onClose={() => setFulfillmentOrder(null)} onSaved={() => fetchOrders(page)} />}

    </div>
  );
}
