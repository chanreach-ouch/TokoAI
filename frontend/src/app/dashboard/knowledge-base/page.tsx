"use client";
import type { Product, FAQ } from "@/lib/types";
import { reviewedProductDraft, manualCatalogDraft, stockAdjustment } from "@/lib/product-draft";
import { useMerchantQuery } from "@/lib/merchant-query";
import { MerchantState } from "@/components/MerchantState";
import { apiErrorMessage } from "@/lib/errors";
import ProductImage from "@/components/ProductImage";
import { ProductEditor } from "@/components/ProductEditor";

import { useState, useRef, useEffect, useMemo } from "react";
import { createPortal } from "react-dom";
import { UploadCloud, Trash2, Bot, Plus, Sparkles, HelpCircle, Search, X, Package } from "lucide-react";
import { Button, Input, Card, Modal } from "@/components/ui/design-system";
import api from "@/lib/api";
import { useToast } from "@/context/ToastContext";

const CATALOG_PAGE_SIZE = 24;

export default function KnowledgeBasePage() {
  const [activeTab, setActiveTab] = useState<'products' | 'faqs'>('products');
  const [searchQuery, setSearchQuery] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [catalogPage, setCatalogPage] = useState(0);

  useEffect(() => {
    const trimmed = searchQuery.trim();
    const delayMs = trimmed === "" ? 0 : 150;
    const timer = window.setTimeout(() => {
      setDebouncedSearch(trimmed);
    }, delayMs);
    return () => window.clearTimeout(timer);
  }, [searchQuery]);

  const catalogPath = useMemo(() => {
    const params = new URLSearchParams({
      limit: String(CATALOG_PAGE_SIZE),
      offset: String(catalogPage * CATALOG_PAGE_SIZE),
    });
    if (debouncedSearch) params.set("q", debouncedSearch);
    return `/products?${params.toString()}`;
  }, [catalogPage, debouncedSearch]);

  const productQuery = useMerchantQuery<Product[]>(catalogPath, true, true);
  const faqQuery = useMerchantQuery<FAQ[]>('/seller/faqs', true);
  const products = useMemo(() => productQuery.data ?? [], [productQuery.data]);
  const faqs = faqQuery.data ?? [];
  const fetchProducts = productQuery.refresh, fetchFaqs = faqQuery.refresh;
  
  // Vision Upload state
  const [isUploading, setIsUploading] = useState(false);
  const [draftProduct, setDraftProduct] = useState<Partial<Product> | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Manual Add Product Modal state
  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [manualName, setManualName] = useState("");
  const [manualNameKh, setManualNameKh] = useState("");
  const [manualPrice, setManualPrice] = useState("");
  const [manualMinBargain, setManualMinBargain] = useState("");
  const [manualCostPrice, setManualCostPrice] = useState("");
  const [manualStock, setManualStock] = useState("0");
  const [manualCategory, setManualCategory] = useState("");
  const [manualSku, setManualSku] = useState("");
  const [manualDesc, setManualDesc] = useState("");
  const [manualVariants, setManualVariants] = useState("");
  const stockRequests = useRef(new Set<string>());
  const [isSavingManual, setIsSavingManual] = useState(false);

  // FAQ Form state
  const [newQuestion, setNewQuestion] = useState("");
  const [newAnswer, setNewAnswer] = useState("");
  const toast = useToast();

  useEffect(() => {
    if (!isAddModalOpen) return;
    const previous = document.activeElement as HTMLElement | null;
    const dialog = document.querySelector<HTMLElement>('[aria-labelledby="manual-product-heading"]');
    const controls = () => Array.from(dialog?.querySelectorAll<HTMLElement>('button, input, [tabindex="0"]') || []).filter(el => !el.hasAttribute('disabled'));
    controls().find(el => el.tagName === 'INPUT')?.focus();
    const key = (event: KeyboardEvent) => {
      if (event.key === 'Escape') setIsAddModalOpen(false);
      if (event.key === 'Tab') {
        const items = controls(), first = items[0], last = items.at(-1);
        if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last?.focus(); }
        else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first?.focus(); }
      }
    };
    document.addEventListener('keydown', key);
    return () => { document.removeEventListener('keydown', key); previous?.focus(); };
  }, [isAddModalOpen]);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setIsUploading(true);
    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await api.post("/products/extract-vision", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setDraftProduct({ ...res.data, stock: 0 });
      toast.success("Image draft ready. Review visible details and enter price and stock.");
    } catch (cause: unknown) {
      toast.error(apiErrorMessage(cause, "Image extraction is unavailable. You can enter product details manually."));
    } finally {
      setIsUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleSaveProduct = async () => {
    if (!draftProduct) return;
    if (!reviewedProductDraft(draftProduct)) {
      toast.warning("Enter a product name, positive USD price and whole available stock before saving.");
      return;
    }
    try {
      await api.post("/products", draftProduct);
      setDraftProduct(null);
      fetchProducts();
      toast.success(`"${draftProduct.name}" saved to your catalog.`);
    } catch (e)  {
      console.error(e);
      toast.error("Failed to save product to database.");
    }
  };

  const handleCreateManualProduct = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!manualName.trim() || !manualPrice) {
      toast.warning("Please provide product name and price");
      return;
    }

    setIsSavingManual(true);
    try {
      const reviewed = manualCatalogDraft({ name: manualName, price: manualPrice, stock: manualStock, floor: manualMinBargain, cost: manualCostPrice, variants: manualVariants });

      await api.post("/products", {
        name: manualName,
        name_kh: manualNameKh || undefined,
        category: manualCategory,
        ...reviewed,
        reorder_threshold: 10,
        sku: manualSku || undefined,
        description: manualDesc || undefined,
      });
      toast.success(`"${manualName}" saved to your catalog.`);
      setIsAddModalOpen(false);
      
      setManualName("");
      setManualNameKh("");
      setManualPrice("");
      setManualMinBargain("");
      setManualCostPrice("");
      setManualStock("0");
      setManualVariants("");
      setManualSku("");
      setManualDesc("");
      fetchProducts();
    } catch (cause: unknown) {
      toast.error(apiErrorMessage(cause, cause instanceof Error ? cause.message : "Failed to create product"));
    } finally {
      setIsSavingManual(false);
    }
  };

  const handleAdjustStock = async (product: Product, delta: number) => {
    if (stockRequests.current.has(product.id)) return;
    stockRequests.current.add(product.id);
    const adjustment = stockAdjustment(product, delta);
    try {
      await api.patch(`/products/${product.id}`, adjustment);
      fetchProducts();
      toast.info(`Stock updated: ${product.name} (${adjustment.stock} units remaining)`);
    } catch (cause: unknown) {
      toast.error(apiErrorMessage(cause, "Stock was not saved. Refresh and review each variant count."));
      fetchProducts();
    } finally { stockRequests.current.delete(product.id); }
  };

  const handleDeleteProduct = async (productId: string, productName: string) => {
    if (!window.confirm(`Remove "${productName}" from the catalog?`)) return;
    try {
      await api.delete(`/products/${productId}`);
      if (visibleProducts.length <= 1 && catalogPage > 0) {
        setCatalogPage(prev => Math.max(0, prev - 1));
      } else {
        fetchProducts();
      }
      toast.info(`"${productName}" removed from store catalog.`);
    } catch  {
      toast.error("Failed to delete product");
    }
  };

  const handleAddFaq = async () => {
    if (!newQuestion.trim() || !newAnswer.trim()) {
      toast.warning("Please provide both rule question and answer");
      return;
    }
    try {
      await api.post('/seller/faqs', { question: newQuestion, answer: newAnswer });
      setNewQuestion("");
      setNewAnswer("");
      fetchFaqs();
      toast.success("Saved answer added. Exact matching questions can use it.");
    } catch (e) {
      console.error(e);
      toast.error("Failed to save conversational rule.");
    }
  };

  const handleDeleteFaq = async (id: string) => {
    try {
      await api.delete(`/seller/faqs/${id}`);
      fetchFaqs();
      toast.info("Rule removed from AI Knowledge Base.");
    } catch (e) {
      console.error(e); 
      toast.error("Failed to delete rule.");
    }
  };

  const isServerPaginated = productQuery.totalCount !== null;
  const clientFilteredProducts = useMemo(() => {
    if (isServerPaginated) return products;
    const lowered = searchQuery.toLowerCase();
    return products.filter(p =>
      p.name.toLowerCase().includes(lowered) ||
      (p.name_kh && p.name_kh.includes(searchQuery)) ||
      (p.sku && p.sku.toLowerCase().includes(lowered)) ||
      (p.category && p.category.toLowerCase().includes(lowered))
    );
  }, [isServerPaginated, products, searchQuery]);

  const totalMatching = isServerPaginated ? (productQuery.totalCount ?? products.length) : clientFilteredProducts.length;
  const pageCount = Math.max(1, Math.ceil(totalMatching / CATALOG_PAGE_SIZE));
  const page = Math.min(catalogPage, pageCount - 1);
  const visibleProducts = isServerPaginated
    ? products
    : clientFilteredProducts.slice(page * CATALOG_PAGE_SIZE, (page + 1) * CATALOG_PAGE_SIZE);

  const productPager = (
    totalMatching > CATALOG_PAGE_SIZE && (
      <nav aria-label="Product pages" className="mt-6 flex flex-wrap items-center justify-between gap-3 border-t border-slate-200 pt-4 text-sm text-slate-600">
        <p>
          Showing {page * CATALOG_PAGE_SIZE + 1}–{Math.min((page + 1) * CATALOG_PAGE_SIZE, totalMatching)} of {totalMatching} products
          {productQuery.loading && <span className="ml-2 text-xs text-slate-400">Updating...</span>}
        </p>
        <div className="flex items-center gap-3">
          <Button variant="secondary" disabled={page === 0 || productQuery.loading} onClick={() => setCatalogPage(page - 1)}>Previous</Button>
          <span>Page {page + 1} of {pageCount}</span>
          <Button variant="secondary" disabled={page + 1 >= pageCount || productQuery.loading} onClick={() => setCatalogPage(page + 1)}>Next</Button>
        </div>
      </nav>
    )
  );

  const filteredFaqs = faqs.filter(f => 
    f.question.toLowerCase().includes(searchQuery.toLowerCase()) ||
    f.answer.toLowerCase().includes(searchQuery.toLowerCase())
  );

  if (activeTab === 'products' && (productQuery.error || !productQuery.data)) return <MerchantState {...productQuery}/>;
  if (activeTab === 'faqs' && !faqQuery.data) return <MerchantState {...faqQuery}/>;

  return (
    <div className="space-y-6 animate-in fade-in duration-300 pb-12">
      
      {/* Header with Title and Mode Switcher */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl md:text-2xl font-black text-[#0F172A] tracking-tight flex items-center gap-2">
            Products &amp; saved answers
          </h1>
          <p className="text-xs text-slate-500 font-medium">
            Manage product catalog, bargaining price floors, stock levels, and custom conversational rules.
          </p>
        </div>

        <div className="flex items-center gap-2">
          {activeTab === 'products' && (
            <Button 
              variant="brand" 
              onClick={() => setIsAddModalOpen(true)}
              className="text-xs font-bold gap-1.5 h-9 rounded-xl"
            >
              <Plus size={14} /> Add Product Manually
            </Button>
          )}
        </div>
      </div>

      {/* Tabs */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 pb-3">
        <div className="flex min-w-0 flex-wrap gap-2">
          <button
            onClick={() => setActiveTab('products')}
            className={`px-4 py-2 text-xs font-bold rounded-t-xl transition-all flex items-center gap-2 border-b-2 ${
              activeTab === 'products'
                ? 'border-[#1B38A6] text-[#1B38A6] bg-white'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <Package size={14} />
            <span>Product Catalog ({totalMatching})</span>
          </button>

          <button
            onClick={() => setActiveTab('faqs')}
            className={`px-4 py-2 text-xs font-bold rounded-t-xl transition-all flex items-center gap-2 border-b-2 ${
              activeTab === 'faqs'
                ? 'border-[#1B38A6] text-[#1B38A6] bg-white'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            <HelpCircle size={14} />
            <span>Store Rules &amp; FAQs ({faqs.length})</span>
          </button>
        </div>

        <div className="relative w-full sm:w-64">
          <Search className="absolute left-3 top-2 h-3.5 w-3.5 text-slate-400" />
          <Input 
            placeholder={activeTab === 'products' ? "Search SKU or name..." : "Search QA rules..."}
            value={searchQuery}
            onChange={(e) => { setSearchQuery(e.target.value); setCatalogPage(0); }}
            className="pl-9 h-8 text-xs bg-white border-slate-200 rounded-xl"
          />
        </div>
      </div>

      {activeTab === 'products' && (
        <div className="space-y-6">
          
          {/* Multimodal Vision Intake Dropzone */}
          <div 
            onClick={() => fileInputRef.current?.click()}
            className="p-6 md:p-7 bg-white border border-slate-200 hover:border-[#1B38A6]/80 transition-all rounded-3xl shadow-sm hover:shadow-md cursor-pointer group"
          >
            <input type="file" className="hidden" ref={fileInputRef} onChange={handleFileUpload} accept="image/*" />
            <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-5">
              
              <div className="flex items-start gap-4">
                <div className="w-13 h-13 rounded-2xl bg-blue-50 border border-blue-200/80 flex items-center justify-center text-[#1B38A6] shrink-0 shadow-xs group-hover:scale-105 transition-transform">
                  {isUploading ? (
                    <Bot size={24} className="animate-pulse" />
                  ) : (
                    <Sparkles size={24} />
                  )}
                </div>
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <h3 className="text-sm md:text-base font-extrabold text-[#0F172A]">
                      {isUploading ? "Preparing image draft..." : "Image draft and merchant review"}
                    </h3>
                    <span className="text-[10px] font-bold bg-teal-50 text-[#00938C] px-2 py-0.5 rounded-full border border-teal-200">
                      Review required
                    </span>
                  </div>
                  <p className="text-xs text-slate-500 max-w-xl leading-relaxed">
                    Create an unverified image draft, then review details and enter USD prices and available stock. An image does not establish prices, materials or delivery terms.
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-2 w-full md:w-auto shrink-0">
                <button className="h-9 px-4 rounded-xl bg-[#1B38A6] hover:bg-[#142C85] text-white text-xs font-bold transition-all flex items-center justify-center gap-1.5 w-full md:w-auto shadow-sm">
                  <UploadCloud size={14} /> Upload Image
                </button>
              </div>

            </div>
          </div>

          {/* Product Grid */}
          {productPager}
          {totalMatching === 0 ? (
            <div className="p-12 text-center text-xs text-slate-400 bg-white rounded-3xl border border-slate-200 space-y-2">
              <Package size={32} className="mx-auto text-slate-300" />
              <p className="font-bold text-sm text-[#0F172A]">
                {debouncedSearch ? "No Matching Products" : "No Products in Catalog"}
              </p>
              <p className="text-slate-400 max-w-sm mx-auto">
                {debouncedSearch
                  ? `No catalog products matched "${debouncedSearch}". Try a different name, Khmer title, SKU, or category.`
                  : "Add your first product manually or upload a product photo to train your AI sales bot."}
              </p>
              <div className="pt-2">
                {debouncedSearch ? (
                  <Button variant="secondary" className="text-xs font-bold" onClick={() => { setSearchQuery(""); setCatalogPage(0); }}>
                    Clear Search
                  </Button>
                ) : (
                  <Button variant="brand" className="text-xs font-bold" onClick={() => setIsAddModalOpen(true)}>
                    Add First Product
                  </Button>
                )}
              </div>
            </div>
          ) : (
            <div className="grid gap-4 grid-cols-2 sm:grid-cols-3 lg:grid-cols-4">
              {visibleProducts.map(p => (
                <Card key={p.id} className="relative overflow-hidden group border border-slate-200 bg-white hover:border-slate-300 hover:shadow-sm transition-all rounded-2xl flex flex-col justify-between">
                  {p.stock === 0 ? (
                    <div className="absolute top-2 left-2 z-10">
                      <span className="px-2 py-0.5 rounded-md text-[9px] font-extrabold bg-rose-500 text-white shadow-xs">
                        Out of Stock
                      </span>
                    </div>
                  ) : p.stock <= 5 ? (
                    <div className="absolute top-2 left-2 z-10">
                      <span className="px-2 py-0.5 rounded-md text-[9px] font-extrabold bg-amber-500 text-white shadow-xs">
                        Low stock
                      </span>
                    </div>
                  ) : null}

                  <div>
                    <div className="h-28 bg-slate-50 flex items-center justify-center overflow-hidden border-b border-slate-100 relative">
                      {p.image_url ? (
                        <ProductImage
                          src={p.image_url}
                          alt={p.name} 
                          className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" 
                        />
                      ) : (
                        <Package size={28} strokeWidth={1.5} className="text-slate-400" aria-hidden="true"/>
                      )}
                      
                      <button
                        onClick={() => handleDeleteProduct(p.id, p.name)}
                        className="absolute top-2 right-2 min-h-11 min-w-11 inline-flex items-center justify-center rounded-lg bg-white/90 text-slate-400 hover:text-rose-600 hover:bg-white shadow-xs opacity-100 sm:opacity-0 sm:group-hover:opacity-100 focus-visible:opacity-100 transition-opacity"
                        title="Delete Product"
                      >
                        <Trash2 size={13} />
                      </button>
                    </div>

                    <div className="p-3.5 space-y-1">
                      <p className="text-sm font-semibold text-[#0F172A] truncate font-khmer leading-relaxed" title={p.name}>
                        {p.name_kh || p.name}
                      </p>
                      {p.sku && <p className="text-[10px] font-mono text-slate-400">{p.sku}</p>}
                      <div className="flex items-baseline gap-1 pt-1">
                        <span className="text-xs font-black text-[#1B38A6] tabular-nums">${Number(p.price).toFixed(2)}</span>
                        <span className="text-[9px] text-slate-400">USD</span>
                      </div>

                      {/* Cultural Bargaining Floor & COGS attribution */}
                      <div className="flex items-center justify-between text-[10px] pt-1">
                        <span className="text-amber-700 font-bold bg-amber-50 px-1.5 py-0.2 rounded-sm border border-amber-200">
                          Floor: ${Number(p.min_negotiation_price || p.price).toFixed(2)}
                        </span>
                        {(p.cost_price_usd ?? 0) > 0 && (
                          <span className="text-slate-400 font-medium">
                            COGS: ${Number(p.cost_price_usd).toFixed(2)}
                          </span>
                        )}
                      </div>

                      {/* Product Variant Pills */}
                      {p.variants && Array.isArray(p.variants) && p.variants.length > 0 && (
                        <div className="flex flex-wrap gap-1 pt-2">
                          {p.variants.map((v, idx: number) => {
                            const isOutOfStock = (v.stock ?? 0) <= 0;
                            const label = v.size ? (v.color ? `${v.size}/${v.color}` : v.size) : (v.color || `V${idx + 1}`);
                            return (
                              <span 
                                key={idx}
                                className={`text-[9px] px-1.5 py-0.5 rounded font-mono font-medium border ${
                                  isOutOfStock 
                                    ? 'bg-rose-50 text-rose-500 border-rose-200 line-through' 
                                    : 'bg-slate-50 text-slate-700 border-slate-200'
                                }`}
                                title={`${label}: ${isOutOfStock ? 'Sold Out' : `${v.stock} in stock`}`}
                              >
                                {label}: {isOutOfStock ? '0' : v.stock}
                              </span>
                            );
                          })}
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Inline Stock Quick-Controls */}
                  <div className="px-3.5 pb-3 pt-1 border-t border-[#F5F2ED] flex flex-wrap items-center justify-between gap-2 text-xs">
                    <span className="text-[11px] font-medium text-slate-500">
                      Stock: <span className="font-bold text-[#0F172A] tabular-nums">{p.stock}</span>
                    </span>
                    <div className="flex items-center gap-1">
                      <button 
                        onClick={() => handleAdjustStock(p, -1)}
                        className="w-11 h-11 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700 font-bold flex items-center justify-center transition-colors disabled:opacity-50 focus-visible:ring-2 focus-visible:ring-blue-600"
                        title="Reduce Stock"
                        aria-label={`Reduce stock for ${p.name}`}
                        disabled={p.stock === 0 || (p.variants?.length ?? 0) > 1}
                      >
                        -
                      </button>
                      <button 
                        onClick={() => handleAdjustStock(p, 1)}
                        className="w-11 h-11 rounded-lg bg-blue-50 hover:bg-blue-100 text-[#1B38A6] font-bold flex items-center justify-center transition-colors border border-blue-200/80 disabled:opacity-50 focus-visible:ring-2 focus-visible:ring-blue-600"
                        title="Add Stock"
                        aria-label={`Add stock for ${p.name}`}
                        disabled={(p.variants?.length ?? 0) > 1}
                      >
                        +
                      </button>
                    </div>
                  </div>

                  <ProductEditor product={p} onSaved={() => { fetchProducts(); toast.success("Product changes saved."); }}/>
                </Card>
              ))}
            </div>
          )}

          {productPager}

        </div>
      )}

      {/* Manual Product Creation Modal */}
      {isAddModalOpen && createPortal(
        <div className="fixed inset-0 z-50 bg-black/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div role="dialog" aria-modal="true" aria-labelledby="manual-product-heading" className="bg-white rounded-3xl border border-slate-200 max-w-lg w-full p-6 shadow-xl animate-in zoom-in-95 duration-200 space-y-5 max-h-[calc(100dvh-2rem)] overflow-y-auto">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div>
                <h3 id="manual-product-heading" className="text-base font-extrabold text-[#0F172A]">Add Product to Catalog</h3>
                <p className="text-xs text-slate-500">Enter reviewed prices and available stock. Leave unknown cost blank.</p>
              </div>
              <button aria-label="Close product form" onClick={() => setIsAddModalOpen(false)} className="text-slate-400 hover:text-slate-600">
                <X size={18} />
              </button>
            </div>

            <form onSubmit={handleCreateManualProduct} className="space-y-3.5">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div className="space-y-1">
                  <label className="text-xs font-bold text-slate-700">Product Name (English) *</label>
                  <Input 
                    placeholder="e.g. Vintage Acid Wash Tee" 
                    aria-label="Product name"
                    value={manualName}
                    onChange={(e) => setManualName(e.target.value)}
                    required
                    className="text-xs bg-slate-50 border-slate-200 h-9"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-bold text-slate-700 font-khmer">ឈ្មោះជាភាសាខ្មែរ (Khmer)</label>
                  <Input 
                    placeholder="e.g. អាវយឺត Vintage ពេញនិយម" 
                    aria-label="Khmer product name"
                    value={manualNameKh}
                    onChange={(e) => setManualNameKh(e.target.value)}
                    className="text-xs bg-slate-50 border-slate-200 h-9 font-khmer"
                  />
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3">
                <div className="space-y-1">
                  <label className="text-xs font-bold text-slate-700">Retail Price ($) *</label>
                  <Input 
                    type="number"
                    step="0.01"
                    aria-label="Retail price USD"
                    min="0.01"
                    value={manualPrice}
                    onChange={(e) => setManualPrice(e.target.value)}
                    required
                    className="text-xs bg-slate-50 border-slate-200 h-9 font-bold"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-bold text-amber-700">Min Bargain Floor ($)</label>
                  <Input 
                    type="number"
                    step="0.01"
                    aria-label="Minimum negotiation price USD"
                    placeholder="Defaults to retail price"
                    min="0"
                    value={manualMinBargain}
                    onChange={(e) => setManualMinBargain(e.target.value)}
                    className="text-xs bg-amber-50/50 border-amber-200 text-amber-800 font-bold h-9"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-bold text-slate-700">Cost Price COGS ($)</label>
                  <Input 
                    type="number"
                    step="0.01"
                    aria-label="Cost price USD"
                    placeholder="Unknown"
                    min="0"
                    value={manualCostPrice}
                    onChange={(e) => setManualCostPrice(e.target.value)}
                    className="text-xs bg-slate-50 border-slate-200 h-9"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1">
                  <label className="text-xs font-bold text-slate-700">Stock Units *</label>
                  <Input 
                    type="number"
                    aria-label="Available stock"
                    min="0" step="1"
                    value={manualStock}
                    onChange={(e) => setManualStock(e.target.value)}
                    required
                    className="text-xs bg-slate-50 border-slate-200 h-9 font-bold"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-bold text-slate-700">Category</label>
                  <Input 
                    placeholder="Streetwear" 
                    aria-label="Product category"
                    value={manualCategory}
                    onChange={(e) => setManualCategory(e.target.value)}
                    className="text-xs bg-slate-50 border-slate-200 h-9"
                  />
                </div>
              </div>

              <div className="space-y-1">
                <label className="text-xs font-bold text-slate-700">Custom SKU Code (Optional)</label>
                <Input 
                  placeholder="e.g. TEE-ACID-01" 
                  aria-label="Product SKU"
                  value={manualSku}
                  onChange={(e) => setManualSku(e.target.value)}
                  className="text-xs bg-slate-50 border-slate-200 h-9 font-mono"
                />
              </div>

              <div className="space-y-1">
                <label className="text-xs font-bold text-slate-700">Description / Highlights</label>
                <Input 
                  placeholder="Only known product details"
                  aria-label="Product description"
                  value={manualDesc}
                  onChange={(e) => setManualDesc(e.target.value)}
                  className="text-xs bg-slate-50 border-slate-200 h-9"
                />
              </div>

              <div className="space-y-1">
                <div className="flex items-center justify-between">
                  <label className="text-xs font-bold text-slate-700">Variants (Sizes &amp; Stock)</label>
                  <span className="text-[10px] text-slate-400">Format: Size: Stock (e.g. S: 10, M: 25)</span>
                </div>
                <Input 
                  placeholder="S: 10, M: 25, L: 0, XL: 15" 
                  aria-label="Product variants"
                  value={manualVariants}
                  onChange={(e) => setManualVariants(e.target.value)}
                  className="text-xs bg-slate-50 border-slate-200 h-9 font-mono"
                />
              </div>

              <div className="pt-2 flex justify-end gap-2">
                <Button type="button" variant="ghost" onClick={() => setIsAddModalOpen(false)} className="text-xs">
                  Cancel
                </Button>
                <Button type="submit" variant="brand" disabled={isSavingManual} className="text-xs font-bold">
                  {isSavingManual ? "Saving product..." : "Add to Catalog"}
                </Button>
              </div>
            </form>
          </div>
        </div>, document.body
      )}

      {/* Vision AI Review Modal */}
      {draftProduct && (
        <Modal isOpen={!!draftProduct} onClose={() => setDraftProduct(null)} title="Vision AI Extracted Product Draft">
          <div className="space-y-4 text-xs">
            <div className="flex gap-4">
              {draftProduct.image_url && (
                <div className="w-24 h-24 rounded-xl overflow-hidden bg-slate-100 shrink-0 border border-slate-200">
                  <ProductImage src={draftProduct.image_url} alt="Draft preview" className="w-full h-full object-cover" />
                </div>
              )}
              <div className="space-y-1 flex-1">
                <label className="font-bold text-slate-700">Product Title</label>
                <Input 
                  value={draftProduct.name} 
                  onChange={(e) => setDraftProduct({...draftProduct, name: e.target.value})}
                  className="text-xs"
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1">
                <label className="font-bold text-slate-700">Price (USD)</label>
                <Input 
                  type="number" 
                  value={draftProduct.price ?? ''}
                  min="0.01" step="0.01"
                  onChange={(e) => setDraftProduct({...draftProduct, price: parseFloat(e.target.value)})}
                  className="text-xs font-bold"
                />
              </div>
              <div className="space-y-1">
                <label className="font-bold text-amber-700">Min Bargain Floor (USD)</label>
                <Input 
                  type="number" 
                  value={draftProduct.min_negotiation_price ?? ''}
                  min="0.01" step="0.01" placeholder="Defaults to retail price"
                  onChange={(e) => setDraftProduct({...draftProduct, min_negotiation_price: parseFloat(e.target.value)})}
                  className="text-xs text-amber-800 font-bold bg-amber-50"
                />
              </div>
            </div>

            <label className="block space-y-1 font-bold text-slate-700">Available stock
              <Input aria-label="Draft available stock" type="number" min="0" step="1" value={draftProduct.stock ?? ''} onChange={e => setDraftProduct({ ...draftProduct, stock: Number(e.target.value) })}/>
            </label>
            <p className="text-slate-500 leading-relaxed">The image does not establish price, stock, materials or guarantees. Confirm all draft details before saving.</p>
            <div className="space-y-1">
              <label className="font-bold text-slate-700">Description</label>
              <Input 
                value={draftProduct.description || ""} 
                onChange={(e) => setDraftProduct({...draftProduct, description: e.target.value})}
                className="text-xs"
              />
            </div>

            <div className="flex justify-end gap-2 pt-2 border-t border-slate-100">
              <Button variant="ghost" onClick={() => setDraftProduct(null)}>Discard</Button>
              <Button variant="brand" onClick={handleSaveProduct}>Confirm &amp; Index</Button>
            </div>
          </div>
        </Modal>
      )}

      {/* Tab 2: Conversational Rules & FAQs */}
      {activeTab === 'faqs' && (
        <div className="space-y-6">
          
          {/* Add Rule Card */}
          <div className="p-6 bg-white border border-slate-200 rounded-3xl shadow-sm space-y-4">
            <div>
              <h3 className="text-sm font-extrabold text-[#0F172A]">Teach AI Store Specific Rules</h3>
              <p className="text-xs text-slate-500 mt-0.5">
                Custom policies for delivery, operating hours, warranties, or payment instructions injected directly into RAG context.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <div className="space-y-1.5">
                <label className="text-xs font-bold text-slate-700 font-khmer">When buyer asks (Question)...</label>
                <Input 
                  placeholder="e.g. តើមានសេវាដឹកទៅខេត្តកំពតទេ?" 
                  value={newQuestion}
                  onChange={(e) => setNewQuestion(e.target.value)}
                  className="text-xs bg-slate-50 border-slate-200 rounded-xl font-khmer h-10"
                />
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-bold text-slate-700 font-khmer">AI should answer (Policy)...</label>
                <Input 
                  placeholder="e.g. ខាងអូនមានសេវាដឹកទៅកំពតតាម Virak Buntham ថ្លៃ $2.50 ចា៎" 
                  value={newAnswer}
                  onChange={(e) => setNewAnswer(e.target.value)}
                  className="text-xs bg-slate-50 border-slate-200 rounded-xl font-khmer h-10"
                />
              </div>
            </div>

            <div className="flex justify-end pt-1">
              <Button variant="brand" onClick={handleAddFaq} className="text-xs font-bold gap-1.5 rounded-xl">
                <Plus size={14} /> Add Conversational Rule
              </Button>
            </div>
          </div>

          {/* FAQ List */}
          <div className="space-y-2.5">
            {filteredFaqs.length === 0 ? (
              <div className="p-8 text-center text-xs text-slate-400 bg-white rounded-2xl border border-slate-200">
                No custom store rules configured. Default Cambodian delivery and payment playbooks are active.
              </div>
            ) : (
              filteredFaqs.map(f => (
                <div key={f.id} className="p-4 bg-white rounded-2xl border border-slate-200 flex items-start justify-between gap-4 shadow-xs hover:border-slate-300 transition-colors">
                  <div className="space-y-1 font-khmer">
                    <p className="text-xs font-bold text-[#0F172A] flex items-center gap-2">
                      <span className="text-[#1B38A6] font-mono font-black text-xs">Q:</span> {f.question}
                    </p>
                    <p className="text-xs text-slate-600 pl-4 leading-relaxed">
                      <span className="text-[#00938C] font-mono font-bold text-xs">A:</span> {f.answer}
                    </p>
                  </div>
                  <button 
                    onClick={() => handleDeleteFaq(f.id)}
                    className="p-1.5 text-slate-300 hover:text-rose-600 transition-colors rounded-lg hover:bg-slate-50 shrink-0"
                    title="Delete rule"
                  >
                    <Trash2 size={14} />
                  </button>
                </div>
              ))
            )}
          </div>

        </div>
      )}

    </div>
  );
}
