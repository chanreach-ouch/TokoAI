"use client";

import { useRef, useState } from "react";
import type { Product, ProductVariant } from "@/lib/types";
import { Button, Input } from "@/components/ui/design-system";
import api from "@/lib/api";
import { apiErrorMessage } from "@/lib/errors";

export function ProductEditor({ product, onSaved }: { product: Product; onSaved: () => void }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [editing, setEditing] = useState(false);
  return <>
    <button type="button" aria-label={`Edit ${product.name}`} onClick={() => { setEditing(true); dialog.current?.showModal(); }} className="mx-3 mb-3 min-h-11 rounded-xl border border-slate-200 px-3 text-sm font-semibold text-slate-700 hover:bg-slate-50">Edit product</button>
    <dialog ref={dialog} aria-label={`Edit ${product.name}`} className="m-auto max-h-[85dvh] w-[calc(100%-2rem)] max-w-2xl overflow-y-auto rounded-2xl border border-slate-200 bg-white p-5 text-slate-900 backdrop:bg-slate-900/40" onCancel={event => { if (dialog.current?.querySelector('form')?.getAttribute('aria-busy') === 'true') event.preventDefault(); }} onClose={() => setEditing(false)}>
      {editing && <EditorForm product={product} close={() => dialog.current?.close()} onSaved={onSaved}/>}
    </dialog>
  </>;
}

function EditorForm({ product, close, onSaved }: { product: Product; close: () => void; onSaved: () => void }) {
  const [snapshot] = useState(product);
  const [name, setName] = useState(product.name);
  const [price, setPrice] = useState(String(product.price));
  const [floor, setFloor] = useState(String(product.min_negotiation_price ?? product.price));
  const [stock, setStock] = useState(String(product.stock));
  const [variants, setVariants] = useState<ProductVariant[]>((product.variants ?? []).map(v => ({ ...v })));
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const originalCount = snapshot.variants?.length ?? 0;
  const total = variants.reduce((sum, row) => sum + row.stock, 0);
  const change = (index: number, patch: Partial<ProductVariant>) => setVariants(previous => previous.map((row, i) => i === index ? { ...row, ...patch } : row));
  const save = async (event: React.FormEvent) => {
    event.preventDefault(); if (busy) return;
    if (!/^\d+(\.\d{1,2})?$/.test(price) || !/^\d+(\.\d{1,2})?$/.test(floor) || Number(price) <= 0 || Number(floor) > Number(price)) { setError("Enter a positive USD price and a minimum price no higher than the retail price."); return; }
    const reviewedStock = variants.length ? total : Number(stock);
    if (!Number.isSafeInteger(reviewedStock) || reviewedStock < 0 || reviewedStock > 2147483647 || variants.some(v => !Number.isInteger(v.stock) || v.stock < 0)) { setError("Stock must be a whole nonnegative number. Review each variant."); return; }
    setBusy(true); setError("");
    try {
      await api.patch(`/products/${snapshot.id}`, { name: name.trim(), price: Number(price), min_negotiation_price: Number(floor), stock: reviewedStock, expected_stock: snapshot.stock, ...(variants.length ? { variants } : {}) });
      onSaved(); close();
    } catch (cause) { setError(apiErrorMessage(cause, "Product was not saved. If inventory changed, close this form, refresh and try again.")); }
    finally { setBusy(false); }
  };
  return <form onSubmit={save} aria-busy={busy} className="space-y-5">
    <div><h2 className="text-xl font-semibold">Edit product</h2><p className="mt-2 text-sm leading-relaxed text-slate-600">Update reviewed prices and exact stock. Existing variant identities stay unchanged so order reservations remain traceable.</p></div>
    <label className="block space-y-1 text-sm font-medium">Product name<Input aria-label="Edit product name" required maxLength={200} value={name} onChange={e => setName(e.target.value)}/></label>
    <div className="grid gap-4 sm:grid-cols-2"><label className="space-y-1 text-sm font-medium">Price USD<Input aria-label="Edit price USD" required inputMode="decimal" value={price} onChange={e => setPrice(e.target.value)}/></label><label className="space-y-1 text-sm font-medium">Minimum price USD<Input aria-label="Edit minimum price USD" required inputMode="decimal" value={floor} onChange={e => setFloor(e.target.value)}/></label></div>
    {!variants.length && <label className="block space-y-1 text-sm font-medium">Available stock<Input aria-label="Edit available stock" type="number" min={0} max={2147483647} step={1} required value={stock} onChange={e => setStock(e.target.value)}/></label>}
    <section aria-label="Variant inventory" className="space-y-3"><div className="flex flex-wrap items-center justify-between gap-3"><h3 className="font-semibold">Variants</h3><Button type="button" variant="outline" disabled={busy || variants.length >= 200 || (!variants.length && snapshot.stock !== 0)} onClick={() => setVariants(v => [...v, { size: "", color: "", sku: "", stock: 0 }])}>Add variant</Button></div>
      {!variants.length && <p className="text-sm text-slate-600">No variants. To introduce variants, first review existing reservations with staff and set total stock to zero in a confirmed save.</p>}
      {variants.map((row, index) => <div key={index} className="space-y-3 border-t border-slate-200 pt-3">{index < originalCount ? <p className="text-sm font-medium">{row.sku || [row.size, row.color].filter(Boolean).join(" / ") || `Variant ${index + 1}`}</p> : <div className="grid gap-3 sm:grid-cols-3">{(["size", "color", "sku"] as const).map(field => <label key={field} className="text-sm capitalize">{field}<Input aria-label={`New variant ${index + 1} ${field}`} maxLength={64} value={row[field] ?? ""} onChange={e => change(index, { [field]: e.target.value })}/></label>)}</div>}<label className="block space-y-1 text-sm font-medium">Stock<Input aria-label={`Stock for variant ${index + 1}`} type="number" min={0} max={2147483647} step={1} required value={Number.isNaN(row.stock) ? "" : row.stock} onChange={e => change(index, { stock: e.target.value === "" ? NaN : Number(e.target.value) })}/></label></div>)}
      {variants.length > 0 && <p className="text-sm font-semibold tabular-nums">Total available stock: {Number.isFinite(total) ? total : "Review counts"}</p>}
    </section>
    {error && <p role="alert" className="text-sm leading-relaxed text-rose-700">{error}</p>}
    <div className="flex flex-wrap justify-end gap-3 border-t border-slate-200 pt-4"><Button type="button" variant="outline" disabled={busy} onClick={close}>Cancel</Button><Button type="submit" disabled={busy}>{busy ? "Saving…" : "Save product"}</Button></div>
  </form>;
}
