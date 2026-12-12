"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { Bot, Send, RotateCcw, ArrowRight, LoaderCircle } from "lucide-react";
import api from "@/lib/api";
import { apiErrorMessage } from "@/lib/errors";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/ui/design-system";

type Turn = { role: "user" | "assistant"; text: string; latencyMs?: number };

export function AssistantPreview() {
  const { token } = useAuth();
  return <PreviewSession key={token} />;
}

function PreviewSession() {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const controller = useRef<AbortController | null>(null);
  const generation = useRef(0);
  const bottom = useRef<HTMLDivElement>(null);
  useEffect(() => () => { generation.current++; controller.current?.abort(); }, []);
  useEffect(() => { bottom.current?.scrollIntoView({ block: "nearest" }); }, [turns, busy]);

  const clear = () => {
    generation.current++; controller.current?.abort(); setTurns([]); setInput(""); setError(""); setBusy(false);
  };
  const send = async (question = input) => {
    const text = question.trim();
    if (!text || text.length > 1000 || busy) return;
    const request = ++generation.current;
    const abort = new AbortController(); controller.current = abort;
    let remaining = 16000;
    const history = turns.slice(-24).reverse().map(turn => {
      const value = { role: turn.role, text: turn.text.slice(0, Math.min(1000, remaining)) };
      remaining -= value.text.length; return value;
    }).filter(turn => turn.text).reverse();
    setTurns(previous => [...previous, { role: "user", text }]);
    setInput(""); setError(""); setBusy(true);
    const started = performance.now();
    try {
      const response = await api.post("/seller/settings/simulate", { message: text, history }, { signal: abort.signal });
      if (request !== generation.current || abort.signal.aborted) return;
      if (response.data?.mode !== "deterministic_preview" || response.data?.live_model_used !== false || typeof response.data?.reply !== "string" || !response.data.reply.trim()) {
        throw new Error("A valid preview was not returned. Try again.");
      }
      setTurns(previous => [...previous, { role: "assistant", text: response.data.reply, latencyMs: Math.round(performance.now() - started) }]);
    } catch (cause) {
      if (request === generation.current && !abort.signal.aborted) {
        setError(apiErrorMessage(cause, "Preview unavailable. Check your saved settings and try again.")); setInput(text);
        setTurns(previous => previous.slice(0, -1));
      }
    } finally { if (request === generation.current) setBusy(false); }
  };

  const examples = [
    ["Find a product", "What products do you have?"],
    ["Ask about the price", "តម្លៃប៉ុន្មាន?"],
    ["Check a size", "size L?"],
    ["Delivery information", "delivery fee?"],
    ["Ask for a person", "human please"],
  ];
  return (
    <div className="min-w-0 space-y-6 pb-6">
      <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-200 pb-5">
        <div className="min-w-0 max-w-2xl">
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">AI conversation preview</h1>
          <p className="mt-2 text-sm leading-relaxed text-slate-600">See how your assistant helps a customer choose. Try a product, set a budget, then ask about another color or size.</p>
        </div>
        <Link href="/dashboard/settings" className="inline-flex min-h-11 items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 text-sm font-semibold text-slate-700 hover:bg-slate-50">Assistant settings <ArrowRight size={16}/></Link>
      </div>
      <div className="grid min-w-0 gap-6 lg:grid-cols-[minmax(0,1fr)_280px]">
        <section aria-label="Assistant conversation preview" className="flex h-[620px] min-w-0 flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white">
          <div className="flex items-center justify-between gap-3 border-b border-slate-200 px-4 py-3">
            <div className="flex min-w-0 items-center gap-3"><Bot size={22} className="shrink-0 text-primary"/><div className="min-w-0"><h2 className="text-sm font-semibold text-slate-900">Your catalog, your preferences</h2><p className="text-xs text-slate-600">Read-only preview · no live model</p></div></div>
            <Button variant="ghost" onClick={clear} aria-label="Clear preview conversation" className="shrink-0 px-3"><RotateCcw size={16}/><span className="hidden sm:inline">Clear</span></Button>
          </div>
          <div className="min-h-0 flex-1 overflow-y-auto p-4 sm:p-5" role="log" aria-label="Preview messages" aria-busy={busy}>
            {turns.length === 0 && <div className="mx-auto max-w-md py-8"><h3 className="text-lg font-semibold text-slate-900">Start with a product from your shop</h3><p className="mt-3 text-sm leading-relaxed text-slate-600">Use a product name or SKU for a precise match. Then try “price?” or “size L?” to test a follow-up.</p><Link href="/dashboard/knowledge-base" className="mt-4 inline-flex min-h-11 items-center text-sm font-semibold text-primary underline underline-offset-4">Review your products</Link></div>}
            <div className="space-y-4">{turns.map((turn, index) => <div key={index} className={`flex min-w-0 ${turn.role === "user" ? "justify-end" : "justify-start"}`}><div className={`max-w-[92%] min-w-0 rounded-2xl px-4 py-3 sm:max-w-[85%] ${turn.role === "user" ? "bg-primary text-primary-foreground" : "bg-slate-50 text-slate-800"}`}><p className="mb-1 text-xs font-semibold">{turn.role === "user" ? "Customer" : "Assistant preview"}</p><p className="whitespace-pre-wrap break-words font-khmer text-sm leading-relaxed">{turn.text}</p>{turn.latencyMs !== undefined && <p className="mt-2 text-xs tabular-nums opacity-80">{turn.latencyMs} ms · local preview response</p>}</div></div>)}</div>
            {busy && <p role="status" className="mt-4 flex items-center gap-2 text-sm text-slate-600"><LoaderCircle size={16} className="animate-spin"/>Checking your catalog…</p>}
            <div ref={bottom}/>
          </div>
          {error && <p role="alert" className="mx-4 mb-3 text-sm leading-relaxed text-rose-700">{error}</p>}
          <form className="flex min-w-0 gap-2 border-t border-slate-200 p-3" onSubmit={event => { event.preventDefault(); void send(); }}>
            <input aria-label="Preview question" maxLength={1000} value={input} onChange={event => setInput(event.target.value)} placeholder="Ask about your products" className="min-w-0 flex-1 rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 font-khmer text-sm leading-relaxed placeholder:text-slate-500"/>
            <Button type="submit" aria-label="Send question" disabled={busy || !input.trim()} className="shrink-0 self-end px-3 sm:px-4"><Send size={16}/><span>Send</span></Button>
          </form>
        </section>
        <aside className="min-w-0 space-y-6">
          <section><h2 className="text-sm font-semibold text-slate-900">Try a conversation</h2><p className="mt-2 text-sm leading-relaxed text-slate-600">Use a product first so follow-ups have something to refer to.</p><div className="mt-3 divide-y divide-slate-200">{examples.map(([label, question]) => <button key={label} onClick={() => void send(question)} disabled={busy} className="flex min-h-11 w-full items-center justify-between gap-3 py-3 text-left text-sm font-medium text-slate-700 hover:text-primary disabled:opacity-50">{label}<ArrowRight size={15} className="shrink-0"/></button>)}</div></section>
          <section className="border-t border-slate-200 pt-5"><h2 className="text-sm font-semibold text-slate-900">What this preview checks</h2><ul className="mt-3 space-y-3 text-sm leading-relaxed text-slate-600"><li>Saved language, greeting and catalog facts.</li><li>Product references, budget and variant follow-ups.</li><li>Missing details and when to ask staff.</li></ul><p className="mt-4 text-sm leading-relaxed text-slate-600">This deterministic preview uses your catalog without Gemini. It retains up to24 recent turns here, including customer messages and replies. It does not send messages, place orders or confirm payment.</p><p className="mt-3 text-sm leading-relaxed text-slate-600">Simulated model tests use fixed responses. Live AI quality needs a separate, approved evaluation; this screen never makes a paid request.</p></section>
        </aside>
      </div>
    </div>
  );
}
