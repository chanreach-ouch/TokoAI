"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowRight, Plus } from "lucide-react";
import type { LandingLang } from "./types";
import { TokoLogo } from "./TokoLogo";
import { LANDING_SECTIONS_COPY } from "./landing-content";

export function LandingSections({ lang }: { lang: LandingLang }) {
  const [openFaqId, setOpenFaqId] = useState<string | null>("business-types");

  const copy = LANDING_SECTIONS_COPY[lang];
  const isKh = lang === "kh";
  const khClass = isKh ? "font-khmer leading-relaxed tracking-normal" : "";

  return (
    <>
      {/* Section 07: Seamless Obsidian -> Pure-White Rising Editorial FAQs */}
      <section
        id="faqs"
        aria-label={copy.faqs.indexLabel}
        className="relative bg-[#0A0A0C] pt-4 sm:pt-7 lg:pt-10 scroll-mt-28"
      >
        {/* Subtle studio rim light bridging Chapter 6 Obsidian into the rising white sheet */}
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-x-0 top-0 h-28 bg-[radial-gradient(62%_100%_at_50%_100%,rgba(255,255,255,0.08),transparent_72%)]"
        />

        {/* Rising Architectural Pure-White Sheet (no overflow-hidden so lg:sticky works) */}
        <div className="relative rounded-t-[32px] sm:rounded-t-[44px] lg:rounded-t-[56px] bg-white text-[#0D0D10] py-24 sm:py-32 lg:py-36 shadow-[0_-24px_70px_-24px_rgba(0,0,0,0.52)] ring-1 ring-inset ring-black/[0.04]">
          <div className="mx-auto max-w-[1440px] px-6 sm:px-10 lg:px-16">
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 lg:gap-16 items-start">
              {/* Left Sticky Editorial Anchor */}
              <div className="lg:col-span-5 lg:sticky lg:top-28 self-start">
                <p
                  className={`mb-5 text-xs font-medium text-[#5C606B] ${
                    isKh
                      ? "font-khmer leading-relaxed tracking-normal"
                      : "font-display tracking-[0.04em] tabular-nums"
                  }`}
                >
                  {copy.faqs.indexLabel}
                </p>

                <h2
                  className={`text-[#0D0D10] ${
                    isKh
                      ? "font-khmer text-[2.1rem] sm:text-[2.85rem] lg:text-[3.35rem] font-semibold leading-[1.36] tracking-normal"
                      : "font-display text-[2.6rem] sm:text-[3.6rem] lg:text-[4.4rem] font-bold leading-[0.94] tracking-[-0.032em]"
                  }`}
                >
                  {copy.faqs.headingLine1}
                  <br />
                  {copy.faqs.headingLine2Prefix}
                  <span className="text-[#00897B]">
                    {copy.faqs.headingAccent}
                  </span>
                  {copy.faqs.headingSuffix}
                </h2>

                <p
                  className={`mt-6 max-w-md text-[15px] sm:text-base text-[#5C606B] ${
                    isKh
                      ? "font-khmer leading-relaxed tracking-normal"
                      : "leading-[1.65]"
                  }`}
                >
                  {copy.faqs.subtitle}
                </p>

                <div className="mt-8 sm:mt-9">
                  <Link
                    href="/register"
                    className={`group inline-flex min-h-12 items-center gap-2 rounded-full bg-[#0D0D10] px-6 text-sm font-medium text-white hover:bg-black transition-all duration-300 toko-ease hover:-translate-y-0.5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0D0D10] ${khClass}`}
                  >
                    <span>{copy.faqs.ctaLabel}</span>
                    <ArrowRight
                      size={15}
                      aria-hidden="true"
                      className="transition-transform duration-300 toko-ease group-hover:translate-x-0.5"
                    />
                  </Link>
                </div>
              </div>

              {/* Right Razor-Sharp Hairline FAQ Accordion (01-06) */}
              <div className="lg:col-span-7 border-t border-black/[0.10]">
                {copy.faqs.items.map((item, idx) => {
                  const isOpen = openFaqId === item.id;
                  const answerId = `faq-answer-${item.id}`;
                  const rowNumber = String(idx + 1).padStart(2, "0");

                  return (
                    <div
                      key={item.id}
                      className="border-b border-black/[0.10]"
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
                        className="group flex w-full min-h-16 items-center justify-between gap-6 py-7 text-left rounded-lg focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0D0D10]"
                      >
                        <span className="flex items-baseline gap-4 sm:gap-5 min-w-0">
                          <span
                            aria-hidden="true"
                            className={`shrink-0 font-display text-xs font-semibold tabular-nums tracking-[0.04em] transition-colors duration-300 toko-ease ${
                              isOpen
                                ? "text-[#00897B]"
                                : "text-[#86868B] group-hover:text-[#0D0D10]"
                            }`}
                          >
                            {rowNumber}
                          </span>
                          <span
                            className={`text-[17px] sm:text-[19px] font-medium text-[#0D0D10] group-hover:text-black ${
                              isKh
                                ? "font-khmer leading-relaxed tracking-normal"
                                : "tracking-[-0.018em]"
                            }`}
                          >
                            {item.question}
                          </span>
                        </span>

                        <span
                          aria-hidden="true"
                          className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full border transition-all duration-300 toko-ease ${
                            isOpen
                              ? "rotate-45 border-[#0D0D10] bg-[#0D0D10] text-white"
                              : "rotate-0 border-black/[0.14] bg-white text-[#0D0D10] group-hover:border-black/35"
                          }`}
                        >
                          <Plus size={16} />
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
                            className={`pb-7 pl-8 sm:pl-9 pr-2 sm:pr-10 text-[15px] sm:text-base text-[#5C606B] ${
                              isKh
                                ? "font-khmer leading-relaxed tracking-normal"
                                : "leading-[1.7]"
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
        </div>
      </section>

      {/* Monumental Pure-Black #000000 Curtain Finale & Minimal Monochrome Footer */}
      <div className="bg-white pt-4 sm:pt-8">
        <div
          data-dark-band="true"
          className="relative rounded-t-[36px] sm:rounded-t-[52px] lg:rounded-t-[64px] bg-black text-white overflow-hidden shadow-[0_-28px_80px_-28px_rgba(0,0,0,0.36)]"
        >
          {/* Full-Bleed Monochrome Infinite Capability Ticker */}
          <div className="toko-marquee-group relative border-b border-white/[0.10] py-5 sm:py-6 overflow-hidden select-none">
            <div
              aria-hidden="true"
              className="pointer-events-none absolute inset-y-0 left-0 z-10 w-10 sm:w-20 bg-gradient-to-r from-black to-transparent"
            />
            <div
              aria-hidden="true"
              className="pointer-events-none absolute inset-y-0 right-0 z-10 w-10 sm:w-20 bg-gradient-to-l from-black to-transparent"
            />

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
                        className="inline-flex items-center gap-7 pr-7"
                      >
                        <span
                          className={`text-xs sm:text-[13px] font-medium text-[#A1A1AA] whitespace-nowrap ${
                            isKh
                              ? "font-khmer leading-relaxed tracking-normal"
                              : "tracking-[0.015em]"
                          }`}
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

          {/* Monumental Closing Display CTA */}
          <section className="relative mx-auto max-w-[1440px] px-6 sm:px-10 lg:px-16 pt-28 pb-20 sm:pt-32 sm:pb-24 lg:pt-36 lg:pb-28 text-center">
            <div
              aria-hidden="true"
              className="pointer-events-none absolute inset-0"
              style={{
                background:
                  "radial-gradient(56% 58% at 50% 0%, rgba(255,255,255,0.06) 0%, rgba(0,0,0,0) 72%)",
              }}
            />

            <div className="relative mx-auto max-w-5xl">
              <h2
                className={`text-white ${
                  isKh
                    ? "font-khmer text-[2.2rem] sm:text-[3.25rem] lg:text-[4rem] font-semibold leading-[1.36] tracking-normal"
                    : "font-display text-[2.8rem] sm:text-[4.4rem] lg:text-[5.5rem] font-bold leading-[0.92] tracking-[-0.035em]"
                }`}
              >
                <span className="block">{copy.finale.headingLine1}</span>
                <span className="block">
                  {copy.finale.headingLine2Prefix}
                  <span className="text-[#5EEAD4]">
                    {copy.finale.headingAccent}
                  </span>
                  {copy.finale.headingSuffix}
                </span>
              </h2>

              <p
                className={`mx-auto mt-7 max-w-xl text-base sm:text-[1.0625rem] text-[#A1A1AA] ${
                  isKh
                    ? "font-khmer leading-relaxed tracking-normal"
                    : "leading-[1.65]"
                }`}
              >
                {copy.finale.subtitle}
              </p>

              <div className="mt-10 sm:mt-12 flex flex-col sm:flex-row items-stretch sm:items-center justify-center gap-3.5 max-w-sm sm:max-w-none mx-auto">
                <Link
                  href="/register"
                  className={`group inline-flex min-h-12 items-center justify-center gap-2 rounded-full bg-white px-7 text-sm font-medium text-[#0A0A0C] shadow-[0_0_40px_-10px_rgba(255,255,255,0.45)] hover:bg-[#F5F5F7] transition-all duration-300 toko-ease hover:-translate-y-0.5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white ${khClass}`}
                >
                  <span>{copy.finale.primaryCta}</span>
                  <ArrowRight
                    size={15}
                    aria-hidden="true"
                    className="transition-transform duration-300 toko-ease group-hover:translate-x-0.5"
                  />
                </Link>

                <Link
                  href="/login"
                  className={`inline-flex min-h-12 items-center justify-center rounded-full border border-white/20 bg-transparent px-7 text-sm font-medium text-[#F5F5F7] hover:border-white/40 hover:bg-white/[0.08] transition-colors duration-300 toko-ease focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white ${khClass}`}
                >
                  {copy.finale.secondaryCta}
                </Link>
              </div>
            </div>
          </section>

          {/* Minimal Monochrome Footer */}
          <footer className="border-t border-white/[0.10] py-10 sm:py-12">
            <div className="mx-auto max-w-[1440px] px-6 sm:px-10 lg:px-16">
              <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
                <Link
                  href="/"
                  className="inline-flex min-h-10 items-center rounded-full focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white"
                >
                  <TokoLogo size="sm" theme="dark" />
                </Link>

                <nav
                  aria-label={copy.footer.navLabel}
                  className={`flex flex-wrap items-center gap-x-6 gap-y-2.5 text-[13px] text-[#A1A1AA] ${khClass}`}
                >
                  <a
                    href="#walkthrough"
                    className="toko-link-line hover:text-white transition-colors"
                  >
                    {copy.footer.links.walkthrough}
                  </a>
                  <a
                    href="#how-it-works"
                    className="toko-link-line hover:text-white transition-colors"
                  >
                    {copy.footer.links.howItWorks}
                  </a>
                  <a
                    href="#live-trace"
                    className="toko-link-line hover:text-white transition-colors"
                  >
                    {copy.footer.links.liveTrace}
                  </a>
                  <a
                    href="#faqs"
                    className="toko-link-line hover:text-white transition-colors"
                  >
                    {copy.footer.links.faqs}
                  </a>
                  <Link
                    href="/login"
                    className="toko-link-line hover:text-white transition-colors"
                  >
                    {copy.footer.links.signIn}
                  </Link>
                  <Link
                    href="/register"
                    className="toko-link-line text-white hover:text-white font-medium transition-colors"
                  >
                    {copy.footer.links.openApp}
                  </Link>
                </nav>
              </div>

              <div className="mt-8 flex flex-col sm:flex-row items-start sm:items-end justify-between gap-4 border-t border-white/[0.08] pt-6 text-xs text-[#86868B]">
                <div className="space-y-1.5">
                  <p
                    className={
                      isKh
                        ? "font-khmer leading-relaxed tracking-normal"
                        : "leading-[1.55]"
                    }
                  >
                    {copy.footer.previewNote}
                  </p>
                  <p
                    className={`text-[11px] text-[#6E6E73] ${
                      isKh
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
