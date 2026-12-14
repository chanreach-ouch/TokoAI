"use client";

import { useState, useEffect, useLayoutEffect, useRef } from "react";
import api from "@/lib/api";
import { useMerchantQuery } from "@/lib/merchant-query";
import { MerchantState } from "@/components/MerchantState";
import { Button } from "@/components/ui/design-system";
import { useAuth } from "@/context/AuthContext";
import { Bot, Sparkles, AlertTriangle, TrendingUp, DollarSign, Send, RefreshCw, BarChart2 } from "lucide-react";

interface ProductForecast {
  product_id: string;
  sku: string;
  name: string;
  current_stock: number;
  retail_price_usd: number;
  cost_price_usd: number;
  min_negotiation_price: number;
  unit_margin_usd: number | null;
  unit_margin_pct: number | null;
  daily_velocity: number;
  units_sold_30d: number;
  days_until_stockout: number | null;
  stock_status: string;
  recommended_reorder_qty: number;
}

interface BIPnLSummary {
  gross_revenue_usd: number;
  gross_revenue_khr: number;
  total_cogs_usd: number | null;
  gross_profit_usd: number | null;
  gross_margin_pct: number | null;
}

interface ChatMessage {
  id: string;
  role: "user" | "advisor";
  content: string;
  toolCalled?: string;
  data?: unknown;
}

interface BIReport {
  products_forecast: ProductForecast[]; pnl_summary: BIPnLSummary; critical_stockouts_count: number;
  drop_off_metrics: { cart_abandoned: number | null; payment_pending: number; bargain_exit: number | null };
}
export default function ConsultantPage() {
  const { token } = useAuth();
  return token ? <ConsultantSession key={token}/> : null;
}
function ConsultantSession() {
  const { token } = useAuth();
  const sessionRef = useRef(token);
  useLayoutEffect(() => {
    sessionRef.current = token;
    return () => { sessionRef.current = null; };
  }, [token]);
  const report = useMerchantQuery<BIReport>('/seller/analytics/business-intelligence', true);
  // Chat State
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([
    {
      id: "init",
      role: "advisor",
      content: "ជម្រាបសួរលោកអ្នក! ខ្ញុំជា TokoAI Business & Sales Advisor សម្រាប់ហាងរបស់អ្នក។ តើអ្នកចង់ឱ្យខ្ញុំជួយពិនិត្យមើលស្តុក ឬទិន្នន័យហាងដែលបានកត់ត្រាដែរទេ?"
    }
  ]);
  const [inputMessage, setInputMessage] = useState("");
  const [sending, setSending] = useState(false);
  const chatBottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => { chatBottomRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [chatMessages]);

  const handleSendMessage = async (textToSend?: string) => {
    const text = (textToSend || inputMessage).trim();
    if (!text || sending) return;
    const sessionToken = token;

    const userMsg: ChatMessage = {
      id: Date.now().toString(),
      role: "user",
      content: text
    };
    const recentHistory = chatMessages
      .filter(m => m.id !== "init")
      .slice(-6)
      .map(m => ({ role: m.role === "user" ? "user" : "model", content: m.content }));
    setChatMessages(prev => [...prev, userMsg]);
    setInputMessage("");
    setSending(true);

    try {
      const res = await api.post("/consultant/chat", { message: text, history: recentHistory });
      if (sessionRef.current !== sessionToken) return;
      const advisorMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: "advisor",
        content: res.data.reply || "No analysis response was returned. Please retry.",
        toolCalled: res.data.tool_called,
        data: res.data.data
      };
      setChatMessages(prev => [...prev, advisorMsg]);
    } catch (err: unknown) {
      if (sessionRef.current !== sessionToken) return;
      const detail = (err as { response?: { data?: { detail?: unknown } } })?.response?.data?.detail;
      setChatMessages(prev => [
        ...prev,
        {
          id: (Date.now() + 1).toString(),
          role: "advisor",
          content: typeof detail === "string" && detail.trim()
            ? detail
            : "Consultant is temporarily unavailable. Your recorded KPI and stock planning table above remains live — please retry shortly."
        }
      ]);
    } finally {
      if (sessionRef.current === sessionToken) setSending(false);
    }
  };

  if (!report.data) return <MerchantState {...report}/>;
  const { products_forecast: forecasts, pnl_summary: pnl, critical_stockouts_count: criticalCount, drop_off_metrics: dropOffs } = report.data;
  return (
    <div className="space-y-6 pb-8">
      {/* Top Header */}
      <header className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-200 pb-4">
        <div className="flex items-start gap-3.5 min-w-0">
          <div className="p-2.5 bg-blue-50 text-[#1B38A6] rounded-xl border border-blue-200/80 shrink-0 mt-0.5">
            <Bot size={22} className="stroke-[2.2]" aria-hidden="true" />
          </div>
          <div className="min-w-0 space-y-1">
            <div className="flex flex-wrap items-center gap-2.5">
              <h1 className="text-2xl font-bold text-[#0F172A] tracking-tight">
                Business assistant
              </h1>
              <span className="inline-flex items-center rounded-full bg-blue-50 text-[#1B38A6] text-xs font-semibold px-2.5 py-0.5 border border-blue-200/80">
                Recorded data
              </span>
            </div>
            <p className="text-sm text-slate-600 font-khmer leading-relaxed">
              ប្រព័ន្ធវិភាគស្តុក ព្យាករណ៍ការដាច់ស្តុក និងទីប្រឹក្សាយុទ្ធសាស្ត្រលក់ស្វ័យប្រវត្ត
            </p>
          </div>
        </div>

        <Button
          type="button"
          variant="secondary"
          onClick={report.refresh}
          disabled={report.loading}
          className="min-h-11 px-4 rounded-xl shrink-0"
        >
          <RefreshCw size={15} className={report.loading ? "animate-spin" : ""} aria-hidden="true" />
          <span>Refresh insights</span>
        </Button>
      </header>

      {/* KPI Summary Strip */}
      <section aria-label="Recorded shop metrics" className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Critical Stockouts Alert */}
        <div className={`p-5 rounded-2xl border shadow-2xs space-y-2 ${criticalCount > 0 ? 'bg-amber-50/70 border-amber-200' : 'bg-white border-slate-200'}`}>
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-semibold text-slate-600">Stock alerts</span>
            <div className={`p-2 rounded-xl shrink-0 ${criticalCount > 0 ? 'bg-amber-100 text-amber-800' : 'bg-slate-100 text-slate-600'}`}>
              <AlertTriangle size={16} aria-hidden="true" />
            </div>
          </div>
          <div className="text-2xl font-bold text-[#0F172A] tracking-tight tabular-nums">
            {criticalCount} <span className="text-xs font-semibold text-slate-500">SKUs</span>
          </div>
          <p className="text-xs text-slate-600 font-khmer leading-relaxed">
            {criticalCount > 0 ? "ទំនិញជិតអស់ក្នុងរយៈពេល ≤ ៥ ថ្ងៃ" : "No recorded critical stock alerts"}
          </p>
        </div>

        {/* Owner-attested funds (30d) */}
        <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-2xs space-y-2">
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-semibold text-slate-600">Owner-attested funds (30d)</span>
            <div className="p-2 rounded-xl bg-emerald-50 text-emerald-700 shrink-0">
              <DollarSign size={16} aria-hidden="true" />
            </div>
          </div>
          <div className="text-2xl font-bold text-[#0F172A] tracking-tight tabular-nums">
            ${pnl.gross_revenue_usd.toLocaleString("en-US", { minimumFractionDigits: 2 })}
          </div>
          <p className="text-xs text-slate-500 leading-relaxed">
            Recorded from owner-attested receipts.
          </p>
        </div>

        {/* Total COGS & Margin */}
        <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-2xs space-y-2">
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-semibold text-slate-600">Gross profit (margin)</span>
            <div className="p-2 rounded-xl bg-blue-50 text-[#1B38A6] shrink-0">
              <TrendingUp size={16} aria-hidden="true" />
            </div>
          </div>
          <div className="text-2xl font-bold text-[#0F172A] tracking-tight tabular-nums">
            {pnl.gross_profit_usd === null ? 'Unknown' : `$${pnl.gross_profit_usd.toLocaleString("en-US", { minimumFractionDigits: 2 })}`}
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            Historical cost evidence is unavailable; profit is not inferred.
          </p>
        </div>

        {/* Drop-Off Health */}
        <div className="p-5 rounded-2xl bg-white border border-slate-200 shadow-2xs space-y-2">
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-semibold text-slate-600">Checkout health</span>
            <div className="p-2 rounded-xl bg-slate-100 text-slate-700 shrink-0">
              <BarChart2 size={16} aria-hidden="true" />
            </div>
          </div>
          <div className="text-2xl font-bold text-[#0F172A] tracking-tight tabular-nums">
            {dropOffs.payment_pending} <span className="text-xs font-semibold text-slate-500">Unpaid orders</span>
          </div>
          <p className="text-xs text-slate-600 leading-relaxed">
            Abandonment and negotiation exit causes are unknown.
          </p>
        </div>
      </section>

      {/* Main Responsive Split: Stock Planning Table + Advisor Console */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start">
        {/* Left: Predictive SKU Stockout Forecast Table */}
        <section aria-labelledby="stock-planning-heading" className="xl:col-span-7 bg-white rounded-2xl border border-slate-200 shadow-2xs overflow-hidden min-w-0">
          <div className="px-5 py-4 sm:px-6 border-b border-slate-200/80 flex flex-wrap items-start justify-between gap-3">
            <div className="space-y-1 min-w-0">
              <h2 id="stock-planning-heading" className="text-base font-bold text-[#0F172A]">
                Stock planning estimates
              </h2>
              <p className="text-xs text-slate-600 leading-relaxed">
                Estimates from exact products on owner-attested receipts. No sales history means no forecast.
              </p>
            </div>
            <span className="text-xs font-semibold text-slate-700 bg-slate-100 border border-slate-200/80 px-3 py-1 rounded-full shrink-0 tabular-nums">
              {forecasts.length} {forecasts.length === 1 ? 'product' : 'products'} monitored
            </span>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 border-b border-slate-200/80 text-slate-600">
                <tr>
                  <th className="py-3.5 px-5 sm:px-6 font-semibold">Product / SKU</th>
                  <th className="py-3.5 px-4 font-semibold">Stock</th>
                  <th className="py-3.5 px-4 font-semibold">Velocity</th>
                  <th className="py-3.5 px-4 font-semibold">Unit margin</th>
                  <th className="py-3.5 px-4 font-semibold">Forecast</th>
                  <th className="py-3.5 px-4 font-semibold">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-700">
                {forecasts.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="text-center py-12 px-6 text-sm text-slate-500 leading-relaxed">
                      No product data yet. Add products to activate predictive intelligence.
                    </td>
                  </tr>
                ) : (
                  forecasts.map(f => (
                    <tr key={f.product_id} className="hover:bg-slate-50/70 transition-colors">
                      <td className="py-4 px-5 sm:px-6 align-top">
                        <div className="font-semibold text-[#0F172A] text-sm font-khmer leading-relaxed">{f.name}</div>
                        <div className="text-xs text-slate-500 font-mono mt-0.5">{f.sku}</div>
                      </td>
                      <td className="py-4 px-4 align-top font-semibold text-[#0F172A] whitespace-nowrap">
                        {f.current_stock} units
                      </td>
                      <td className="py-4 px-4 align-top whitespace-nowrap">
                        <div className="font-semibold text-slate-800">{f.daily_velocity} / day</div>
                        <div className="text-xs text-slate-500 mt-0.5">{f.units_sold_30d} sold (30d)</div>
                      </td>
                      <td className="py-4 px-4 align-top min-w-[10rem]">
                        <div className={`font-semibold ${f.unit_margin_usd === null ? 'text-slate-600' : 'text-emerald-700'}`}>
                          {f.unit_margin_usd === null ? 'Unknown' : `$${f.unit_margin_usd.toFixed(2)}`}
                        </div>
                        <div className="text-xs text-slate-500 leading-relaxed mt-0.5">
                          Catalog cost estimate; legacy defaults may be unverified
                        </div>
                      </td>
                      <td className="py-4 px-4 align-top font-semibold whitespace-nowrap">
                        {f.days_until_stockout !== null && f.days_until_stockout <= 5.0 && f.current_stock > 0 ? (
                          <span className="text-amber-700 inline-flex items-center gap-1.5">
                            <AlertTriangle size={14} aria-hidden="true" /> {f.days_until_stockout} days left
                          </span>
                        ) : f.current_stock === 0 ? (
                          <span className="text-rose-700">0 days (Out of stock)</span>
                        ) : (
                          <span className="text-slate-600">{f.days_until_stockout === null ? 'No forecast' : `${f.days_until_stockout} days left`}</span>
                        )}
                      </td>
                      <td className="py-4 px-4 align-top whitespace-nowrap">
                        {f.stock_status === "CRITICAL_RESTOCK" ? (
                          <span className="inline-flex items-center bg-amber-50 text-amber-900 font-semibold px-2.5 py-1 rounded-full text-xs border border-amber-200">
                            Order +{f.recommended_reorder_qty} units
                          </span>
                        ) : f.stock_status === "OUT_OF_STOCK" ? (
                          <span className="inline-flex items-center bg-rose-50 text-rose-800 font-semibold px-2.5 py-1 rounded-full text-xs border border-rose-200">
                            Restock urgently
                          </span>
                        ) : f.stock_status === "LOW_STOCK" ? (
                          <span className="inline-flex items-center bg-amber-50 text-amber-800 font-semibold px-2.5 py-1 rounded-full text-xs border border-amber-200">
                            Low stock
                          </span>
                        ) : f.stock_status === "HEALTHY" ? (
                          <span className="inline-flex items-center bg-emerald-50 text-emerald-800 font-semibold px-2.5 py-1 rounded-full text-xs border border-emerald-200">
                            Healthy
                          </span>
                        ) : f.stock_status === "NO_SALES_HISTORY" ? (
                          <span className="inline-flex items-center bg-slate-100 text-slate-700 font-semibold px-2.5 py-1 rounded-full text-xs border border-slate-200">
                            No sales yet
                          </span>
                        ) : f.stock_status === "LOW_VELOCITY" ? (
                          <span className="inline-flex items-center bg-slate-100 text-slate-700 font-semibold px-2.5 py-1 rounded-full text-xs border border-slate-200">
                            Low velocity
                          </span>
                        ) : (
                          <span className="inline-flex items-center bg-slate-100 text-slate-700 font-semibold px-2.5 py-1 rounded-full text-xs border border-slate-200">
                            {f.stock_status}
                          </span>
                        )}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>

        {/* Right: Business Advisor Chat Console */}
        <section
          aria-labelledby="advisor-heading"
          className="xl:col-span-5 bg-white rounded-2xl border border-slate-200 flex flex-col h-[34rem] xl:h-[40rem] xl:sticky xl:top-20 shadow-2xs overflow-hidden min-w-0"
        >
          {/* Advisor Header */}
          <div className="p-4 sm:px-5 border-b border-slate-200 bg-slate-50/70 space-y-2 shrink-0">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-[#1B38A6] text-white flex items-center justify-center shadow-2xs shrink-0">
                <Sparkles size={16} aria-hidden="true" />
              </div>
              <div className="min-w-0">
                <h2 id="advisor-heading" className="text-sm font-bold text-[#0F172A]">Ask about your shop</h2>
                <p className="text-xs text-slate-600">Use recorded shop information</p>
              </div>
            </div>
            <p className="text-xs text-slate-500 leading-relaxed">
              Answers use recorded store data only and do not send buyer messages, place orders, or change stock.
            </p>
          </div>

          {/* Quick Questions Pills */}
          <div className="px-4 py-3 bg-white border-b border-slate-200/80 flex flex-wrap gap-2 shrink-0">
            <button
              type="button"
              disabled={sending}
              onClick={() => handleSendMessage("What items will run out of stock this week?")}
              className="min-h-11 sm:min-h-10 px-3 py-1.5 rounded-xl bg-slate-50 border border-slate-200 text-xs font-semibold text-slate-700 hover:border-[#1B38A6] hover:bg-blue-50/60 hover:text-[#1B38A6] disabled:opacity-50 transition-colors cursor-pointer"
            >
              Low stock check
            </button>
            <button
              type="button"
              disabled={sending}
              onClick={() => handleSendMessage("What is my gross profit margin and revenue?")}
              className="min-h-11 sm:min-h-10 px-3 py-1.5 rounded-xl bg-slate-50 border border-slate-200 text-xs font-semibold text-slate-700 hover:border-[#1B38A6] hover:bg-blue-50/60 hover:text-[#1B38A6] disabled:opacity-50 transition-colors cursor-pointer"
            >
              P&amp;L margin
            </button>
            <button
              type="button"
              disabled={sending}
              onClick={() => handleSendMessage("Why are customers dropping off before paying?")}
              className="min-h-11 sm:min-h-10 px-3 py-1.5 rounded-xl bg-slate-50 border border-slate-200 text-xs font-semibold text-slate-700 hover:border-[#1B38A6] hover:bg-blue-50/60 hover:text-[#1B38A6] disabled:opacity-50 transition-colors cursor-pointer"
            >
              Drop-off audit
            </button>
          </div>

          {/* Chat Messages Stream */}
          <div role="log" aria-live="polite" className="flex-1 overflow-y-auto p-4 sm:p-5 space-y-4 bg-slate-50/40">
            {chatMessages.map(msg => (
              <div
                key={msg.id}
                className={`flex flex-col ${msg.role === "user" ? "items-end" : "items-start"}`}
              >
                {msg.toolCalled && (
                  <div className="mb-1.5 inline-flex items-center gap-1.5 text-xs font-semibold text-[#1B38A6] bg-blue-50 border border-blue-200/70 px-2.5 py-0.5 rounded-lg">
                    <Sparkles size={11} aria-hidden="true" /> Executed tool: {msg.toolCalled}
                  </div>
                )}
                <div
                  className={`max-w-[90%] p-3.5 rounded-2xl text-sm leading-relaxed font-khmer whitespace-pre-wrap break-words ${
                    msg.role === "user"
                      ? "bg-[#1B38A6] text-white rounded-br-sm shadow-2xs"
                      : "bg-white text-slate-800 rounded-bl-sm border border-slate-200 shadow-2xs"
                  }`}
                >
                  {msg.content}
                </div>
              </div>
            ))}
            {sending && (
              <div role="status" className="flex items-center gap-2 text-xs text-slate-600 font-medium p-2">
                <RefreshCw size={13} className="animate-spin text-[#1B38A6]" aria-hidden="true" />
                <span>Reviewing recorded store data...</span>
              </div>
            )}
            <div ref={chatBottomRef} />
          </div>

          {/* Input Box */}
          <div className="p-3.5 sm:p-4 border-t border-slate-200 bg-white shrink-0">
            <form
              onSubmit={(e) => {
                e.preventDefault();
                handleSendMessage();
              }}
              className="flex items-center gap-2.5"
            >
              <input
                type="text"
                aria-label="Ask about your shop"
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                placeholder="Ask about stock, margins, or orders (Khmer / English)..."
                className="flex-1 min-w-0 min-h-11 h-11 text-sm border border-slate-300 rounded-xl px-3.5 py-2 focus:outline-none focus:border-[#1B38A6] focus:ring-2 focus:ring-[#1B38A6]/15 text-slate-900 font-khmer leading-relaxed placeholder:text-slate-500"
              />
              <Button
                type="submit"
                disabled={!inputMessage.trim() || sending}
                aria-label="Send question"
                variant="primary"
                className="min-h-11 h-11 px-4 rounded-xl shrink-0 gap-2"
              >
                <Send size={15} aria-hidden="true" />
                <span>Send</span>
              </Button>
            </form>
          </div>
        </section>
      </div>
    </div>
  );
}
