"use client";

import { useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { ArrowRight, Plus, ShieldCheck } from "lucide-react";
import type { LandingLang } from "./types";
import { TokoLogo } from "./TokoLogo";
import { useInViewOnce } from "./motion-hooks";
import {
  LANDING_SECTIONS_COPY,
  type DeckCardTab,
  type LandingSectionsCopy,
} from "./landing-content";

type DeckId = DeckCardTab["id"];

function KhmeringlishCardBody({
  card,
  lang,
}: {
  card: LandingSectionsCopy["capabilities"]["khmeringlishCard"];
  lang: LandingLang;
}) {
  const khClass = lang === "kh" ? "font-khmer leading-relaxed" : "";

  return (
    <div className="flex h-full flex-col justify-between p-5 sm:p-6">
      <div>
        <div className="flex items-center justify-between gap-2 text-xs">
          <span className={`font-medium text-[#6E6E73] ${khClass}`}>
            {card.eyebrow}
          </span>
          <span className="font-medium text-[#86868B]">{card.buyerHandle}</span>
        </div>

        {/* Buyer Khmeringlish DM bubble */}
        <div className="mt-4 rounded-2xl rounded-tl-md bg-[#1D1D1F] px-4 py-3 text-sm font-medium leading-[1.5] text-[#F5F5F7]">
          &ldquo;{card.buyerMessage}&rdquo;
        </div>

        {/* Matched studio product card */}
        <div className="mt-3.5 flex items-center gap-3.5 rounded-2xl border border-black/[0.08] bg-[#F6F7F9] p-3">
          <div className="relative h-16 w-16 shrink-0 overflow-hidden rounded-xl border border-black/[0.06] bg-white">
            <Image
              src={card.productImage}
              alt={card.productName}
              width={96}
              height={96}
              unoptimized
              className="h-full w-full object-cover"
            />
          </div>
          <div className="min-w-0 flex-1">
            <span
              className={`inline-block text-[11px] font-medium text-[#86868B] ${khClass}`}
            >
              {card.catalogBadge}
            </span>
            <p className="truncate text-sm font-semibold tracking-[-0.015em] text-[#1D1D1F]">
              {card.productName}
            </p>
            <div className="mt-0.5 flex items-center gap-2 text-xs">
              <span className="font-semibold tabular-nums text-[#1D1D1F]">
                {card.price}
              </span>
              <span className="text-[#86868B]" aria-hidden="true">
                ·
              </span>
              <span className={`font-medium text-[#00897B] ${khClass}`}>
                {card.stock}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Natural spoken Khmer reply */}
      <div className="mt-4 rounded-2xl border border-[#00897B]/20 bg-[#00897B]/[0.05] px-4 py-3.5">
        <div className="flex items-center gap-1.5 text-[11px] font-medium text-[#00897B]">
          <span
            className="h-1.5 w-1.5 rounded-full bg-[#00897B]"
            aria-hidden="true"
          />
          <span className={khClass}>{card.replyLabel}</span>
        </div>
        <p className="mt-1.5 font-khmer text-[13px] sm:text-sm leading-relaxed text-[#1D1D1F]">
          &ldquo;{card.replyMessage}&rdquo;
        </p>
      </div>
    </div>
  );
}

function KhqrCardBody({
  card,
  lang,
}: {
  card: LandingSectionsCopy["capabilities"]["khqrCard"];
  lang: LandingLang;
}) {
  const khClass = lang === "kh" ? "font-khmer leading-relaxed" : "";

  return (
    <div className="flex h-full flex-col justify-between overflow-hidden rounded-[26px]">
      <div>
        {/* Official KHQR Crimson Red Header with Angled Right-Corner Notch */}
        <div className="relative flex items-center justify-between gap-2 bg-[#E1232E] px-5 sm:px-6 py-4 text-white">
          <div className="min-w-0">
            <p className={`text-xs font-medium text-white/85 ${khClass}`}>
              {card.headerTag}
            </p>
            <p
              className={`mt-0.5 truncate text-sm font-semibold tracking-[-0.01em] ${khClass}`}
            >
              {card.orderNumber}
            </p>
          </div>
          <span className="shrink-0 rounded-full bg-white/15 px-3 py-1 font-display text-[11px] font-bold tracking-[0.06em] text-white">
            KHQR
          </span>
          <svg
            aria-hidden="true"
            viewBox="0 0 28 24"
            fill="none"
            className="pointer-events-none absolute -bottom-[19px] right-0 h-[20px] w-[24px]"
          >
            <path d="M0 0H28V24L0 0Z" fill="#E1232E" />
          </svg>
        </div>

        {/* Item + Amount */}
        <div className="px-5 sm:px-6 pt-5">
          <div className="flex items-center justify-between gap-3">
            <div className="flex items-center gap-3 min-w-0">
              <div className="relative h-12 w-12 shrink-0 overflow-hidden rounded-xl border border-black/[0.08] bg-[#F6F7F9]">
                <Image
                  src={card.productImage}
                  alt={card.productName}
                  width={72}
                  height={72}
                  unoptimized
                  className="h-full w-full object-cover"
                />
              </div>
              <div className="min-w-0">
                <p className="truncate text-sm font-semibold tracking-[-0.015em] text-[#1D1D1F]">
                  {card.productName}
                </p>
                <p
                  className={`truncate py-0.5 text-xs text-[#6E6E73] ${khClass}`}
                >
                  {card.qtyLabel}
                </p>
              </div>
            </div>

            <div className="shrink-0 text-right">
              <p className="font-display text-lg font-semibold tracking-[-0.025em] tabular-nums text-[#1D1D1F]">
                {card.amount}
              </p>
              <p className="text-[11px] font-medium text-[#86868B]">
                {card.currency}
              </p>
            </div>
          </div>

          {/* Structured spec hairlines */}
          <div className="mt-5 border-t border-black/[0.08]">
            <div className="flex items-center justify-between gap-3 border-b border-black/[0.08] py-3 text-xs sm:text-[13px]">
              <span className={`text-[#6E6E73] ${khClass}`}>
                {card.formatLabel}
              </span>
              <span className="font-medium tabular-nums text-[#1D1D1F]">
                {card.formatValue}
              </span>
            </div>
            <div className="flex items-center justify-between gap-3 border-b border-black/[0.08] py-3 text-xs sm:text-[13px]">
              <span className={`shrink-0 text-[#6E6E73] ${khClass}`}>
                {card.checkLabel}
              </span>
              <span
                className={`inline-flex items-center gap-1.5 font-medium text-[#00897B] text-right ${khClass}`}
              >
                <ShieldCheck
                  size={14}
                  aria-hidden="true"
                  className="shrink-0"
                />
                <span>{card.checkValue}</span>
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Calm truth note */}
      <div className="px-5 sm:px-6 pb-5 sm:pb-6 pt-4">
        <p
          className={`rounded-xl bg-[#F6F7F9] px-3.5 py-2.5 text-xs text-[#6E6E73] ${
            lang === "kh" ? "font-khmer leading-relaxed" : "leading-[1.5]"
          }`}
        >
          {card.footnote}
        </p>
      </div>
    </div>
  );
}

function TakeoverCardBody({
  card,
  lang,
}: {
  card: LandingSectionsCopy["capabilities"]["takeoverCard"];
  lang: LandingLang;
}) {
  const khClass = lang === "kh" ? "font-khmer leading-relaxed" : "";

  return (
    <div className="flex h-full flex-col justify-between p-5 sm:p-6">
      <div>
        {/* Inbox thread header with crimson AI paused pill */}
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2.5">
            <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[#1D1D1F] text-xs font-semibold text-white">
              {card.buyerInitials}
            </span>
            <span className="text-sm font-semibold tracking-[-0.015em] text-[#1D1D1F]">
              {card.buyerHandle}
            </span>
          </div>

          <span
            className={`inline-flex items-center gap-1.5 rounded-full bg-[#FEE2E2] px-3 py-1 text-[11px] font-medium text-[#B91C1C] ${khClass}`}
          >
            <span
              className="h-1.5 w-1.5 rounded-full bg-[#DC2626]"
              aria-hidden="true"
            />
            {card.statusPill}
          </span>
        </div>

        {/* Thread item context strip */}
        <div className="mt-3.5 flex items-center gap-3 rounded-2xl border border-black/[0.08] bg-[#F6F7F9] p-2.5">
          <div className="relative h-11 w-11 shrink-0 overflow-hidden rounded-xl border border-black/[0.06] bg-white">
            <Image
              src={card.productImage}
              alt={card.productName}
              width={64}
              height={64}
              unoptimized
              className="h-full w-full object-cover"
            />
          </div>
          <div className="min-w-0 flex-1">
            <p className="truncate text-xs sm:text-[13px] font-semibold tracking-[-0.015em] text-[#1D1D1F]">
              {card.productName}
            </p>
            <p className={`truncate py-0.5 text-[11px] text-[#6E6E73] ${khClass}`}>
              {card.productMeta}
            </p>
          </div>
        </div>

        {/* Manual staff Khmer reply */}
        <div className="mt-3 rounded-2xl bg-[#1D1D1F] px-4 py-3.5 text-[#F5F5F7]">
          <p className={`text-[11px] font-medium text-[#A1A1AA] ${khClass}`}>
            {card.staffTag}
          </p>
          <p className="mt-1 font-khmer text-[13px] sm:text-sm leading-relaxed text-[#F5F5F7]">
            &ldquo;{card.staffMessage}&rdquo;
          </p>
        </div>
      </div>

      {/* Compact Owner vs Staff Role Summary */}
      <div className="mt-3.5 grid grid-cols-2 gap-2.5">
        <div className="rounded-2xl border border-black/[0.08] bg-[#F6F7F9] p-3">
          <p className={`text-xs font-semibold text-[#1D1D1F] ${khClass}`}>
            {card.ownerRole}
          </p>
          <p
            className={`mt-1 text-xs text-[#6E6E73] ${
              lang === "kh" ? "font-khmer leading-relaxed" : "leading-[1.45]"
            }`}
          >
            {card.ownerScope}
          </p>
        </div>
        <div className="rounded-2xl border border-black/[0.08] bg-[#F6F7F9] p-3">
          <p className={`text-xs font-semibold text-[#1D1D1F] ${khClass}`}>
            {card.staffRole}
          </p>
          <p
            className={`mt-1 text-xs text-[#6E6E73] ${
              lang === "kh" ? "font-khmer leading-relaxed" : "leading-[1.45]"
            }`}
          >
            {card.staffScope}
          </p>
        </div>
      </div>
    </div>
  );
}

export function LandingSections({ lang }: { lang: LandingLang }) {
  const [activeDeck, setActiveDeck] = useState<number>(0);
  const [openFaqId, setOpenFaqId] = useState<string | null>("khmer-chat");

  const { ref: deckRef, visible: deckVisible } =
    useInViewOnce<HTMLDivElement>(0.15);

  const copy = LANDING_SECTIONS_COPY[lang];
  const capabilitiesIndexLabel =
    lang === "kh" ? "០៧ / សមត្ថភាព" : "07 / Capabilities";
  const faqsIndexLabel = lang === "kh" ? "០៨ / សំណួរញឹកញាប់" : "08 / Questions";
  const khClass = lang === "kh" ? "font-khmer leading-relaxed" : "";

  const deckOrder: readonly DeckId[] = ["khmeringlish", "khqr", "takeover"];

  const renderCardContent = (id: DeckId) => {
    if (id === "khmeringlish") {
      return (
        <KhmeringlishCardBody
          card={copy.capabilities.khmeringlishCard}
          lang={lang}
        />
      );
    }
    if (id === "khqr") {
      return <KhqrCardBody card={copy.capabilities.khqrCard} lang={lang} />;
    }
    return (
      <TakeoverCardBody card={copy.capabilities.takeoverCard} lang={lang} />
    );
  };

  return (
    <>
      {/* Band 1: Interactive 3D Fanned Commerce Deck */}
      <section
        id="capabilities"
        className="bg-[#F7F7F9] py-24 sm:py-32 border-t border-black/[0.08] overflow-x-clip scroll-mt-16"
      >
        <div className="mx-auto max-w-6xl px-4 sm:px-6">
          <div className="mx-auto max-w-3xl text-center">
            <p
              className={`mb-5 text-xs font-medium text-[#6E6E73] ${
                lang === "kh"
                  ? "font-khmer leading-relaxed tracking-normal"
                  : "font-display tracking-[0.04em] tabular-nums"
              }`}
            >
              {capabilitiesIndexLabel}
            </p>

            <h2
              className={`text-[#1D1D1F] ${
                lang === "kh"
                  ? "font-khmer text-[2rem] sm:text-[2.65rem] lg:text-[3.1rem] font-semibold leading-[1.35] tracking-normal"
                  : "font-display text-[2.625rem] sm:text-[3.25rem] lg:text-[3.625rem] font-bold tracking-[-0.04em] leading-[0.98]"
              }`}
            >
              {copy.capabilities.headingPrefix}
              <span className="text-[#00897B]">
                {copy.capabilities.headingAccent}
              </span>
              {copy.capabilities.headingSuffix}
            </h2>

            <p
              className={`mx-auto mt-5 max-w-2xl text-base sm:text-[1.0625rem] text-[#6E6E73] ${
                lang === "kh" ? "font-khmer leading-relaxed" : "leading-[1.6]"
              }`}
            >
              {copy.capabilities.subtitle}
            </p>

            {/* Clean 3-pill selector */}
            <div className="mt-9 inline-flex flex-wrap items-center justify-center gap-1.5 rounded-[24px] sm:rounded-full border border-black/[0.08] bg-white p-1.5 shadow-2xs">
              {copy.capabilities.tabs.map((tab, index) => {
                const isSelected = activeDeck === index;
                return (
                  <button
                    key={tab.id}
                    type="button"
                    aria-pressed={isSelected}
                    onClick={() => setActiveDeck(index)}
                    className={`min-h-10 rounded-full px-4 sm:px-5 text-xs sm:text-[13px] font-medium transition-all duration-300 toko-ease focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] ${
                      isSelected
                        ? "bg-[#1D1D1F] text-white shadow-xs"
                        : "text-[#6E6E73] hover:text-[#1D1D1F] hover:bg-black/[0.04]"
                    } ${khClass}`}
                  >
                    {tab.label}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Interactive 3D Fanned Card Stage */}
          <div
            ref={deckRef}
            className={`mt-12 sm:mt-14 transition-[opacity,transform] duration-700 toko-ease ${
              deckVisible
                ? "opacity-100 translate-y-0"
                : "opacity-0 translate-y-5"
            }`}
          >
            {/* Desktop & Tablet 3D Overlapping Fan */}
            <div
              className="relative mx-auto hidden md:flex h-[480px] lg:h-[492px] items-center justify-center"
              style={{ perspective: "1400px" }}
            >
              {deckOrder.map((deckId, index) => {
                const diff = (index - activeDeck + 3) % 3;
                const slot = diff === 0 ? 0 : diff === 1 ? 1 : -1;
                const isCenter = slot === 0;
                const tabLabel = copy.capabilities.tabs[index]?.label ?? deckId;

                const positionClasses =
                  slot === 0
                    ? "translate-x-0 translate-y-0 rotate-0 scale-100 z-20 opacity-100 border-black/15 shadow-[0_32px_70px_-24px_rgba(0,0,0,0.22)]"
                    : slot === -1
                      ? "-translate-x-[178px] lg:-translate-x-[272px] translate-y-5 -rotate-6 scale-[0.9] z-10 opacity-75 hover:opacity-95 hover:border-black/15 border-black/[0.08] shadow-[0_18px_40px_-20px_rgba(0,0,0,0.16)]"
                      : "translate-x-[178px] lg:translate-x-[272px] translate-y-5 rotate-6 scale-[0.9] z-10 opacity-75 hover:opacity-95 hover:border-black/15 border-black/[0.08] shadow-[0_18px_40px_-20px_rgba(0,0,0,0.16)]";

                return (
                  <button
                    key={deckId}
                    type="button"
                    onClick={() => setActiveDeck(index)}
                    aria-pressed={isCenter}
                    aria-label={tabLabel}
                    className={`absolute h-[436px] lg:h-[448px] w-[364px] lg:w-[416px] cursor-pointer rounded-[28px] border bg-white text-left transition-[transform,opacity,box-shadow,border-color] duration-500 toko-ease focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] ${positionClasses}`}
                  >
                    {renderCardContent(deckId)}
                  </button>
                );
              })}
            </div>

            {/* Mobile Focused Card */}
            <div className="md:hidden">
              <div
                key={deckOrder[activeDeck]}
                className="toko-msg-enter mx-auto max-w-md rounded-[26px] border border-black/[0.09] bg-white shadow-[0_20px_50px_-24px_rgba(0,0,0,0.18)]"
              >
                {renderCardContent(deckOrder[activeDeck] ?? "khmeringlish")}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Band 2: Smooth Hairline FAQs */}
      <section
        id="faqs"
        className="bg-white py-24 sm:py-32 border-t border-black/[0.08] scroll-mt-16"
      >
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-12 items-start">
            <div className="lg:col-span-4 lg:sticky lg:top-24">
              <p
                className={`mb-4 text-xs font-medium text-[#6E6E73] ${
                  lang === "kh"
                    ? "font-khmer leading-relaxed tracking-normal"
                    : "font-display tracking-[0.04em] tabular-nums"
                }`}
              >
                {faqsIndexLabel}
              </p>

              <h2
                className={`text-[#1D1D1F] ${
                  lang === "kh"
                    ? "font-khmer text-[1.9rem] sm:text-[2.35rem] font-semibold leading-[1.35] tracking-normal"
                    : "font-display text-[2.375rem] sm:text-[2.85rem] lg:text-[3.125rem] font-bold tracking-[-0.04em] leading-[0.98]"
                }`}
              >
                {copy.faqs.heading}
              </h2>
              <p
                className={`mt-4 text-sm sm:text-base text-[#6E6E73] ${
                  lang === "kh" ? "font-khmer leading-relaxed" : "leading-[1.6]"
                }`}
              >
                {copy.faqs.subtitle}
              </p>
            </div>

            <div className="lg:col-span-8 border-t border-black/[0.08]">
              {copy.faqs.items.map((item) => {
                const isOpen = openFaqId === item.id;
                const answerId = `faq-answer-${item.id}`;

                return (
                  <div
                    key={item.id}
                    className="border-b border-black/[0.08]"
                  >
                    <button
                      type="button"
                      aria-expanded={isOpen}
                      aria-controls={answerId}
                      onClick={() =>
                        setOpenFaqId((prev) =>
                          prev === item.id ? null : item.id,
                        )
                      }
                      className="group flex w-full min-h-16 items-center justify-between gap-5 sm:gap-6 py-5 sm:py-6 text-left focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] rounded-lg"
                    >
                      <span
                        className={`text-base sm:text-[17px] font-medium tracking-[-0.015em] text-[#1D1D1F] group-hover:text-black ${khClass}`}
                      >
                        {item.question}
                      </span>
                      <span
                        aria-hidden="true"
                        className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full border transition-all duration-300 toko-ease ${
                          isOpen
                            ? "rotate-45 border-[#1D1D1F] bg-[#1D1D1F] text-white"
                            : "rotate-0 border-black/[0.08] bg-white text-[#1D1D1F] group-hover:border-black/20"
                        }`}
                      >
                        <Plus size={15} />
                      </span>
                    </button>

                    <div
                      id={answerId}
                      className={`grid transition-[grid-template-rows,opacity] duration-300 toko-ease ${
                        isOpen
                          ? "grid-rows-[1fr] opacity-100"
                          : "grid-rows-[0fr] opacity-0"
                      }`}
                    >
                      <div className="overflow-hidden">
                        <p
                          className={`pb-6 pr-2 sm:pr-8 text-sm sm:text-[15px] text-[#6E6E73] ${
                            lang === "kh"
                              ? "font-khmer leading-relaxed"
                              : "leading-[1.68]"
                          }`}
                        >
                          {item.answer}
                        </p>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </section>

      {/* Band 3: Pure-Black Premotio Kinetic Ticker Finale & Minimal Monochrome Footer */}
      <div className="bg-white pt-4 sm:pt-6">
        <div className="rounded-t-[32px] sm:rounded-t-[44px] lg:rounded-t-[56px] bg-[#000000] text-[#F5F5F7] overflow-hidden shadow-[0_-20px_60px_-24px_rgba(0,0,0,0.3)]">
          {/* Infinite Horizontal Typographic Ticker */}
          <div className="toko-marquee-group border-b border-white/[0.10] pt-5 pb-4 sm:pt-6 sm:pb-4 overflow-hidden select-none">
            <div className="toko-ticker-track flex w-max items-center">
              {[0, 1].map((halfIdx) => (
                <div
                  key={halfIdx}
                  aria-hidden={halfIdx === 1}
                  className="flex shrink-0 items-center"
                >
                  {[0, 1].map((repeatIdx) =>
                    copy.finale.tickerItems.map((label) => (
                      <span
                        key={`${halfIdx}-${repeatIdx}-${label}`}
                        className="inline-flex items-center gap-6 pr-6"
                      >
                        <span
                          className={`text-xs sm:text-[13px] font-medium tracking-[0.01em] text-[#A1A1AA] whitespace-nowrap ${khClass}`}
                        >
                          {label}
                        </span>
                        <span
                          className="h-1 w-1 rounded-full bg-[#5EEAD4]"
                          aria-hidden="true"
                        />
                      </span>
                    )),
                  )}
                </div>
              ))}
            </div>
          </div>

          {/* Monumental Monochrome CTA */}
          <section className="py-24 sm:py-32 px-4 sm:px-6 text-center">
            <div className="mx-auto max-w-4xl">
              <h2
                className={`text-[#F5F5F7] ${
                  lang === "kh"
                    ? "font-khmer text-[2.15rem] sm:text-[3.1rem] lg:text-[3.75rem] font-semibold leading-[1.35] tracking-normal"
                    : "font-display text-[2.75rem] sm:text-[3.75rem] lg:text-[4.5rem] font-bold tracking-[-0.04em] leading-[0.95]"
                }`}
              >
                {copy.finale.headingPrefix}
                <span className="text-[#5EEAD4]">
                  {copy.finale.headingAccent}
                </span>
                {copy.finale.headingSuffix}
              </h2>

              <p
                className={`mx-auto mt-6 max-w-xl text-base sm:text-[1.0625rem] text-[#A1A1AA] ${
                  lang === "kh" ? "font-khmer leading-relaxed" : "leading-[1.6]"
                }`}
              >
                {copy.finale.subtitle}
              </p>

              <div className="mt-9 sm:mt-11 flex flex-col sm:flex-row items-stretch sm:items-center justify-center gap-3 max-w-sm sm:max-w-none mx-auto">
                <Link
                  href="/register"
                  className={`inline-flex min-h-12 items-center justify-center gap-2 rounded-full bg-white px-7 text-sm font-medium text-[#1D1D1F] hover:bg-[#F5F5F7] transition-all duration-300 toko-ease hover:-translate-y-0.5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white ${khClass}`}
                >
                  <span>{copy.finale.primaryCta}</span>
                  <ArrowRight size={15} aria-hidden="true" />
                </Link>

                <Link
                  href="/login"
                  className={`inline-flex min-h-12 items-center justify-center rounded-full border border-white/20 bg-transparent px-7 text-sm font-medium text-[#F5F5F7] hover:bg-white/[0.08] transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white ${khClass}`}
                >
                  {copy.finale.secondaryCta}
                </Link>
              </div>
            </div>
          </section>

          {/* Minimal Monochrome Footer */}
          <footer className="border-t border-white/[0.10] py-10 px-4 sm:px-6">
            <div className="mx-auto max-w-7xl">
              <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
                <Link
                  href="/"
                  className="inline-flex min-h-10 items-center rounded-full focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white"
                >
                  <TokoLogo size="sm" theme="dark" />
                </Link>

                <nav
                  aria-label={copy.footer.navLabel}
                  className={`flex flex-wrap items-center gap-x-6 gap-y-2 text-[13px] text-[#A1A1AA] ${khClass}`}
                >
                  <a
                    href="#walkthrough"
                    className="toko-link-line hover:text-[#F5F5F7] transition-colors"
                  >
                    {copy.footer.links.walkthrough}
                  </a>
                  <a
                    href="#how-it-works"
                    className="toko-link-line hover:text-[#F5F5F7] transition-colors"
                  >
                    {copy.footer.links.howItWorks}
                  </a>
                  <a
                    href="#capabilities"
                    className="toko-link-line hover:text-[#F5F5F7] transition-colors"
                  >
                    {copy.footer.links.capabilities}
                  </a>
                  <a
                    href="#faqs"
                    className="toko-link-line hover:text-[#F5F5F7] transition-colors"
                  >
                    {copy.footer.links.faqs}
                  </a>
                  <Link
                    href="/login"
                    className="toko-link-line hover:text-[#F5F5F7] transition-colors"
                  >
                    {copy.footer.links.signIn}
                  </Link>
                  <Link
                    href="/register"
                    className="toko-link-line text-[#F5F5F7] hover:text-white font-medium transition-colors"
                  >
                    {copy.footer.links.openApp}
                  </Link>
                </nav>
              </div>

              <div className="mt-8 flex flex-col sm:flex-row items-start sm:items-end justify-between gap-4 border-t border-white/[0.08] pt-6 text-xs text-[#86868B]">
                <div className="space-y-1.5">
                  <p
                    className={
                      lang === "kh"
                        ? "font-khmer leading-relaxed tracking-normal"
                        : "leading-[1.5]"
                    }
                  >
                    {copy.footer.previewNote}
                  </p>
                  <p
                    className={`text-[11px] text-[#6E6E73] ${
                      lang === "kh"
                        ? "font-khmer leading-relaxed tracking-normal"
                        : "leading-[1.5]"
                    }`}
                  >
                    {copy.footer.modelCredit}
                  </p>
                </div>
                <p className="shrink-0 font-display tabular-nums text-[#A1A1AA]">
                  {copy.footer.copyright}
                </p>
              </div>
            </div>
          </footer>
        </div>
      </div>
    </>
  );
}
