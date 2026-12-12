export function reviewedProductDraft(draft: { name?: string; price?: number | null; stock?: number | null }) {
  return !!draft.name?.trim() && typeof draft.price === 'number' && Number.isFinite(draft.price)
    && draft.price > 0 && Math.abs(draft.price * 100 - Math.round(draft.price * 100)) < 1e-7
    && typeof draft.stock === 'number' && Number.isInteger(draft.stock) && draft.stock >= 0;
}

export function manualCatalogDraft(fields: { name: string; price: string; stock: string; floor: string; cost: string; variants: string }) {
  const price = fields.price.trim() ? Number(fields.price) : NaN;
  const stock = fields.stock.trim() ? Number(fields.stock) : NaN;
  if (!reviewedProductDraft({ name: fields.name, price, stock })) throw new Error('Enter a name, positive two-decimal USD price and whole available stock.');
  const floor = fields.floor.trim() ? Number(fields.floor) : price;
  const cost = fields.cost.trim() ? Number(fields.cost) : undefined;
  const validMoney = (value: number) => Number.isFinite(value) && value >= 0 && Math.abs(value * 100 - Math.round(value * 100)) < 1e-7;
  if (!validMoney(floor) || floor > price || (cost !== undefined && !validMoney(cost))) throw new Error('Review the entered cost and bargaining floor.');
  const variants = fields.variants.trim() ? fields.variants.split(',').map(item => {
    const parts = item.split(':').map(value => value.trim());
    if (parts.length !== 2 || !parts[0] || !/^\d+$/.test(parts[1])) throw new Error('Each variant needs a size and whole nonnegative stock.');
    return { size: parts[0], stock: Number(parts[1]) };
  }) : [];
  if (new Set(variants.map(v => v.size.toLowerCase())).size !== variants.length || (variants.length && variants.reduce((sum, v) => sum + v.stock, 0) !== stock)) throw new Error('Review unique variant sizes and match their total to available stock.');
  return { price, stock, min_negotiation_price: floor, cost_price_usd: cost, variants };
}

export function stockAdjustment(product: { stock: number }, delta: number) {
  return { stock: Math.max(0, product.stock + delta), expected_stock: product.stock };
}
