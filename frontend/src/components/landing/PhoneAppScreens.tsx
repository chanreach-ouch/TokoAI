"use client";

import { useState } from "react";
import Image from "next/image";
import { PHONE_STORY_COPY } from "./phone-story-data";
import type { LandingLang, PhoneChapterIndex } from "./types";

export interface PhoneAppScreensProps {
  lang: LandingLang;
  activeChapter: PhoneChapterIndex;
  obsidianMix: number;
}

type ShirtSize = "M" | "L" | "XL";

const SHIRT_SIZES: readonly ShirtSize[] = ["M", "L", "XL"] as const;

function formatStockForSize(baseStock: string, size: ShirtSize): string {
  if (size === "L") {
    return baseStock;
  }
  const enCount = size === "M" ? "4" : "2";
  const khCount = size === "M" ? "៤" : "២";
  return baseStock
    .replace("7", enCount)
    .replace("៧", khCount)
    .replace(/\bL\b/g, size)
    .replace("(L)", `(${size})`);
}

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
  obsidianMix,
}: PhoneAppScreensProps) {
  const [selectedSize, setSelectedSize] = useState<ShirtSize>("L");
  const [khqrPreviewChecked, setKhqrPreviewChecked] = useState(false);
  const [aiPaused, setAiPaused] = useState(true);

  const s = PHONE_STORY_COPY[lang].screen;
  const isKh = lang === "kh";
  const khClass = isKh ? "font-khmer leading-relaxed" : "font-display";
  const isDarkSurface = obsidianMix > 0.55 || activeChapter === 3;
  const activeStockText = formatStockForSize(s.stockCount, selectedSize);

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
          CHAPTER 0 — Hero Incoming TikTok DM
         ================================================================= */}
      <div
        aria-hidden={activeChapter !== 0}
        className={`absolute inset-0 flex flex-col bg-white px-3.5 pb-[20px] pt-[44px] text-[#0D0D10] transition-all duration-300 toko-ease ${getPaneTransitionClass(
          0,
          activeChapter,
        )}`}
      >
        {/* Thread Header */}
        <div className="mb-2.5 flex items-center justify-between border-b border-black/[0.07] pb-2.5">
          <div className="flex min-w-0 items-center gap-2">
            <div className="grid h-7 w-7 shrink-0 place-items-center rounded-full bg-[#111215] font-display text-[11px] font-semibold text-white">
              S
            </div>
            <div className="min-w-0">
              <div className="truncate font-display text-[11.5px] font-semibold leading-tight text-[#0D0D10]">
                {s.buyerHandle}
              </div>
              <div
                className={`mt-0.5 flex items-center gap-1 text-[9.5px] text-[#646975] ${khClass}`}
              >
                <span className="h-1.5 w-1.5 shrink-0 rounded-full bg-[#00897B]" />
                <span className="truncate">{s.buyerActive}</span>
              </div>
            </div>
          </div>
          <span className="shrink-0 rounded-full bg-[#F2F3F6] px-2 py-0.5 font-display text-[9.5px] font-semibold text-[#1D1D1F]">
            {s.channelBadge}
          </span>
        </div>

        {/* Timestamp */}
        <div
          className={`mb-2.5 text-center text-[9.5px] font-medium tabular-nums text-[#8A8F9B] ${khClass}`}
        >
          {s.timestamp}
        </div>

        {/* Replied-to-Post Mini Card */}
        <div className="mb-2.5 flex max-w-[88%] items-center gap-2.5 rounded-xl border border-black/[0.06] bg-[#F7F8FA] p-2">
          <Image
            src="/images/landing/streetwear-tee.png"
            alt={s.productName}
            width={96}
            height={96}
            unoptimized
            className="h-9 w-9 shrink-0 rounded-lg border border-black/[0.06] bg-[#EAECEF] object-cover"
          />
          <div className="min-w-0">
            <div className={`text-[9px] font-medium text-[#757A87] ${khClass}`}>
              {s.repliedToLabel}
            </div>
            <div className="truncate text-[10.5px] font-semibold text-[#0D0D10]">
              {s.productName}
            </div>
          </div>
        </div>

        {/* Incoming Buyer DM Bubble */}
        <div className="mb-3 max-w-[88%] self-start rounded-[16px] rounded-bl-[5px] bg-[#F1F2F6] px-3 py-2 text-[11.5px] leading-[1.45] text-[#0D0D10]">
          {s.buyerMessage}
        </div>

        {/* Live Intent + Saved Catalog Preview Chip */}
        <div className="mb-3 rounded-2xl border border-black/[0.08] bg-[#F8F9FB] p-2.5 shadow-[0_4px_14px_rgba(13,13,16,0.04)]">
          <div className="mb-2 flex items-center justify-between gap-1.5">
            <div className="flex min-w-0 items-center gap-1.5">
              <span className="h-1.5 w-1.5 shrink-0 rounded-full bg-[#00897B]" />
              <span
                className={`truncate text-[9px] font-semibold tracking-[0.01em] text-[#4B505C] ${khClass}`}
              >
                {isKh ? "រកឃើញ · បញ្ជីទំនិញ" : "Matched"}
              </span>
            </div>
            <span
              className={`shrink-0 rounded-full bg-[#00897B]/10 px-2 py-0.5 text-[9px] font-semibold tabular-nums text-[#00695C] ${khClass}`}
            >
              {s.stockCount}
            </span>
          </div>

          <div className="flex items-center gap-2">
            <Image
              src="/images/landing/streetwear-tee.png"
              alt={s.productName}
              width={96}
              height={96}
              unoptimized
              className="h-9 w-9 shrink-0 rounded-lg border border-black/[0.06] bg-white object-cover"
            />
            <div className="min-w-0 flex-1">
              <div className="truncate text-[10.5px] font-semibold leading-tight text-[#0D0D10]">
                {s.productName}
              </div>
              <div className="mt-0.5 flex items-center gap-1.5 text-[9.5px] text-[#646975]">
                <span className="font-bold tabular-nums text-[#0D0D10]">
                  {s.productPrice}
                </span>
                <span aria-hidden="true" className="text-[#C2C6D0]">
                  ·
                </span>
                <span className="truncate">{s.productSku}</span>
              </div>
            </div>
          </div>

          <div className="mt-2 flex flex-wrap items-center gap-1 border-t border-black/[0.06] pt-2">
            <span
              className={`rounded-full border border-black/[0.07] bg-white px-2 py-0.5 text-[8.5px] font-medium text-[#4B505C] ${khClass}`}
            >
              {isKh ? "សួរទំហំ: L" : "Intent: Size L"}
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
          <span className="shrink-0 rounded-full bg-[#F2F3F6] px-2 py-0.5 text-[9px] font-semibold text-[#1D1D1F]">
            {s.channelBadge}
          </span>
        </div>

        {/* Compact Buyer Prompt */}
        <div className="mb-2 max-w-[90%] self-start rounded-[14px] rounded-bl-[4px] bg-[#F1F2F6] px-2.5 py-1.5 text-[10.5px] leading-[1.38] text-[#1D1D1F]">
          {s.buyerMessage}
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
              src="/images/landing/streetwear-tee.png"
              alt={s.productName}
              width={96}
              height={96}
              unoptimized
              className="h-12 w-12 shrink-0 rounded-xl border border-black/[0.06] bg-[#F3F4F6] object-cover"
            />
            <div className="min-w-0 flex-1">
              <div className="truncate text-[11px] font-semibold leading-tight text-[#0D0D10]">
                {s.productName}
              </div>
              <div className="mt-0.5 text-[9.5px] font-medium tracking-[0.02em] text-[#7A7F8C]">
                {s.productSku}
              </div>
              <div className="mt-1 text-[13px] font-bold tabular-nums leading-none text-[#0D0D10]">
                {s.productPrice}
              </div>
            </div>
          </div>

          {/* Interactive Size Selector Pills */}
          <div className="mt-2.5 flex items-center justify-between border-t border-black/[0.06] pt-2">
            <span className={`text-[9.5px] font-medium text-[#646975] ${khClass}`}>
              {s.sizeLabel}
            </span>
            <div className="flex items-center gap-1.5" role="group" aria-label={s.sizeLabel}>
              {SHIRT_SIZES.map((size) => {
                const isSelected = selectedSize === size;
                return (
                  <button
                    key={size}
                    type="button"
                    tabIndex={activeChapter === 1 ? 0 : -1}
                    aria-pressed={isSelected}
                    onClick={() => setSelectedSize(size)}
                    className={`min-w-[28px] cursor-pointer rounded-full px-2 py-0.5 text-[10px] font-semibold transition-colors ${
                      isSelected
                        ? "bg-[#111215] text-white"
                        : "border border-black/[0.1] bg-[#F6F7F9] text-[#454954] hover:border-black/25 hover:text-[#0D0D10]"
                    }`}
                  >
                    {size}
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
          <div className="font-khmer max-w-[94%] rounded-[16px] rounded-br-[5px] bg-[#111215] px-3 py-2 text-[10.5px] leading-relaxed text-white">
            {s.aiReplyKhmer}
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
              <KhqrWordmark />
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
                {s.khqrRecipient.toUpperCase()}
              </div>
              <div className="mt-0.5 flex items-baseline justify-between gap-2">
                <div className="flex items-baseline gap-1">
                  <span className="font-display text-[18px] font-bold tracking-[-0.03em] tabular-nums leading-none text-[#0D0D10]">
                    {s.productPrice}
                  </span>
                  <span className="font-display text-[9.5px] font-semibold text-[#5C606B]">
                    USD
                  </span>
                </div>
                <span
                  className={`truncate text-[9px] font-medium text-[#7B808E] ${khClass}`}
                >
                  {s.khqrOrderRef.replace("(L)", `(${selectedSize})`)}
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
          <span className="shrink-0 rounded-full border border-white/[0.1] bg-[#1C1E24] px-2 py-0.5 text-[9px] font-semibold text-[#D6D9E2]">
            {s.channelBadge}
          </span>
        </div>

        {/* Interactive Pause AI / Human Takeover Toggle Card */}
        <button
          type="button"
          role="switch"
          aria-checked={aiPaused}
          tabIndex={activeChapter === 3 ? 0 : -1}
          onClick={() => setAiPaused((prev) => !prev)}
          className={`mb-2.5 flex w-full cursor-pointer items-center justify-between gap-2.5 rounded-2xl border px-3 py-2.5 text-left transition-colors ${
            aiPaused
              ? "border-[#14B8A6]/35 bg-[#00897B]/[0.14] hover:bg-[#00897B]/[0.2]"
              : "border-white/[0.12] bg-[#1B1D23] hover:bg-[#22252D]"
          }`}
        >
          <div className="min-w-0">
            <div className="flex items-center gap-1.5">
              <span
                className={`h-2 w-2 shrink-0 rounded-full transition-colors ${
                  aiPaused ? "bg-[#5EEAD4]" : "bg-[#9499A8]"
                }`}
              />
              <span
                className={`truncate text-[10.5px] font-semibold ${khClass} ${
                  aiPaused ? "text-[#ECFDF5]" : "text-[#F5F5F7]"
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

          {/* Tactile Switch Track */}
          <span
            aria-hidden="true"
            className={`relative h-[20px] w-[36px] shrink-0 rounded-full transition-colors ${
              aiPaused ? "bg-[#00897B]" : "bg-white/20"
            }`}
          >
            <span
              className={`absolute top-[2px] h-[16px] w-[16px] rounded-full bg-white shadow-sm transition-transform duration-200 ${
                aiPaused ? "translate-x-[18px]" : "translate-x-[2px]"
              }`}
            />
          </span>
        </button>

        {/* Manual Handover / COD Pending Fulfillment Chip */}
        <div className="mb-3 flex items-center gap-2.5 rounded-xl border border-white/[0.08] bg-[#1A1C22] p-2">
          <Image
            src="/images/landing/streetwear-tee.png"
            alt={s.productName}
            width={96}
            height={96}
            unoptimized
            className="h-9 w-9 shrink-0 rounded-lg border border-white/[0.08] bg-[#252832] object-cover"
          />
          <div className="min-w-0 flex-1">
            <div className="flex items-center justify-between gap-1.5">
              <span className="truncate text-[10px] font-semibold text-[#F5F5F7]">
                {s.productName}
              </span>
              <span className="shrink-0 text-[10px] font-semibold tabular-nums text-[#D5D8E2]">
                {s.productPrice}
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
          <div className="font-khmer max-w-[92%] rounded-[16px] rounded-bl-[5px] border border-white/[0.08] bg-[#1C1E26] px-3 py-2 text-[10.5px] leading-relaxed text-[#E9ECF4]">
            អរគុណបង! យក size L ១ អាវ លេខ 012 884 921 បឹងកេងកង
          </div>
        </div>

        {/* Owner's Natural Spoken Khmer Reply */}
        <div className="flex flex-col items-end">
          <span
            className={`mb-1 text-[9px] font-medium text-[#9499A8] ${khClass}`}
          >
            {s.ownerReplyTag}
          </span>
          <div className="font-khmer max-w-[94%] rounded-[16px] rounded-br-[5px] bg-[#F5F5F7] px-3 py-2 text-[10.5px] leading-relaxed text-[#0D0D10]">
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

function KhqrWordmark() {
  return (
    <svg
      width="58"
      height="16"
      viewBox="0 0 92 24"
      fill="none"
      aria-label="KHQR"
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
