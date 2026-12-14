"use client";

import { useState } from "react";
import Image from "next/image";
import { PHONE_STORY_COPY } from "./phone-story-data";
import type { LandingLang, PhoneChapterIndex } from "./types";

export interface PhoneAppScreensProps {
  lang: LandingLang;
  activeChapter: PhoneChapterIndex;
  activeChannelIndex?: number;
  obsidianMix: number;
}

type BusinessPresetId = "beauty" | "tech" | "cafe" | "fashion";

interface BusinessPreset {
  id: BusinessPresetId;
  labelEn: string;
  labelKh: string;
  shopName: string;
  image: string;
  productName: string;
  variantEn: string;
  variantKh: string;
  price: string;
  stockEn: string;
  stockKh: string;
  tagEn: string;
  tagKh: string;
  buyerMsg: string;
  buyerConfirmKh: string;
  aiReplyKh: string;
  orderRefEn: string;
  orderRefKh: string;
}

const BUSINESS_PRESETS: readonly BusinessPreset[] = [
  {
    id: "beauty",
    labelEn: "Beauty",
    labelKh: "សម្អាង",
    shopName: "MALIS SKINCARE PP",
    image: "/images/landing/skincare-serum.jpg",
    productName: "Glow Vitamin C Serum",
    variantEn: "30ml · All Skin Types",
    variantKh: "30ml · គ្រប់ប្រភេទស្បែក",
    price: "$16.00",
    stockEn: "12 in stock",
    stockKh: "សល់ ១២ ដប",
    tagEn: "Skincare",
    tagKh: "ថែស្បែក",
    buyerMsg: "Bong serum ni mean stock ot? tlai ponman?",
    buyerConfirmKh: "អរគុណបង! យកសេរ៉ូម ១ ដប លេខ 012 884 921 បឹងកេងកង",
    aiReplyKh:
      "ចាសបង! សេរ៉ូម Glow Vitamin C (30ml) នៅមានស្តុក ១២ ដប តម្លៃ $16.00 ប្រើបានគ្រប់ប្រភេទស្បែក។ បងចង់កម្ម៉ង់ប៉ុន្មានដបដែរ?",
    orderRefEn: "Order #TK-4029 · 1× 30ml",
    orderRefKh: "កម្ម៉ង់ #TK-4029 · ១× 30ml",
  },
  {
    id: "tech",
    labelEn: "Tech",
    labelKh: "អេឡិចត្រូនិក",
    shopName: "KHM TECH STUDIO",
    image: "/images/landing/wireless-earbuds.jpg",
    productName: "Wireless Earbuds Pro",
    variantEn: "ANC · 6-Month Warranty",
    variantKh: "ANC · ធានា ៦ ខែ",
    price: "$35.00",
    stockEn: "8 in stock",
    stockKh: "សល់ ៨ ឈុត",
    tagEn: "Gadgets",
    tagKh: "គ្រឿងអេឡិចត្រូនិក",
    buyerMsg: "Earbuds ni mean warranty ot? tlai ponman?",
    buyerConfirmKh: "អរគុណបង! យក Earbuds ១ ឈុត លេខ 012 884 921 បឹងកេងកង",
    aiReplyKh:
      "បាទបង! Wireless Earbuds Pro មានធានា ៦ ខែ នៅសល់ស្តុក ៨ ឈុត តម្លៃ $35.00។ បងចង់ឱ្យខ្ញុំរៀបចំសន្លឹក KHQR ជូនទេ?",
    orderRefEn: "Order #TK-4082 · 1× Set",
    orderRefKh: "កម្ម៉ង់ #TK-4082 · ១× ឈុត",
  },
  {
    id: "cafe",
    labelEn: "Café",
    labelKh: "កាហ្វេ",
    shopName: "SORA CAFE & BAKERY",
    image: "/images/landing/matcha-coffee-box.jpg",
    productName: "Matcha & Pastry Box",
    variantEn: "Fresh Daily · Iced Matcha",
    variantKh: "ធ្វើថ្មីរាល់ថ្ងៃ · ម៉ាត់ឆា",
    price: "$12.00",
    stockEn: "15 boxes left",
    stockKh: "សល់ ១៥ ប្រអប់",
    tagEn: "Food & Drink",
    tagKh: "អាហារ និងភេសជ្ជៈ",
    buyerMsg: "Bong matcha box ni mean deliver BKK ot? tlai ponman?",
    buyerConfirmKh: "អរគុណបង! យក Matcha Box ១ ប្រអប់ លេខ 012 884 921 បឹងកេងកង",
    aiReplyKh:
      "ចាសបង! ឈុត Matcha & Pastry Box តម្លៃ $12.00 ធ្វើថ្មីៗ មានដឹកជូនដល់បឹងកេងកង ៣០ នាទី។ បងចង់យកប៉ុន្មានប្រអប់ដែរ?",
    orderRefEn: "Order #TK-4105 · 1× Box",
    orderRefKh: "កម្ម៉ង់ #TK-4105 · ១× ប្រអប់",
  },
  {
    id: "fashion",
    labelEn: "Fashion",
    labelKh: "សម្លៀកបំពាក់",
    shopName: "BKK FASHION STUDIO",
    image: "/images/landing/streetwear-tee.png",
    productName: "Oversized Heavy Tee",
    variantEn: "Matte Black · Size L",
    variantKh: "ពណ៌ខ្មៅ · ទំហំ L",
    price: "$18.00",
    stockEn: "7 left in L",
    stockKh: "សល់ ៧ អាវ",
    tagEn: "Apparel",
    tagKh: "សម្លៀកបំពាក់",
    buyerMsg: "Bong aov ni mean size L ot? tlai ponman?",
    buyerConfirmKh: "អរគុណបង! យក size L ១ អាវ លេខ 012 884 921 បឹងកេងកង",
    aiReplyKh:
      "ចាសបង! អាវ Oversized Heavy Tee ទំហំ L មានស្តុក ៧ អាវ តម្លៃ $18.00។ បងចង់កម្ម៉ង់ប៉ុន្មានអាវដែរ?",
    orderRefEn: "Order #TK-4029 · 1× Size L",
    orderRefKh: "កម្ម៉ង់ #TK-4029 · ១× ទំហំ L",
  },
] as const;

interface InboxChannelPill {
  id: "messenger" | "tiktok" | "instagram" | "telegram";
  label: string;
  name: string;
}

const UNIFIED_CHANNELS: readonly InboxChannelPill[] = [
  { id: "messenger", label: "FB", name: "Facebook Messenger" },
  { id: "tiktok", label: "TikTok", name: "TikTok" },
  { id: "instagram", label: "IG", name: "Instagram" },
  { id: "telegram", label: "TG", name: "Telegram" },
] as const;

function getPaneTransitionClass(
  paneIndex: PhoneChapterIndex,
  activeChapter: PhoneChapterIndex,
): string {
  if (paneIndex === activeChapter) {
    return "opacity-100 translate-y-0 pointer-events-auto z-10";
  }
  if (paneIndex < activeChapter) {
    return "opacity-0 -translate-y-2 pointer-events-none z-0";
  }
  return "opacity-0 translate-y-2 pointer-events-none z-0";
}

export function PhoneAppScreens({
  lang,
  activeChapter,
  activeChannelIndex = 0,
  obsidianMix,
}: PhoneAppScreensProps) {
  const [selectedPresetId, setSelectedPresetId] =
    useState<BusinessPresetId>("beauty");
  const [khqrPreviewChecked, setKhqrPreviewChecked] = useState(false);
  const [aiPaused, setAiPaused] = useState(true);

  const s = PHONE_STORY_COPY[lang].screen;
  const isKh = lang === "kh";
  const khClass = isKh
    ? "font-khmer leading-relaxed tracking-normal"
    : "font-display";
  const isDarkSurface = obsidianMix > 0.55 || activeChapter === 3;
  const preset =
    BUSINESS_PRESETS.find((item) => item.id === selectedPresetId) ??
    BUSINESS_PRESETS[0];
  const syncedChannelIdx =
    ((activeChannelIndex % UNIFIED_CHANNELS.length) + UNIFIED_CHANNELS.length) %
    UNIFIED_CHANNELS.length;
  const syncedChannel = UNIFIED_CHANNELS[syncedChannelIdx];
  const activeStockText = isKh ? preset.stockKh : preset.stockEn;
  const activeVariantText = isKh ? preset.variantKh : preset.variantEn;
  const activeOrderRef = isKh ? preset.orderRefKh : preset.orderRefEn;

  return (
    <div
      className={`relative h-full w-full overflow-hidden font-display antialiased transition-colors duration-300 ${
        isDarkSurface
          ? "bg-[#111215]"
          : activeChapter === 2
            ? "bg-[#ECEFF4]"
            : "bg-white"
      }`}
    >
      {/* =================================================================
          CHAPTER 0 — Unified 4-App Inbox (Facebook, TikTok, Instagram & Telegram)
         ================================================================= */}
      <div
        aria-hidden={activeChapter !== 0}
        className={`absolute inset-0 flex flex-col bg-white px-3.5 pb-[18px] pt-[44px] text-[#0D0D10] transition-all duration-300 toko-ease ${getPaneTransitionClass(
          0,
          activeChapter,
        )}`}
      >
        {/* Unified 4-App Inbox Header */}
        <div className="mb-2 flex items-center justify-between gap-2">
          <div className="flex min-w-0 items-center gap-1.5">
            <span className="h-2 w-2 shrink-0 rounded-full bg-[#00897B]" />
            <span
              className={`truncate text-[11px] font-semibold leading-tight text-[#0D0D10] ${khClass}`}
            >
              {s.inboxTitle}
            </span>
          </div>
          <span
            className={`shrink-0 rounded-full bg-[#00897B]/10 px-2 py-0.5 text-[8.5px] font-semibold text-[#00695C] ${khClass}`}
          >
            {s.channelBadge}
          </span>
        </div>

        {/* 4-Platform Live Channel Strip */}
        <div
          className="mb-2.5 grid grid-cols-4 gap-1 border-b border-black/[0.07] pb-2.5"
          aria-label="Facebook Messenger, TikTok, Instagram, Telegram"
        >
          {UNIFIED_CHANNELS.map((channel, idx) => {
            const isActive = idx === syncedChannelIdx;
            return (
              <div
                key={channel.id}
                title={channel.name}
                className={`relative flex items-center justify-center gap-1 rounded-lg px-1 py-1 text-[8.5px] font-semibold transition-colors ${
                  isActive
                    ? "bg-[#111215] text-white shadow-[0_2px_8px_rgba(13,13,16,0.16)]"
                    : "border border-black/[0.07] bg-[#F6F7F9] text-[#3F4450]"
                }`}
              >
                <ChannelBrandGlyph channel={channel.id} inverted={isActive} />
                <span className="truncate font-display leading-none">
                  {channel.label}
                </span>
                {!isActive ? (
                  <span
                    aria-hidden="true"
                    className="absolute -right-0.5 -top-0.5 h-1.5 w-1.5 rounded-full bg-[#00897B] ring-1 ring-white"
                  />
                ) : null}
              </div>
            );
          })}
        </div>

        {/* Active Buyer Thread Row */}
        <div className="mb-2.5 flex items-center justify-between gap-2">
          <div className="flex min-w-0 items-center gap-2">
            <div className="relative grid h-7 w-7 shrink-0 place-items-center rounded-full bg-[#111215] font-display text-[11px] font-semibold text-white">
              S
              <span
                aria-hidden="true"
                className="absolute -bottom-0.5 -right-0.5 grid h-3.5 w-3.5 place-items-center rounded-full bg-white shadow-sm ring-1 ring-black/[0.08]"
              >
                <ChannelBrandGlyph channel={syncedChannel.id} compact />
              </span>
            </div>
            <div className="min-w-0">
              <div className="truncate font-display text-[11.5px] font-semibold leading-tight text-[#0D0D10]">
                {s.buyerHandle}
              </div>
              <div
                className={`mt-0.5 flex items-center gap-1 text-[9px] text-[#646975] ${khClass}`}
              >
                <span className="h-1.5 w-1.5 shrink-0 rounded-full bg-[#00897B]" />
                <span className="truncate">{s.buyerActive}</span>
              </div>
            </div>
          </div>
          <span
            className={`shrink-0 text-[9px] font-medium tabular-nums text-[#8A8F9B] ${khClass}`}
          >
            {s.timestamp}
          </span>
        </div>

        {/* Asked-about Context Tag */}
        <div
          className={`mb-1.5 inline-flex max-w-[92%] items-center gap-1 self-start rounded-full border border-black/[0.06] bg-[#F7F8FA] px-2 py-0.5 text-[8.5px] font-medium text-[#646975] ${khClass}`}
        >
          <span className="truncate">{s.repliedToLabel}</span>
          <span aria-hidden="true" className="text-[#C2C6D0]">
            ·
          </span>
          <span className="truncate font-display font-semibold text-[#1D1D1F]">
            {preset.productName}
          </span>
        </div>

        {/* Incoming Buyer Chat Bubble */}
        <div className="mb-3 max-w-[90%] self-start rounded-[16px] rounded-bl-[5px] bg-[#F1F2F6] px-3 py-2 text-[11.5px] leading-[1.42] text-[#0D0D10]">
          {preset.buyerMsg}
        </div>

        {/* Live Matched Product Chip */}
        <div className="mb-3 rounded-2xl border border-black/[0.08] bg-[#F8F9FB] p-2.5 shadow-[0_4px_14px_rgba(13,13,16,0.04)]">
          <div className="mb-2 flex items-center justify-between gap-1.5">
            <div className="flex min-w-0 items-center gap-1.5">
              <span className="h-1.5 w-1.5 shrink-0 rounded-full bg-[#00897B]" />
              <span
                className={`truncate text-[9px] font-semibold text-[#4B505C] ${khClass}`}
              >
                {s.catalogMatchedLabel}
              </span>
            </div>
            <span
              className={`shrink-0 rounded-full bg-[#00897B]/10 px-2 py-0.5 text-[9px] font-semibold tabular-nums text-[#00695C] ${khClass}`}
            >
              {activeStockText}
            </span>
          </div>

          <div className="flex items-center gap-2">
            <Image
              src={preset.image}
              alt={preset.productName}
              width={96}
              height={96}
              unoptimized
              className="h-10 w-10 shrink-0 rounded-lg border border-black/[0.06] bg-white object-cover"
            />
            <div className="min-w-0 flex-1">
              <div className="truncate text-[10.5px] font-semibold leading-tight text-[#0D0D10]">
                {preset.productName}
              </div>
              <div className="mt-0.5 flex items-center gap-1.5 text-[9.5px] text-[#646975]">
                <span className="shrink-0 font-bold tabular-nums text-[#0D0D10]">
                  {preset.price}
                </span>
                <span aria-hidden="true" className="text-[#C2C6D0]">
                  ·
                </span>
                <span className={`truncate ${khClass}`}>{activeVariantText}</span>
              </div>
            </div>
          </div>

          <div className="mt-2 flex flex-wrap items-center gap-1 border-t border-black/[0.06] pt-2">
            <span
              className={`rounded-full border border-black/[0.07] bg-white px-2 py-0.5 text-[8.5px] font-medium text-[#4B505C] ${khClass}`}
            >
              {isKh ? preset.tagKh : preset.tagEn}
            </span>
            <span
              className={`rounded-full border border-black/[0.07] bg-white px-2 py-0.5 text-[8.5px] font-medium text-[#4B505C] ${khClass}`}
            >
              {isKh ? "សួរតម្លៃ · ខ្មែរឡាតាំង" : "Price · Khmeringlish"}
            </span>
          </div>
        </div>

        {/* Animated 3-Dot Dark Typing Bubble */}
        <div className="flex flex-col items-end">
          <span
            className={`mb-1 text-[8.5px] font-semibold text-[#646975] ${khClass}`}
          >
            {s.aiReplyBadge}
          </span>
          <div
            aria-hidden="true"
            className="inline-flex items-center gap-1.5 rounded-[16px] rounded-br-[5px] bg-[#111215] px-3.5 py-2.5"
          >
            <span
              className="toko-typing-dot h-1.5 w-1.5 rounded-full bg-white/90"
              style={{ animationDelay: "0ms" }}
            />
            <span
              className="toko-typing-dot h-1.5 w-1.5 rounded-full bg-white/90"
              style={{ animationDelay: "180ms" }}
            />
            <span
              className="toko-typing-dot h-1.5 w-1.5 rounded-full bg-white/90"
              style={{ animationDelay: "360ms" }}
            />
          </div>
        </div>

        {/* Bottom Status Bar */}
        <div className="mt-auto flex items-center gap-2 rounded-xl border border-black/[0.07] bg-[#F6F7F9] px-3 py-2">
          <span className="h-2 w-2 shrink-0 animate-pulse rounded-full bg-[#00897B]" />
          <span
            className={`truncate text-[10px] font-medium text-[#4B505C] ${khClass}`}
          >
            {s.readingStatus}
          </span>
        </div>
      </div>

      {/* =================================================================
          CHAPTER 1 — Spoken Khmer & Saved Catalog Match (Interactive Sizes)
         ================================================================= */}
      <div
        aria-hidden={activeChapter !== 1}
        className={`absolute inset-0 flex flex-col bg-white px-3.5 pb-[20px] pt-[44px] text-[#0D0D10] transition-all duration-300 toko-ease ${getPaneTransitionClass(
          1,
          activeChapter,
        )}`}
      >
        {/* Compact Thread Header */}
        <div className="mb-2 flex items-center justify-between border-b border-black/[0.07] pb-2">
          <div className="flex min-w-0 items-center gap-2">
            <div className="grid h-6 w-6 shrink-0 place-items-center rounded-full bg-[#111215] text-[10px] font-semibold text-white">
              S
            </div>
            <div className="min-w-0">
              <div className="truncate text-[11px] font-semibold leading-tight text-[#0D0D10]">
                {s.buyerHandle}
              </div>
              <div className={`truncate text-[9px] text-[#646975] ${khClass}`}>
                {s.buyerActive}
              </div>
            </div>
          </div>
          <span
            className={`shrink-0 rounded-full bg-[#F2F3F6] px-2 py-0.5 text-[9px] font-semibold text-[#1D1D1F] ${khClass}`}
          >
            {s.channelBadge}
          </span>
        </div>

        {/* Compact Buyer Prompt */}
        <div className="mb-2 max-w-[90%] self-start rounded-[14px] rounded-bl-[4px] bg-[#F1F2F6] px-2.5 py-1.5 text-[10.5px] leading-[1.38] text-[#1D1D1F]">
          {preset.buyerMsg}
        </div>

        {/* Crisp Saved Catalog Match Card */}
        <div className="mb-2.5 rounded-2xl border border-black/[0.09] bg-white p-2.5 shadow-[0_6px_18px_rgba(13,13,16,0.06)]">
          <div className="mb-2 flex items-center justify-between gap-2">
            <span
              className={`truncate text-[9.5px] font-semibold text-[#5C606B] ${khClass}`}
            >
              {s.catalogMatchedLabel}
            </span>
            <span
              className={`shrink-0 rounded-full bg-[#00897B]/10 px-2 py-0.5 text-[9.5px] font-semibold tabular-nums text-[#00695C] ${khClass}`}
            >
              {activeStockText}
            </span>
          </div>

          <div className="flex items-center gap-2.5">
            <Image
              src={preset.image}
              alt={preset.productName}
              width={96}
              height={96}
              unoptimized
              className="h-12 w-12 shrink-0 rounded-xl border border-black/[0.06] bg-[#F3F4F6] object-cover"
            />
            <div className="min-w-0 flex-1">
              <div className="truncate text-[11px] font-semibold leading-tight text-[#0D0D10]">
                {preset.productName}
              </div>
              <div
                className={`mt-0.5 truncate text-[9.5px] font-medium text-[#7A7F8C] ${khClass}`}
              >
                {activeVariantText}
              </div>
              <div className="mt-1 text-[13px] font-bold tabular-nums leading-none text-[#0D0D10]">
                {preset.price}
              </div>
            </div>
          </div>

          {/* Interactive Business Switcher Pills (Beauty · Tech · Café · Fashion) */}
          <div className="mt-2.5 border-t border-black/[0.06] pt-2">
            <div
              className="grid grid-cols-4 gap-1"
              role="group"
              aria-label={s.sizeLabel}
            >
              {BUSINESS_PRESETS.map((item) => {
                const isSelected = selectedPresetId === item.id;
                return (
                  <button
                    key={item.id}
                    type="button"
                    tabIndex={activeChapter === 1 ? 0 : -1}
                    aria-pressed={isSelected}
                    onClick={() => {
                      setSelectedPresetId(item.id);
                      setKhqrPreviewChecked(false);
                    }}
                    className={`cursor-pointer truncate rounded-full px-1.5 py-1 text-[9px] font-semibold transition-colors ${khClass} ${
                      isSelected
                        ? "bg-[#111215] text-white"
                        : "border border-black/[0.1] bg-[#F6F7F9] text-[#454954] hover:border-black/25 hover:text-[#0D0D10]"
                    }`}
                  >
                    {isKh ? item.labelKh : item.labelEn}
                  </button>
                );
              })}
            </div>
          </div>
        </div>

        {/* TokoAI Spoken Khmer Reply Bubble */}
        <div className="mt-auto flex flex-col items-end">
          <span
            className={`mb-1 text-[9px] font-semibold text-[#5C606B] ${khClass}`}
          >
            {s.aiReplyBadge}
          </span>
          <div className="font-khmer max-w-[94%] rounded-[16px] rounded-br-[5px] bg-[#111215] px-3 py-2 text-[10.5px] leading-relaxed tracking-normal text-white">
            {preset.aiReplyKh}
          </div>
        </div>
      </div>

      {/* =================================================================
          CHAPTER 2 — 3D Flip → Bakong KHQR Merchant Slip
         ================================================================= */}
      <div
        aria-hidden={activeChapter !== 2}
        className={`absolute inset-0 flex flex-col bg-[#ECEFF4] px-3 pb-[16px] pt-[42px] text-[#0D0D10] transition-all duration-300 toko-ease ${getPaneTransitionClass(
          2,
          activeChapter,
        )}`}
      >
        {/* Authentic Official KHQR Crimson Slip Card */}
        <div className="flex flex-1 flex-col overflow-hidden rounded-[20px] border border-black/[0.08] bg-white shadow-[0_12px_28px_rgba(13,13,16,0.10)]">
          {/* Official KHQR Crimson Red Header with Signature Right-Corner Notch */}
          <div className="relative bg-[#E1232E] px-3.5 py-2 text-white">
            <div className="flex items-center justify-center">
              <KhqrWordmark label={s.khqrHeader} />
            </div>
            {/* Signature diagonal right-corner fold */}
            <svg
              aria-hidden="true"
              viewBox="0 0 28 24"
              fill="none"
              className="pointer-events-none absolute -bottom-[16px] right-0 h-[17px] w-[20px]"
            >
              <path d="M0 0H28V24L0 0Z" fill="#E1232E" />
            </svg>
          </div>

          {/* Slip Body */}
          <div className="flex flex-1 flex-col px-3 pb-2.5 pt-2.5">
            <div className="pr-4">
              <div className="truncate font-display text-[10.5px] font-semibold tracking-[0.04em] text-[#0D0D10]">
                {preset.shopName}
              </div>
              <div className="mt-0.5 flex items-baseline justify-between gap-2">
                <div className="flex items-baseline gap-1">
                  <span className="font-display text-[18px] font-bold tracking-[-0.03em] tabular-nums leading-none text-[#0D0D10]">
                    {preset.price}
                  </span>
                  <span className="font-display text-[9.5px] font-semibold text-[#5C606B]">
                    USD
                  </span>
                </div>
                <span
                  className={`truncate text-[9px] font-medium text-[#7B808E] ${khClass}`}
                >
                  {activeOrderRef}
                </span>
              </div>
            </div>

            {/* Official Dashed Perforation Line */}
            <div className="mt-2 border-t border-dashed border-black/[0.16]" />

            {/* Authentic Non-Payable Sample KHQR Matrix with Red Bakong Lotus Badge */}
            <div className="my-auto flex items-center justify-center py-1.5">
              <KhqrVectorMatrix />
            </div>

            {/* Status Pill */}
            <div
              className={`mb-1.5 flex items-center justify-center gap-1.5 rounded-full border px-2.5 py-1 text-[9.5px] font-semibold transition-colors ${khClass} ${
                khqrPreviewChecked
                  ? "border-[#00897B]/30 bg-[#00897B]/12 text-[#00695C]"
                  : "border-black/[0.1] bg-[#F5F6F8] text-[#3F4450]"
              }`}
            >
              {khqrPreviewChecked ? (
                <svg
                  width="11"
                  height="11"
                  viewBox="0 0 12 12"
                  fill="none"
                  aria-hidden="true"
                  className="shrink-0"
                >
                  <circle cx="6" cy="6" r="5.5" fill="#00897B" />
                  <path
                    d="M3.6 6.2L5.2 7.8L8.4 4.4"
                    stroke="#FFFFFF"
                    strokeWidth="1.4"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                </svg>
              ) : (
                <span className="h-1.5 w-1.5 shrink-0 rounded-full bg-[#00897B]" />
              )}
              <span className="truncate">
                {khqrPreviewChecked ? s.khqrVerifiedPill : s.khqrPendingPill}
              </span>
            </div>

            {/* Interactive Owner Check Toggle Button */}
            <button
              type="button"
              tabIndex={activeChapter === 2 ? 0 : -1}
              onClick={() => setKhqrPreviewChecked((prev) => !prev)}
              className={`w-full cursor-pointer rounded-xl px-3 py-1.5 text-[10px] font-semibold transition-colors ${khClass} ${
                khqrPreviewChecked
                  ? "border border-black/[0.12] bg-[#F5F6F8] text-[#1D1D1F] hover:bg-[#EAECEF]"
                  : "bg-[#111215] text-white hover:bg-[#23252C]"
              }`}
            >
              {khqrPreviewChecked ? s.khqrResetAction : s.khqrCheckAction}
            </button>
          </div>
        </div>

        {/* Truthful Preview Note */}
        <p
          className={`mt-1.5 text-center text-[8.5px] font-medium leading-snug text-[#646975] ${khClass}`}
        >
          {s.khqrHonestyNote}
        </p>
      </div>

      {/* =================================================================
          CHAPTER 3 — Obsidian Merchant Inbox & 1-Tap AI Pause Takeover
         ================================================================= */}
      <div
        aria-hidden={activeChapter !== 3}
        className={`absolute inset-0 flex flex-col bg-[#111215] px-3.5 pb-[20px] pt-[44px] text-[#F5F5F7] transition-all duration-300 toko-ease ${getPaneTransitionClass(
          3,
          activeChapter,
        )}`}
      >
        {/* Dark Inbox Header */}
        <div className="mb-2.5 flex items-center justify-between border-b border-white/[0.09] pb-2.5">
          <div className="flex min-w-0 items-center gap-2">
            <div className="grid h-7 w-7 shrink-0 place-items-center rounded-full border border-white/[0.14] bg-[#23252D] text-[11px] font-semibold text-[#F5F5F7]">
              S
            </div>
            <div className="min-w-0">
              <div
                className={`truncate text-[11px] font-semibold leading-tight text-[#F5F5F7] ${khClass}`}
              >
                {s.inboxTitle}
              </div>
              <div className="mt-0.5 truncate text-[9.5px] text-[#9499A8]">
                {s.buyerHandle}
              </div>
            </div>
          </div>
          <span
            className={`shrink-0 rounded-full border border-white/[0.1] bg-[#1C1E24] px-2 py-0.5 text-[9px] font-semibold text-[#D6D9E2] ${khClass}`}
          >
            {s.channelBadge}
          </span>
        </div>

        {/* Interactive Pause AI / Human Takeover Toggle Card */}
        <button
          type="button"
          role="switch"
          aria-checked={!aiPaused}
          tabIndex={activeChapter === 3 ? 0 : -1}
          onClick={() => setAiPaused((prev) => !prev)}
          className={`mb-2.5 flex w-full cursor-pointer items-center justify-between gap-2.5 rounded-2xl border px-3 py-2.5 text-left transition-colors ${
            aiPaused
              ? "border-[#FCA5A5]/30 bg-[#EF4444]/[0.12] hover:bg-[#EF4444]/[0.18]"
              : "border-[#14B8A6]/35 bg-[#00897B]/[0.14] hover:bg-[#00897B]/[0.2]"
          }`}
        >
          <div className="min-w-0">
            <div className="flex items-center gap-1.5">
              <span
                className={`h-2 w-2 shrink-0 rounded-full transition-colors ${
                  aiPaused ? "bg-[#F87171]" : "bg-[#5EEAD4]"
                }`}
              />
              <span
                className={`truncate text-[10.5px] font-semibold ${khClass} ${
                  aiPaused ? "text-[#FEE2E2]" : "text-[#ECFDF5]"
                }`}
              >
                {aiPaused ? s.aiPausedLabel : s.aiActiveLabel}
              </span>
            </div>
            <div
              className={`mt-0.5 truncate text-[9px] text-[#9EA4B4] ${khClass}`}
            >
              {s.pauseToggleHint}
            </div>
          </div>

          {/* Tactile Switch Track (Left = AI Paused / Owner Mode, Right = AI Active) */}
          <span
            aria-hidden="true"
            className={`relative h-[20px] w-[36px] shrink-0 rounded-full transition-colors ${
              aiPaused ? "bg-white/20" : "bg-[#00897B]"
            }`}
          >
            <span
              className={`absolute top-[2px] h-[16px] w-[16px] rounded-full bg-white shadow-sm transition-transform duration-200 ${
                aiPaused ? "translate-x-[2px]" : "translate-x-[18px]"
              }`}
            />
          </span>
        </button>

        {/* Manual Handover / COD Pending Fulfillment Chip */}
        <div className="mb-3 flex items-center gap-2.5 rounded-xl border border-white/[0.08] bg-[#1A1C22] p-2">
          <Image
            src={preset.image}
            alt={preset.productName}
            width={96}
            height={96}
            unoptimized
            className="h-9 w-9 shrink-0 rounded-lg border border-white/[0.08] bg-[#252832] object-cover"
          />
          <div className="min-w-0 flex-1">
            <div className="flex items-center justify-between gap-1.5">
              <span className="truncate text-[10px] font-semibold text-[#F5F5F7]">
                {preset.productName}
              </span>
              <span className="shrink-0 text-[10px] font-semibold tabular-nums text-[#D5D8E2]">
                {preset.price}
              </span>
            </div>
            <div
              className={`mt-0.5 truncate text-[9px] font-medium text-[#9EA4B4] ${khClass}`}
            >
              {s.codChip}
            </div>
          </div>
        </div>

        {/* Incoming Buyer Phnom Penh Confirmation Bubble */}
        <div className="mb-2.5 flex flex-col items-start">
          <span className="mb-1 text-[9px] font-medium text-[#8E93A2]">
            {s.buyerHandle} · 2:16 PM
          </span>
          <div className="font-khmer max-w-[92%] rounded-[16px] rounded-bl-[5px] border border-white/[0.08] bg-[#1C1E26] px-3 py-2 text-[10.5px] leading-relaxed tracking-normal text-[#E9ECF4]">
            {preset.buyerConfirmKh}
          </div>
        </div>

        {/* Owner's Natural Spoken Khmer Reply */}
        <div className="flex flex-col items-end">
          <span
            className={`mb-1 text-[9px] font-medium text-[#9499A8] ${khClass}`}
          >
            {s.ownerReplyTag}
          </span>
          <div className="font-khmer max-w-[94%] rounded-[16px] rounded-br-[5px] bg-[#F5F5F7] px-3 py-2 text-[10.5px] leading-relaxed tracking-normal text-[#0D0D10]">
            {s.ownerReplyText}
          </div>
        </div>

        {/* Realistic Dark Composer Bar */}
        <div className="mt-auto flex items-center justify-between gap-2 rounded-full border border-white/[0.11] bg-[#1A1C22] py-1.5 pl-3.5 pr-1.5">
          <span
            className={`truncate text-[10px] text-[#8E93A2] ${khClass}`}
          >
            {s.ownerInputPlaceholder}
          </span>
          <span
            aria-hidden="true"
            className="grid h-6 w-6 shrink-0 place-items-center rounded-full bg-[#F5F5F7] text-[#0D0D10]"
          >
            <svg width="11" height="11" viewBox="0 0 16 16" fill="none">
              <path
                d="M8 13V3M8 3L4 7M8 3L12 7"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
          </span>
        </div>
      </div>
    </div>
  );
}

function ChannelBrandGlyph({
  channel,
  inverted = false,
  compact = false,
}: {
  channel: InboxChannelPill["id"];
  inverted?: boolean;
  compact?: boolean;
}) {
  const sizeClass = compact ? "h-2.5 w-2.5" : "h-[11px] w-[11px]";

  if (channel === "messenger") {
    return (
      <svg
        viewBox="0 0 16 16"
        fill="none"
        aria-hidden="true"
        className={`${sizeClass} shrink-0`}
      >
        <path
          d="M8 1.5C4.27 1.5 1.35 4.21 1.35 7.66C1.35 9.57 2.26 11.27 3.7 12.4V14.6L5.82 13.44C6.51 13.63 7.24 13.73 8 13.73C11.73 13.73 14.65 11.02 14.65 7.66C14.65 4.21 11.73 1.5 8 1.5Z"
          fill={inverted ? "#4BA3FF" : "#0084FF"}
        />
        <path
          d="M4.6 9.15L6.85 6.75L8.45 7.95L11.4 6.15L9.15 8.55L7.55 7.35L4.6 9.15Z"
          fill="#FFFFFF"
        />
      </svg>
    );
  }

  if (channel === "tiktok") {
    return (
      <svg
        viewBox="0 0 16 16"
        fill="none"
        aria-hidden="true"
        className={`${sizeClass} shrink-0`}
      >
        <path
          d="M10.45 2.1H8.75V10.05C8.75 11.15 7.88 12.05 6.78 12.05C5.68 12.05 4.8 11.15 4.8 10.05C4.8 8.98 5.65 8.1 6.72 8.05V6.3C4.7 6.36 3.1 8.02 3.1 10.05C3.1 12.12 4.76 13.8 6.8 13.8C8.84 13.8 10.5 12.12 10.5 10.05V5.9C11.24 6.45 12.16 6.78 13.15 6.8V5.08C11.7 5.02 10.52 3.7 10.45 2.1Z"
          fill={inverted ? "#FFFFFF" : "#111215"}
        />
      </svg>
    );
  }

  if (channel === "instagram") {
    return (
      <svg
        viewBox="0 0 16 16"
        fill="none"
        aria-hidden="true"
        className={`${sizeClass} shrink-0`}
      >
        <rect
          x="2.1"
          y="2.1"
          width="11.8"
          height="11.8"
          rx="3.4"
          stroke={inverted ? "#FF6B9D" : "#E1306C"}
          strokeWidth="1.5"
        />
        <circle
          cx="8"
          cy="8"
          r="2.6"
          stroke={inverted ? "#FF6B9D" : "#E1306C"}
          strokeWidth="1.45"
        />
        <circle
          cx="11.35"
          cy="4.65"
          r="0.85"
          fill={inverted ? "#FF6B9D" : "#E1306C"}
        />
      </svg>
    );
  }

  return (
    <svg
      viewBox="0 0 16 16"
      fill="none"
      aria-hidden="true"
      className={`${sizeClass} shrink-0`}
    >
      <path
        d="M14.2 2.45L1.85 7.22C1.28 7.45 1.3 8.27 1.88 8.46L4.88 9.42L11.78 5.05L6.52 9.95L6.32 13.12C6.32 13.12 6.76 13.12 7.12 12.78L8.88 11.1L11.82 13.28C12.36 13.62 12.92 13.38 13.08 12.72L14.9 3.22C15.04 2.55 14.68 2.26 14.2 2.45Z"
        fill={inverted ? "#5BC0F8" : "#229ED9"}
      />
    </svg>
  );
}

function KhqrWordmark({ label }: { label: string }) {
  return (
    <svg
      width="58"
      height="16"
      viewBox="0 0 92 24"
      fill="none"
      aria-label={label}
      className="block h-[15px] w-auto"
    >
      {/* K */}
      <path
        d="M5 4H8.6V10.8L15.4 4H20L12.4 11.6L20.4 20H15.6L9.8 13.7L8.6 14.9V20H5V4Z"
        fill="#FFFFFF"
      />
      {/* H */}
      <path
        d="M24 4H27.6V10.4H35.4V4H39V20H35.4V13.6H27.6V20H24V4Z"
        fill="#FFFFFF"
      />
      {/* Stylized Q square */}
      <rect
        x="44"
        y="4.5"
        width="15"
        height="15"
        rx="2.6"
        stroke="#FFFFFF"
        strokeWidth="3.2"
      />
      <rect x="49.2" y="9.7" width="4.6" height="4.6" rx="0.8" fill="#FFFFFF" />
      <path
        d="M56.4 16.8L61.2 21.5"
        stroke="#FFFFFF"
        strokeWidth="3.1"
        strokeLinecap="round"
      />
      {/* Stylized R */}
      <path
        d="M66.5 20V11.2C66.5 7.2 69.4 4.5 73.6 4.5C77.5 4.5 80.5 6.8 81.2 10.4H77.4C76.9 8.7 75.5 7.7 73.6 7.7C71.3 7.7 70 9.1 70 11.4V20H66.5Z"
        fill="#FFFFFF"
      />
      <path
        d="M73.5 13.6L81.4 20"
        stroke="#FFFFFF"
        strokeWidth="3.2"
        strokeLinecap="round"
      />
    </svg>
  );
}

function KhqrVectorMatrix() {
  return (
    <svg
      width="164"
      height="164"
      viewBox="0 0 33 33"
      fill="none"
      aria-hidden="true"
      className="block h-[158px] w-[158px] xl:h-[168px] xl:w-[168px]"
    >
      <rect width="33" height="33" fill="#FFFFFF" />
      {/* Crisp QR modules */}
      <g shapeRendering="crispEdges">
        {/* Top-Left Finder Pattern */}
        <rect x="1" y="1" width="7" height="7" fill="#0D0D10" />
        <rect x="2" y="2" width="5" height="5" fill="#FFFFFF" />
        <rect x="3" y="3" width="3" height="3" fill="#0D0D10" />
        {/* Top-Right Finder Pattern */}
        <rect x="25" y="1" width="7" height="7" fill="#0D0D10" />
        <rect x="26" y="2" width="5" height="5" fill="#FFFFFF" />
        <rect x="27" y="3" width="3" height="3" fill="#0D0D10" />
        {/* Bottom-Left Finder Pattern */}
        <rect x="1" y="25" width="7" height="7" fill="#0D0D10" />
        <rect x="2" y="26" width="5" height="5" fill="#FFFFFF" />
        <rect x="3" y="27" width="3" height="3" fill="#0D0D10" />
        {/* Bottom-Right Alignment Pattern */}
        <rect x="23" y="23" width="5" height="5" fill="#0D0D10" />
        <rect x="24" y="24" width="3" height="3" fill="#FFFFFF" />
        <rect x="25" y="25" width="1" height="1" fill="#0D0D10" />
        {/* Dense Non-Payable Sample QR Modules */}
        <path
          fill="#0D0D10"
          d="M10 1h2v1h-2zm3 0h2v2h-2zm4 0h1v2h-1zm3 0h3v1h-3zM9 3h2v2H9zm4 1h2v1h-2zm4-1h2v2h-2zm4 0h2v2h-2zM10 6h1v2h-1zm3 0h3v1h-3zm5 0h2v2h-2zm4 1h1v2h-1zM1 9h2v2H1zm4 0h3v1H5zm4 0h2v2H9zm4-1h2v2h-2zm5 1h2v1h-2zm4 0h2v2h-2zm4 0h2v2h-2zm4 0h2v1h-2zM2 12h2v2H2zm4-1h2v2H6zm4 1h1v2h-1zm12 0h2v2h-2zm4-1h3v1h-3zm4 1h2v2h-2zM1 15h3v2H1zm5 0h2v1H6zm3 0h2v2H9zm13 0h2v2h-2zm4 0h2v1h-2zm3 0h3v2h-3zM2 18h2v2H2zm4 0h2v2H6zm4-1h1v2h-1zm12 1h2v2h-2zm4-1h2v2h-2zm4 1h2v2h-2zM1 21h2v2H1zm4 0h2v1H5zm4 0h2v2H9zm4 1h2v1h-2zm4-1h2v2h-2zm4 0h1v2h-1zm9 0h2v2h-2zM10 24h2v2h-2zm4 0h2v1h-2zm3 0h2v2h-2zm3 1h2v2h-2zm9-1h2v2h-2zM10 27h2v2h-2zm4-1h3v2h-3zm5 1h2v2h-2zm10 0h2v2h-2zM9 30h2v2H9zm4 0h2v2h-2zm4-1h2v3h-2zm4 1h3v2h-3zm5 0h2v2h-2zm4-1h2v3h-2z"
        />
      </g>
      {/* Official Red Circular Bakong Lotus Center Emblem */}
      <circle cx="16.5" cy="16.5" r="4.6" fill="#FFFFFF" />
      <circle cx="16.5" cy="16.5" r="3.8" fill="#E1232E" />
      <path
        d="M16.5 13.7L17.4 14.9L18.9 14.9L18.6 16.3L19.4 17.5L18.0 18.0L17.5 19.3L16.5 18.6L15.5 19.3L15.0 18.0L13.6 17.5L14.4 16.3L14.1 14.9L15.6 14.9L16.5 13.7Z"
        stroke="#FFFFFF"
        strokeWidth="0.65"
        strokeLinejoin="round"
        fill="none"
      />
      <circle cx="16.5" cy="16.5" r="1.05" stroke="#FFFFFF" strokeWidth="0.65" fill="none" />
    </svg>
  );
}
