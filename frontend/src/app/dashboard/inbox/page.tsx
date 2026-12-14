"use client";
import type { ConversationSummary, InboxMessage, AutomationTurn } from "@/lib/types";
import { apiErrorMessage } from "@/lib/errors";

import { useState, useEffect, useLayoutEffect, useRef, useMemo, useCallback } from "react";
import { Search, Send, ShieldAlert, Bot, ChevronLeft, Sparkles, MessageCircle, Phone, MapPin, RefreshCw, Volume2, VolumeX, AlertTriangle, Crown, Package } from "lucide-react";
import { Button, Input } from "@/components/ui/design-system";
import { useAuth } from "@/context/AuthContext";
import { makeReplySender, deliveryLabel } from "@/lib/manual-reply";
import api from "@/lib/api";
import { InboxAttachment } from "@/components/InboxAttachment";
import { ChannelView, providerNames, Provider } from "@/lib/channels";
import { useMerchantQuery } from "@/lib/merchant-query";
import { useToast } from "@/context/ToastContext";

// Detect Cambodian mobile telecom carrier from phone prefix
const detectCarrier = (phone?: string | null): string => {
  if (!phone) return "Local";
  const cleaned = phone.replace(/[\s\-\+]/g, '');
  const prefix2 = cleaned.slice(0, 3); // e.g. 012, 098, 088
  
  const smartPrefixes = ["010", "015", "016", "081", "086", "087", "093", "096", "098", "070"];
  const cellcardPrefixes = ["011", "012", "014", "017", "061", "076", "077", "078", "079", "085", "089", "092", "095", "099"];
  const metfonePrefixes = ["031", "060", "066", "067", "068", "071", "088", "090", "097"];

  if (smartPrefixes.includes(prefix2)) return "Smart";
  if (cellcardPrefixes.includes(prefix2)) return "Cellcard";
  if (metfonePrefixes.includes(prefix2)) return "Metfone";
  return "Cambodia";
};

export default function InboxPage() {
  const { token } = useAuth();
  return token ? <InboxSession key={token} /> : null;
}

function InboxSession() {
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [activeChatId, setActiveChatId] = useState<string | null>(null);
  const [messages, setMessages] = useState<InboxMessage[]>([]);
  const [automationTurns, setAutomationTurns] = useState<AutomationTurn[]>([]);
  const { token, user } = useAuth();
  const sendReply = useMemo(() => ({ token, send: makeReplySender() }), [token]).send;
  const activeChatRef = useRef(activeChatId);
  useLayoutEffect(() => { activeChatRef.current = activeChatId; }, [activeChatId]);
  const sessionRef = useRef(token);
  useLayoutEffect(() => { sessionRef.current = token; return () => { sessionRef.current = null; }; }, [token]);
  const [replyText, setReplyText] = useState("");
  const [isPaused, setIsPaused] = useState(false);
  const [aiMode, setAiMode] = useState<'autopilot' | 'draft' | 'manual'>('autopilot');
  const [suggestedDraft, setSuggestedDraft] = useState<string>("");
  const [searchQuery, setSearchQuery] = useState("");
  const [inboxFilter, setInboxFilter] = useState<'all' | 'staff' | 'unread'>('all');
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [soundEnabled, setSoundEnabled] = useState(true);
  const [inboxError, setInboxError] = useState('');
  const [chatError, setChatError] = useState('');
  const [inboxLoading, setInboxLoading] = useState(true);
  const channelQuery = useMerchantQuery<ChannelView>("/seller/channels");
  const [assignmentError, setAssignmentError] = useState("");
  const prevMsgCountRef = useRef<number>(0);
  const toast = useToast();
  const conversationRequest = useRef(false);
  const messageRequests = useRef(new Set<string>());

  const playInboundChime = useCallback(() => {
    if (!soundEnabled) return;
    try {
      const AudioCtx = window.AudioContext || (window as Window & { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(587.33, ctx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(880, ctx.currentTime + 0.12);
      gain.gain.setValueAtTime(0.12, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.35);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start();
      osc.stop(ctx.currentTime + 0.35);
      osc.onended = () => { void ctx.close(); };
    } catch  {}
  }, [soundEnabled]);

  const fetchConversations = useCallback(() => {
    if (conversationRequest.current) return Promise.resolve();
    conversationRequest.current = true;
    return api.get('/seller/inbox').then(({ data }) => {
      if (sessionRef.current !== token) return;
      const convList = data || [];
      setConversations(convList); setInboxError('');
      if (convList.length > 0) {
        setActiveChatId(prev => prev || (window.matchMedia('(min-width: 768px)').matches ? convList[0].id : null));
      }
  }).catch(() => {
    if (sessionRef.current === token) { setConversations([]); setActiveChatId(null); setInboxError('Inbox records could not be loaded. Refresh to retry.'); }
  }).finally(() => { conversationRequest.current = false; if (sessionRef.current === token) setInboxLoading(false); });
  }, [token]);

  const fetchMessages = useCallback((id: string) => {
    if (messageRequests.current.has(id)) return Promise.resolve();
    messageRequests.current.add(id);
    return api.get(`/seller/inbox/${id}`).then(({ data }) => {
    if (activeChatRef.current !== id || sessionRef.current !== token) return;
    const newMessages = data?.messages || [];
    setAutomationTurns(data?.automation_turns || []);
    if (prevMsgCountRef.current > 0 && newMessages.length > prevMsgCountRef.current) {
      const last = newMessages[newMessages.length - 1];
      if (last?.role === 'user' || last?.role === 'customer') playInboundChime();
    }
    prevMsgCountRef.current = newMessages.length;
    setChatError(''); setMessages(newMessages); setIsPaused(data?.is_human_takeover ?? false);
    const last = newMessages[newMessages.length - 1];
    const draft = last?.is_draft ? last : null;
    setSuggestedDraft(draft?.content || '');
    if (draft && !data?.is_human_takeover) setAiMode('draft');
  }).catch(() => {
    if (activeChatRef.current === id && sessionRef.current === token) { setMessages([]); setAutomationTurns([]); setChatError('Conversation could not be loaded. Refresh to retry.'); }
  }).finally(() => { messageRequests.current.delete(id); });
  }, [token, playInboundChime]);

  useEffect(() => {
    if (!token) return;
    void fetchConversations();
    const interval = setInterval(() => { if (document.visibilityState === 'visible') void fetchConversations(); }, 4000);
    return () => clearInterval(interval);
  }, [token, fetchConversations]);

  useEffect(() => {
    if (!token || !activeChatId) return;
    void fetchMessages(activeChatId);
    const interval = setInterval(() => { if (document.visibilityState === 'visible') void fetchMessages(activeChatId); }, 2500);
    return () => clearInterval(interval);
  }, [token, activeChatId, fetchMessages]);

  const takeoverBusy = useRef(false);
  const toggleAI = async () => {
    if (!activeChatId || takeoverBusy.current) return;
    takeoverBusy.current = true;
    const chat = activeChatId, sessionToken = token;
    try {
      const res = await api.post(`/seller/inbox/${chat}/takeover`, { enabled: !isPaused });
      if (activeChatRef.current !== chat || sessionRef.current !== sessionToken) return;
      const newStatus = res.data?.is_human_takeover ?? !isPaused;
      setIsPaused(newStatus);
      if (newStatus) {
        setAiMode('manual');
        toast.info("Human Takeover active: AI autonomous replies paused.");
      } else {
        setAiMode('autopilot');
        toast.success("Conversation returned to the shop automation policy.");
      }
      fetchConversations();
    } catch (e)  {
      if (activeChatRef.current === chat && sessionRef.current === sessionToken) toast.error(apiErrorMessage(e, "Failed to change AI mode."));
    } finally { takeoverBusy.current = false; }
  };

  const handleSendReply = async (customText?: string) => {
    const text = customText || replyText;
    const chat = activeChatId;
    const sessionToken = token;
    if (!text.trim() || !chat) return;
    try {
      const receipt = await sendReply(chat, text);
      if (activeChatRef.current !== chat || sessionRef.current !== sessionToken) return;
      setReplyText("");
      setIsPaused(true);
      setAiMode('manual');
      toast.info(receipt.notice || "Reply saved in the delivery queue.");
      fetchMessages(chat);
    } catch (error: unknown) {
      if (activeChatRef.current === chat && sessionRef.current === sessionToken) {
        toast.error(apiErrorMessage(error, "Reply acknowledgment failed. Retry to check the same saved request."));
      }
    }
  };

  const handleManualRefresh = async () => {
    setIsRefreshing(true);
    await fetchConversations();
    if (activeChatId) await fetchMessages(activeChatId);
    setTimeout(() => setIsRefreshing(false), 500);
  };

  const activeConv = conversations.find(c => c.id === activeChatId);
  const activeCarrier = detectCarrier(activeConv?.customer_phone);

  const filteredConversations = conversations.filter(c => {
    if (inboxFilter === 'staff' && !c.is_human_takeover) return false;
    if (inboxFilter === 'unread' && !c.unread_count) return false;
    if (!searchQuery) return true;
    const q = searchQuery.toLowerCase();
    return (
      (c.customer_name || '').toLowerCase().includes(q) ||
      (c.customer_phone || '').includes(q) ||
      (c.last_message || '').toLowerCase().includes(q)
    );
  });

  const renderMessageContent = (msg: InboxMessage) => {
    const incoming = msg.role === 'customer' || msg.role === 'user';
    const senderLabel = incoming
      ? `Buyer via ${providerNames[activeConv?.channel as Provider] || activeConv?.channel || 'unverified channel'}`
      : msg.role === 'human_agent'
        ? 'Store staff'
        : 'AI';

    return (
      <div
        key={msg.id}
        className={`max-w-[92%] rounded-2xl border p-4 space-y-2 shadow-2xs sm:max-w-[82%] ${
          incoming
            ? 'bg-white border-slate-200/80'
            : 'ml-auto bg-blue-50/90 border-blue-200/80'
        }`}
      >
        <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500">
          <div className="flex flex-wrap items-center gap-2 min-w-0">
            <span className="font-semibold text-slate-700">{senderLabel}</span>
            {!incoming && (
              <span className="inline-flex items-center rounded-md bg-white/80 px-2 py-0.5 text-xs font-medium text-slate-600 border border-blue-200/70">
                {deliveryLabel(msg.delivery_status, msg.delivery?.error_code)}
              </span>
            )}
          </div>
          {msg.created_at && (
            <time dateTime={msg.created_at} className="shrink-0 text-xs tabular-nums text-slate-500">
              {new Date(msg.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            </time>
          )}
        </div>
        <p className="font-khmer text-sm leading-relaxed text-slate-900 whitespace-pre-wrap break-words">
          {msg.provider_deleted ? '[Message deleted by sender]' : msg.content}
        </p>
        {msg.provider_edited_at && !msg.provider_deleted && (
          <p className="text-xs text-amber-800">Edited by sender; owner review required</p>
        )}
        {!msg.provider_deleted && activeChatId && msg.attachments?.map(asset => (
          <InboxAttachment key={token + ':' + activeChatId + ':' + asset.id} conversation={activeChatId} attachment={asset} />
        ))}
        {msg.delivery?.review_required && !msg.delivery?.reviewed_at && user?.role === 'OWNER' && (
          <button
            type="button"
            className="inline-flex min-h-11 sm:min-h-10 items-center rounded-lg border border-amber-300 bg-amber-50 px-3 py-1.5 text-xs font-semibold text-amber-900 hover:bg-amber-100 transition-colors"
            onClick={async () => {
              const chat = activeChatId;
              try {
                await api.post(`/seller/inbox/${chat}/delivery/${msg.delivery!.outbox_id}/acknowledge`);
                if (chat && activeChatRef.current === chat && sessionRef.current === token) {
                  toast.info('Review recorded. The message was not resent.');
                  void fetchMessages(chat);
                }
              } catch {
                if (activeChatRef.current === chat && sessionRef.current === token) {
                  toast.error('Could not record the delivery review.');
                }
              }
            }}
          >
            Record owner review without resending
          </button>
        )}
      </div>
    );
  };

  return (
    <div className="flex h-[calc(100dvh-10.5rem)] min-h-[32rem] md:h-[calc(100vh-8.5rem)] rounded-2xl overflow-hidden bg-white border border-slate-200 shadow-sm">
      
      {/* 1. Left Column: Live Buyer Queue with Escalation & Bargaining Badges */}
      <div className={`w-full md:w-80 border-r border-slate-200 flex flex-col bg-slate-50/70 shrink-0 ${activeChatId ? 'hidden md:flex' : 'flex'}`}>
        
        {/* Search & Channel Header */}
        <div className="p-4 border-b border-slate-200 bg-white space-y-3 shrink-0">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2.5 min-w-0">
              <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-blue-50 text-[#1B38A6] border border-blue-100 shrink-0">
                <MessageCircle size={16} aria-hidden="true" />
              </div>
              <div className="min-w-0">
                <h2 className="text-sm font-semibold text-[#0F172A] truncate">
                  Conversation inbox
                </h2>
                <p className="text-xs text-slate-500 tabular-nums">
                  {filteredConversations.length} {filteredConversations.length === 1 ? 'thread' : 'threads'}
                </p>
              </div>
            </div>
            <div className="flex items-center gap-1 shrink-0">
              <button
                type="button"
                onClick={() => setSoundEnabled(!soundEnabled)}
                title={soundEnabled ? "Mute chime" : "Enable chime"}
                aria-label={soundEnabled ? "Mute inbound chime" : "Enable inbound chime"}
                aria-pressed={soundEnabled}
                className="inline-flex min-h-11 min-w-11 items-center justify-center rounded-xl text-slate-500 hover:text-slate-800 hover:bg-slate-100 transition-colors"
              >
                {soundEnabled ? <Volume2 size={16} className="text-[#1B38A6]" aria-hidden="true" /> : <VolumeX size={16} aria-hidden="true" />}
              </button>
              <button
                type="button"
                onClick={handleManualRefresh}
                title="Refresh inbox"
                aria-label="Refresh inbox"
                className="inline-flex min-h-11 min-w-11 items-center justify-center rounded-xl text-slate-500 hover:text-slate-800 hover:bg-slate-100 transition-colors"
              >
                <RefreshCw size={16} className={isRefreshing ? "animate-spin text-[#1B38A6]" : ""} aria-hidden="true" />
              </button>
            </div>
          </div>

          <div className="grid grid-cols-3 gap-1.5 rounded-xl bg-slate-100/90 p-1" role="group" aria-label="Conversation filters">
            {([['all', 'All'], ['staff', 'Needs staff'], ['unread', 'Unread']] as const).map(([value, label]) => (
              <button
                key={value}
                type="button"
                aria-pressed={inboxFilter === value}
                onClick={() => setInboxFilter(value)}
                className={`min-h-11 rounded-lg px-2.5 text-xs font-semibold transition-colors ${
                  inboxFilter === value
                    ? 'bg-white text-[#1B38A6] shadow-2xs border border-slate-200/80'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {label}
              </button>
            ))}
          </div>

          <div className="relative">
            <Search className="pointer-events-none absolute left-3.5 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" aria-hidden="true" />
            <Input
              aria-label="Search conversations"
              placeholder="Search buyer name, phone, or message..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10 h-11 text-sm bg-slate-50 border-slate-200 rounded-xl focus:bg-white"
            />
          </div>
        </div>

        {/* Conversation List */}
        <div className="flex-1 overflow-y-auto p-2.5 space-y-2">
          {inboxError && <p role="alert" className="rounded-xl border border-rose-200 bg-rose-50 p-3.5 text-sm text-rose-700">{inboxError}</p>}
          {inboxLoading && <p role="status" className="p-4 text-sm text-slate-500">Loading conversations...</p>}
          {!inboxLoading && !inboxError && filteredConversations.length === 0 && (
            <div className="p-6 text-center text-xs flex flex-col items-center justify-center h-64 text-slate-500">
              <div className="w-12 h-12 rounded-2xl bg-blue-50 border border-blue-200/80 flex items-center justify-center text-[#1B38A6] mb-3 shadow-sm">
                <MessageCircle size={22} aria-hidden="true" />
              </div>
              <span className="font-semibold text-sm text-[#0F172A]">No conversations recorded</span>
              <p className="text-xs text-slate-500 mt-1.5 max-w-[220px] leading-relaxed">
                Live outbound delivery is disabled. Recorded inbound conversations will appear here.
              </p>
            </div>
          )}

          {filteredConversations.map(conv => {
            const isSelected = conv.id === activeChatId;
            const carrier = detectCarrier(conv.customer_phone);
            const displayName = conv.customer_name || `Buyer @${String(conv.customer_id || '').slice(0, 8)}`;
            const isWholesale = conv.takeover_reason === "WHOLESALE_LEAD";
            const isComplaint = conv.takeover_reason === "CUSTOMER_COMPLAINT";

            return (
              <button
                key={conv.id}
                type="button"
                onClick={() => setActiveChatId(conv.id)}
                className={`w-full text-left p-3.5 rounded-2xl transition-colors border flex flex-col gap-2 ${
                  isSelected
                    ? 'bg-blue-50/90 border-blue-300 shadow-2xs'
                    : conv.is_human_takeover
                      ? isComplaint
                        ? 'border-rose-200 bg-rose-50/50 hover:bg-rose-50/80'
                        : 'border-amber-200 bg-amber-50/40 hover:bg-amber-50/70'
                      : 'bg-white border-slate-200/70 hover:border-slate-300 hover:bg-slate-50/80'
                }`}
              >
                <div className="flex items-start justify-between gap-2 w-full">
                  <div className="flex items-center gap-2.5 min-w-0">
                    <div className="w-9 h-9 rounded-xl bg-[#0F172A] text-white flex items-center justify-center text-xs font-bold shrink-0">
                      {displayName.charAt(0)}
                    </div>
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-1.5">
                        <span className={`text-sm font-semibold truncate ${isSelected ? 'text-[#1B38A6]' : 'text-[#0F172A]'}`}>
                          {displayName}
                        </span>
                        {conv.buyer_tier === "VIP" && (
                          <span className="inline-flex items-center gap-0.5 text-xs font-semibold bg-amber-100 text-amber-900 border border-amber-300 px-1.5 py-0.5 rounded-md">
                            <Crown size={10} aria-hidden="true" /> VIP
                          </span>
                        )}
                        {conv.customer_phone && (
                          <span className="text-xs font-medium bg-slate-100 text-slate-600 border border-slate-200 px-1.5 py-0.5 rounded-md">
                            {carrier}
                          </span>
                        )}
                      </div>
                      <span className="text-xs text-slate-500 block truncate">
                        {conv.customer_phone || `ID: ${String(conv.customer_id || '').slice(0, 10)}`}
                      </span>
                    </div>
                  </div>
                  <span className="text-xs text-slate-500 tabular-nums shrink-0 font-medium pt-0.5">
                    <span suppressHydrationWarning>{conv.updated_at ? new Date(conv.updated_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : ''}</span>
                  </span>
                </div>

                <div className="pl-11 space-y-1">
                  <p className={`text-xs truncate font-khmer leading-relaxed ${isSelected ? 'text-slate-900 font-medium' : 'text-slate-600'}`}>
                    {conv.last_message || "No messages yet"}
                  </p>
                  <p className="text-xs text-slate-500 flex flex-wrap items-center gap-1.5">
                    <span>{providerNames[conv.channel as Provider] || conv.channel || 'Unverified channel'}</span>
                    {conv.unread_count ? (
                      <span className="inline-flex items-center rounded-full bg-blue-100 px-2 py-0.5 font-semibold text-[#1B38A6]">
                        {conv.unread_count} unread
                      </span>
                    ) : null}
                  </p>
                  {conv.last_delivery_status && conv.last_delivery_status !== 'received' && (
                    <span className="block text-xs text-slate-600 truncate">
                      {deliveryLabel(conv.last_delivery_status, conv.last_delivery_error)}
                    </span>
                  )}
                </div>

                <div className="flex flex-wrap items-center justify-between gap-2 pl-11 pt-2 border-t border-slate-100">
                  <span className="text-xs text-slate-500 font-khmer leading-relaxed truncate max-w-[130px]">
                    {conv.customer_address ? String(conv.customer_address).split(',')[0] : "Address not recorded"}
                  </span>

                  <div className="flex flex-wrap items-center gap-1.5">
                    {conv.last_bargain_at && (
                      <span className="text-xs font-semibold bg-emerald-50 text-emerald-800 border border-emerald-200 px-2 py-0.5 rounded-md">
                        Bargaining
                      </span>
                    )}

                    {conv.is_human_takeover ? (
                      isWholesale ? (
                        <span className="text-xs font-semibold bg-amber-100 text-amber-900 border border-amber-300 px-2 py-0.5 rounded-full inline-flex items-center gap-1">
                          <Package size={11} aria-hidden="true" /> Wholesale Lead
                        </span>
                      ) : isComplaint ? (
                        <span className="text-xs font-semibold bg-rose-100 text-rose-900 border border-rose-300 px-2 py-0.5 rounded-full inline-flex items-center gap-1">
                          <AlertTriangle size={11} aria-hidden="true" /> Complaint
                        </span>
                      ) : (
                        <span className="text-xs font-semibold bg-amber-100 text-amber-900 border border-amber-300 px-2 py-0.5 rounded-full inline-flex items-center gap-1">
                          Takeover
                        </span>
                      )
                    ) : (
                      <span className="text-xs font-semibold bg-teal-50 text-[#00938C] border border-teal-200/80 px-2 py-0.5 rounded-full inline-flex items-center gap-1">
                        <Sparkles size={11} aria-hidden="true" /> AI Pilot
                      </span>
                    )}
                  </div>
                </div>
              </button>
            );
          })}
        </div>
      </div>

      {/* 2. Middle Column: Conversation Thread & Co-Pilot */}
      {activeChatId ? (
        <div className="flex-1 flex flex-col bg-slate-50 border-r border-slate-200 min-w-0">
          
          {/* Thread Header */}
          <div className="border-b border-slate-200 flex flex-wrap items-center justify-between gap-3 px-4 py-3 md:px-6 bg-white shrink-0">
            <div className="flex items-center gap-3 min-w-0">
              <button
                type="button"
                onClick={() => setActiveChatId(null)}
                aria-label="Back to conversations"
                className="md:hidden inline-flex min-h-11 min-w-11 items-center justify-center rounded-xl text-slate-600 hover:text-slate-900 hover:bg-slate-100 transition-colors shrink-0"
              >
                <ChevronLeft size={20} aria-hidden="true" />
              </button>
              
              <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-[#1B38A6] to-[#2563EB] flex items-center justify-center font-bold text-sm text-white shadow-xs shrink-0">
                {(activeConv?.customer_name || 'B').charAt(0)}
              </div>
              <div className="min-w-0 space-y-0.5">
                <h2 className="text-sm font-bold text-[#0F172A] flex flex-wrap items-center gap-2 min-w-0">
                  <span className="truncate">
                    {activeConv?.customer_name || `Buyer @${String(activeConv?.customer_id || '').slice(0, 8)}`}
                  </span>
                  {activeConv?.buyer_tier === "VIP" && (
                    <span className="text-xs bg-amber-100 text-amber-900 border border-amber-300 px-2 py-0.5 rounded-full font-semibold inline-flex items-center gap-1">
                      <Crown size={11} aria-hidden="true" /> VIP Regular
                    </span>
                  )}
                  {activeConv?.customer_phone && (
                    <span className="text-xs bg-blue-50 text-[#1B38A6] px-2.5 py-0.5 rounded-full border border-blue-200 font-semibold shrink-0">
                      {activeCarrier} · {activeConv?.customer_phone}
                    </span>
                  )}
                </h2>
                <span className="text-xs text-slate-500 font-khmer leading-relaxed flex items-center gap-1.5 truncate">
                  <MapPin size={12} className="text-slate-400 shrink-0" aria-hidden="true" />
                  <span className="truncate">{activeConv?.customer_address || "Cambodia"}</span>
                </span>
              </div>
            </div>

            {/* 3-Mode Segmented Control */}
            <div className="flex flex-wrap items-center bg-slate-100 p-1 rounded-xl text-xs font-semibold border border-slate-200/80 gap-1 w-full sm:w-auto" role="group" aria-label="Conversation automation mode">
              <button
                type="button"
                aria-pressed={aiMode === 'autopilot' && !isPaused}
                onClick={() => {
                  if (isPaused) toggleAI();
                  setAiMode('autopilot');
                }}
                className={`min-h-11 sm:min-h-10 flex-1 sm:flex-initial px-3 py-1.5 rounded-lg transition-colors inline-flex items-center justify-center gap-1.5 ${
                  aiMode === 'autopilot' && !isPaused
                    ? 'bg-[#1B38A6] text-white shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
                title="Resume this conversation under the shop trust policy"
              >
                <Sparkles size={13} className={aiMode === 'autopilot' && !isPaused ? 'text-amber-300' : ''} aria-hidden="true" />
                <span>Resume AI</span>
              </button>
              <button
                type="button"
                aria-pressed={aiMode === 'draft'}
                onClick={() => {
                  setAiMode('draft');
                  toast.info("Drafts follow the shop trust mode configured by its owner.");
                }}
                className={`min-h-11 sm:min-h-10 flex-1 sm:flex-initial px-3 py-1.5 rounded-lg transition-colors inline-flex items-center justify-center gap-1.5 ${
                  aiMode === 'draft'
                    ? 'bg-white text-[#1B38A6] shadow-xs border border-slate-200/80'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
                title="AI prepares draft for 1-click review"
              >
                <span>Draft Co-Pilot</span>
              </button>
              <button
                type="button"
                aria-pressed={isPaused || aiMode === 'manual'}
                onClick={() => {
                  if (!isPaused) toggleAI();
                  setAiMode('manual');
                }}
                className={`min-h-11 sm:min-h-10 flex-1 sm:flex-initial px-3 py-1.5 rounded-lg transition-colors inline-flex items-center justify-center gap-1.5 ${
                  isPaused || aiMode === 'manual'
                    ? 'bg-amber-600 text-white shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
                title="Human Staff Takeover"
              >
                <span>Takeover</span>
              </button>
            </div>
          </div>

          {/* Operational Actions & Staff Assignment Toolbar */}
          <div className="px-4 py-2.5 md:px-6 bg-slate-50/90 border-b border-slate-200 flex flex-wrap gap-3 items-center justify-between text-xs">
            <span className="inline-flex items-center gap-1.5 font-medium text-slate-600">
              <span className="h-2 w-2 rounded-full bg-amber-500 shrink-0" aria-hidden="true" />
              Live delivery is disabled.
            </span>
            <div className="flex flex-wrap items-center gap-2.5">
              <Button
                type="button"
                variant="outline"
                className="min-h-11 sm:min-h-10 h-11 sm:h-10 px-3 text-xs"
                onClick={async () => {
                  const chat = activeChatId, last = [...messages].reverse().find(m => m.role === 'user');
                  if (!last) return;
                  try {
                    await api.post(`/seller/inbox/${chat}/read`, { through_message_id: last.id });
                    if (activeChatRef.current === chat && sessionRef.current === token) void fetchConversations();
                  } catch {
                    if (activeChatRef.current === chat && sessionRef.current === token) toast.error('Read state was not saved.');
                  }
                }}
              >
                Mark loaded messages read
              </Button>
              {user?.role === 'OWNER' && channelQuery.data && (
                <label className="inline-flex items-center gap-2 font-medium text-slate-600">
                  <span>Assigned staff</span>
                  <select
                    aria-label="Assigned staff"
                    className="min-h-11 sm:min-h-10 rounded-xl border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-800 focus:border-[#1B38A6] focus:outline-none"
                    value={activeConv?.assigned_to || ''}
                    onChange={async event => {
                      const chat = activeChatId;
                      try {
                        await api.post(`/seller/inbox/${chat}/assignment`, { assigned_to: event.target.value || null });
                        if (activeChatRef.current === chat && sessionRef.current === token) {
                          setAssignmentError('');
                          void fetchConversations();
                          void fetchMessages(chat);
                        }
                      } catch {
                        if (activeChatRef.current === chat && sessionRef.current === token) {
                          setAssignmentError('Assignment was not saved. Refresh and retry.');
                        }
                      }
                    }}
                  >
                    <option value="">Unassigned</option>
                    {channelQuery.data.staff.map(s => <option key={s.id} value={s.id}>{s.email}</option>)}
                  </select>
                </label>
              )}
            </div>
            {assignmentError && <p role="alert" className="w-full text-rose-700 font-medium">{assignmentError}</p>}
          </div>

          {/* Messages Feed */}
          <div className="flex-1 overflow-y-auto p-4 md:p-6 space-y-4">
            {messages.map(renderMessageContent)}

            {isPaused && (
              <div className="flex items-center justify-center gap-3 py-3">
                <div className="h-px bg-[#E4E7EF] flex-1" />
                <span className="px-3.5 py-1.5 text-xs font-semibold text-amber-900 inline-flex items-center gap-2 bg-amber-50 rounded-full border border-amber-300 shadow-2xs">
                  <ShieldAlert size={14} className="text-amber-700 shrink-0" aria-hidden="true" />
                  <span>
                    AI Paused · Shop Owner in Manual Control
                    {activeConv?.takeover_reason && ` (${activeConv.takeover_reason})`}
                  </span>
                </span>
                <div className="h-px bg-[#E4E7EF] flex-1" />
              </div>
            )}
          </div>

          <div role="status" className="px-4 py-2.5 md:px-6 text-xs leading-relaxed text-amber-900 bg-amber-50/90 border-t border-amber-200/70">
            {chatError && <span role="alert" className="font-semibold text-rose-700">{chatError} </span>}
            Live delivery is disabled. Saved replies do not reach buyers until the provider integration is verified.
            {automationTurns.some(t => t.status === 'review_required') && (
              <p className="mt-1 font-medium">An automated turn has an uncertain result. Review orders and payments before resuming AI.</p>
            )}
            {automationTurns.some(t => ['failed', 'blocked'].includes(t.status)) && (
              <p className="mt-1 font-medium">An automated turn stopped. Check pause settings, account access and quota before continuing.</p>
            )}
          </div>

          {/* Reply Bar & Optional Draft Review Box */}
          <div className="p-3.5 md:px-5 md:py-4 bg-white border-t border-slate-200 space-y-3 shrink-0">
            {aiMode === 'draft' && suggestedDraft && (
              <div className="p-3.5 bg-blue-50/80 border border-blue-200/90 rounded-2xl flex flex-col sm:flex-row sm:items-start justify-between gap-3 shadow-2xs animate-in slide-in-from-bottom-2">
                <div className="space-y-1 min-w-0">
                  <div className="flex items-center gap-1.5 text-xs font-semibold text-[#1B38A6]">
                    <Sparkles size={13} className="text-[#1B38A6] shrink-0" aria-hidden="true" />
                    <span>AI suggested reply (Spoken Khmer)</span>
                  </div>
                  <p className="text-sm font-khmer text-slate-800 leading-relaxed">
                    {suggestedDraft}
                  </p>
                </div>
                <div className="flex flex-wrap items-center gap-2 shrink-0">
                  <button
                    type="button"
                    onClick={() => {
                      setReplyText(suggestedDraft);
                      toast.info("Draft loaded into reply field for editing.");
                    }}
                    className="min-h-11 sm:min-h-10 px-3.5 py-1.5 text-xs font-semibold text-slate-700 bg-white hover:bg-slate-100 rounded-xl border border-slate-200 transition-colors"
                  >
                    Edit
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      handleSendReply(suggestedDraft);
                    }}
                    className="min-h-11 sm:min-h-10 px-3.5 py-1.5 text-xs font-semibold text-white bg-[#1B38A6] hover:bg-[#142C85] rounded-xl shadow-xs inline-flex items-center gap-1.5 transition-colors"
                  >
                    <Send size={13} aria-hidden="true" />
                    <span>Save draft reply</span>
                  </button>
                </div>
              </div>
            )}

            <div className="flex items-center gap-2.5">
              <Input
                value={replyText}
                onChange={(e) => setReplyText(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSendReply()}
                placeholder={isPaused ? "Type your manual reply (Khmer or English)..." : aiMode === 'draft' ? "Review AI draft above, or type custom message..." : "Type a reply..."}
                className="min-h-11 h-11 flex-1 bg-slate-50 border-slate-200 rounded-xl font-khmer text-sm leading-relaxed focus:bg-white transition-colors"
              />
              <Button
                type="button"
                onClick={() => handleSendReply()}
                disabled={!replyText.trim()}
                aria-label="Save reply"
                variant="primary"
                className="min-h-11 h-11 px-4 rounded-xl shrink-0 gap-2 shadow-xs"
              >
                <Send size={15} aria-hidden="true" />
                <span>Save reply</span>
              </Button>
            </div>
          </div>
        </div>
      ) : (
        <div className="flex-1 hidden md:flex flex-col items-center justify-center bg-slate-50 text-slate-500 p-8 text-center">
          <div className="w-16 h-16 rounded-2xl bg-white border border-slate-200 flex items-center justify-center text-[#1B38A6] mb-4 shadow-sm">
            <Bot size={30} aria-hidden="true" />
          </div>
          <h2 className="text-base font-bold text-[#0F172A]">Select a conversation</h2>
          <p className="text-sm text-slate-500 mt-1.5 max-w-sm leading-relaxed">
            Review buyer messages, delivery queue status, or switch to Takeover to write a manual reply.
          </p>
        </div>
      )}

      {/* 3. Right Column: CRM & Buyer Memory Telemetry */}
      <div className="hidden lg:flex w-80 bg-white border-l border-slate-200 flex-col shrink-0">
        <div className="h-16 border-b border-slate-200 flex items-center px-5 justify-between shrink-0">
          <span className="text-sm font-semibold text-[#0F172A] flex items-center gap-2">
            <Sparkles size={15} className="text-[#1B38A6]" aria-hidden="true" />
            Customer details
          </span>
        </div>
        
        {activeChatId ? (
          <div className="p-5 space-y-5 text-xs overflow-y-auto flex-1">
            
            {/* Buyer Profile Card */}
            <section className="space-y-2.5">
              <h3 className="text-xs font-semibold text-slate-500">Customer profile</h3>
              <div className="p-3.5 bg-slate-50/80 rounded-2xl border border-slate-200 space-y-2.5">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-slate-500 font-medium">Name</span>
                  <span className="font-semibold text-[#0F172A] text-right truncate">{activeConv?.customer_name || "TikTok Buyer"}</span>
                </div>
                <div className="flex items-center justify-between gap-2">
                  <span className="text-slate-500 font-medium">Buyer tier</span>
                  <span className={`text-xs font-semibold px-2.5 py-0.5 rounded-full ${
                    activeConv?.buyer_tier === 'VIP'
                      ? 'bg-amber-100 text-amber-900 border border-amber-300'
                      : activeConv?.buyer_tier === 'RETURNING'
                        ? 'bg-blue-100 text-[#1B38A6] border border-blue-200'
                        : 'bg-slate-100 text-slate-700'
                  }`}>
                    {activeConv?.buyer_tier || "NEW"}
                  </span>
                </div>
                <div className="flex items-center justify-between gap-2">
                  <span className="text-slate-500 font-medium">Historical order count (unverified)</span>
                  <span className="font-semibold text-[#1B38A6] tabular-nums shrink-0">{activeConv?.customer_orders || 0} Orders</span>
                </div>
                <div className="flex items-center justify-between gap-2">
                  <span className="text-slate-500 font-medium">Historical CRM funds (unverified)</span>
                  <span className="font-semibold text-emerald-700 tabular-nums shrink-0">${Number(activeConv?.customer_ltv || 0).toFixed(2)}</span>
                </div>
                {activeConv?.communication_style_notes && (
                  <div className="pt-2 text-xs text-slate-600 bg-white p-2.5 rounded-xl border border-slate-200 font-khmer leading-relaxed">
                    <span className="font-semibold text-slate-700 block mb-0.5 font-sans">Communication habits</span>
                    {activeConv.communication_style_notes}
                  </div>
                )}
              </div>
            </section>

            {/* Cultural Bargaining Tracker */}
            {activeConv?.last_bargain_at && (
              <section className="space-y-2.5">
                <h3 className="text-xs font-semibold text-slate-500">Bargaining telemetry</h3>
                <div className="p-3.5 bg-emerald-50/70 rounded-2xl border border-emerald-200 space-y-1.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-emerald-800 font-semibold">Quoted price</span>
                    <span className="font-bold text-emerald-700 text-sm tabular-nums">
                      {activeConv.bargain_offered_price !== null && activeConv.bargain_offered_price !== undefined
                        ? `$${Number(activeConv.bargain_offered_price).toFixed(2)}`
                        : 'Not recorded'}
                    </span>
                  </div>
                  <p className="text-xs text-emerald-800 leading-relaxed">
                    Bargain quote recorded for merchant review. Automated win-back follow-ups are disabled.
                  </p>
                </div>
              </section>
            )}

            {/* Extracted Cambodian Entities */}
            <section className="space-y-2.5">
              <h3 className="text-xs font-semibold text-slate-500">Extracted delivery info</h3>
              <div className="p-3.5 bg-slate-50/80 rounded-2xl border border-slate-200 space-y-2.5">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-slate-500 flex items-center gap-1.5">
                    <Phone size={12} className="text-[#1B38A6]" aria-hidden="true" /> Phone
                  </span>
                  <span className="font-mono font-semibold text-[#0F172A]">{activeConv?.customer_phone || "Not provided"}</span>
                </div>
                <div className="flex items-start justify-between gap-2">
                  <span className="text-slate-500 flex items-center gap-1.5 shrink-0">
                    <MapPin size={12} className="text-[#00938C]" aria-hidden="true" /> Destination
                  </span>
                  <span className="font-semibold text-[#0F172A] text-right font-khmer leading-relaxed break-words">
                    {activeConv?.customer_address || "Address not recorded"}
                  </span>
                </div>
              </div>
            </section>

            {/* Fulfillment Readiness */}
            <section className="p-4 bg-blue-50/60 rounded-2xl border border-blue-200/80 space-y-2.5">
              <h3 className="text-xs font-semibold text-[#1B38A6]">
                Fulfillment readiness
              </h3>
              <p className="text-xs text-slate-700 leading-relaxed">
                Review the recorded phone and address before manual fulfillment. Carrier booking is disabled.
              </p>
              <div className="pt-0.5 flex flex-wrap gap-2">
                <span className="px-2.5 py-1 rounded-lg bg-white border border-blue-200 text-[#1B38A6] font-semibold text-xs">
                  J&amp;T Express
                </span>
                <span className="px-2.5 py-1 rounded-lg bg-white border border-teal-200 text-[#00938C] font-semibold text-xs">
                  Virak Buntham VET
                </span>
              </div>
            </section>

          </div>
        ) : (
          <div className="p-6 text-xs text-slate-500 text-center mt-16 leading-relaxed">
            Select a conversation to review messages, handoff and saved delivery state.
          </div>
        )}
      </div>

    </div>
  );
}

