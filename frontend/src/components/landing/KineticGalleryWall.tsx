"use client";

import { useState } from "react";
import Image from "next/image";
import type { LandingLang } from "./types";
import {
  usePrefersReducedMotion,
  useSectionScrollProgress,
} from "./motion-hooks";
import { KINETIC_WALL_COPY, type WallCardItem } from "./landing-content";

function MiniQrGlyph() {
  return (
    <svg
      width="34"
      height="34"
      viewBox="0 0 36 36"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
      className="shrink-0"
    >
      <rect width="36" height="36" rx="8" fill="#F5F5F7" />
      <rect
        x="5"
        y="5"
        width="9"
        height="9"
        rx="1.5"
        stroke="#1D1D1F"
        strokeWidth="2"
      />
      <rect x="8" y="8" width="3" height="3" fill="#1D1D1F" />
      <rect
        x="22"
        y="5"
        width="9"
        height="9"
        rx="1.5"
        stroke="#1D1D1F"
        strokeWidth="2"
      />
      <rect x="25" y="8" width="3" height="3" fill="#1D1D1F" />
      <rect
        x="5"
        y="22"
        width="9"
        height="9"
        rx="1.5"
        stroke="#1D1D1F"
        strokeWidth="2"
      />
      <rect x="8" y="25" width="3" height="3" fill="#1D1D1F" />
      <rect x="17" y="17" width="4" height="4" rx="1" fill="#00897B" />
      <rect x="23" y="18" width="3" height="3" fill="#1D1D1F" />
      <rect x="28" y="18" width="3" height="3" fill="#1D1D1F" />
      <rect x="18" y="24" width="3" height="7" fill="#1D1D1F" />
      <rect x="24" y="24" width="7" height="3" fill="#1D1D1F" />
      <rect x="28" y="28" width="3" height="3" fill="#00897B" />
    </svg>
  );
}

function WallCard({
  card,
  lang,
}: {
  card: WallCardItem;
  lang: LandingLang;
}) {
  const khClass = lang === "kh" ? "font-khmer leading-relaxed" : "";

  if (card.kind === "product") {
    return (
      <div className="rounded-[20px] border border-black/[0.08] bg-white p-2.5 sm:p-3 shadow-[0_10px_28px_-16px_rgba(0,0,0,0.14)]">
        <div className="relative aspect-square w-full overflow-hidden rounded-[14px] bg-[#F5F5F7]">
          <Image
            src={card.image}
            alt={card.alt}
            width={280}
            height={280}
            unoptimized
            className="h-full w-full object-cover"
          />
          <span className="absolute right-2 top-2 rounded-full bg-white/95 px-2.5 py-0.5 text-[11px] font-semibold tabular-nums text-[#1D1D1F] border border-black/[0.06] shadow-2xs">
            {card.price}
          </span>
        </div>
        <div className="mt-2.5 px-0.5">
          <p className="truncate text-[13px] font-semibold tracking-[-0.02em] text-[#1D1D1F]">
            {card.name}
          </p>
          <div className="mt-1 flex items-center justify-between gap-2 text-[11px]">
            <span className={`truncate py-0.5 text-[#6E6E73] ${khClass}`}>
              {card.variant}
            </span>
            <span
              className={`shrink-0 py-0.5 font-medium text-[#00897B] ${khClass}`}
            >
              {card.stock}
            </span>
          </div>
        </div>
      </div>
    );
  }

  if (card.kind === "chat") {
    return (
      <div className="rounded-[20px] border border-black/20 bg-[#1D1D1F] p-3.5 sm:p-4 text-[#F5F5F7] shadow-[0_16px_36px_-18px_rgba(0,0,0,0.36)]">
        <div className="flex items-center justify-between gap-2 text-[11px] text-[#A1A1AA]">
          <span className="truncate font-medium text-[#F5F5F7]/90">
            {card.handle}
          </span>
          <span className="shrink-0 rounded-full bg-white/[0.08] px-2 py-0.5 text-[10px] font-medium text-[#F5F5F7]/80">
            DM
          </span>
        </div>
        <p
          className={`mt-2.5 text-[13px] sm:text-sm font-medium text-[#F5F5F7] ${
            card.isKhmer
              ? "font-khmer leading-relaxed"
              : "leading-[1.45] tracking-[-0.01em]"
          }`}
        >
          &ldquo;{card.message}&rdquo;
        </p>
        <div className="mt-3 flex items-center gap-1.5 border-t border-white/[0.10] pt-2.5 text-[11px] text-[#A1A1AA]">
          <span
            className="h-1.5 w-1.5 shrink-0 rounded-full bg-[#00A896]"
            aria-hidden="true"
          />
          <span className={`truncate py-0.5 ${khClass}`}>{card.meta}</span>
        </div>
      </div>
    );
  }

  return (
    <div className="overflow-hidden rounded-[20px] border border-black/[0.08] bg-white shadow-[0_12px_30px_-16px_rgba(0,0,0,0.16)]">
      <div className="flex items-center justify-between gap-2 bg-[#00897B] px-3.5 py-2 text-[11px] font-medium text-white">
        <span className="shrink-0">{card.format}</span>
        <span className={`truncate py-0.5 text-white/90 ${khClass}`}>
          {card.orderCode}
        </span>
      </div>
      <div className="p-3.5">
        <div className="flex items-center justify-between gap-3">
          <div className="min-w-0">
            <p className="text-base font-semibold tracking-[-0.02em] tabular-nums text-[#1D1D1F]">
              {card.amount}
            </p>
            <p className={`mt-1 text-[11px] text-[#6E6E73] ${khClass}`}>
              {card.note}
            </p>
          </div>
          <MiniQrGlyph />
        </div>
      </div>
    </div>
  );
}

export function KineticGalleryWall({ lang }: { lang: LandingLang }) {
  const [activeStep, setActiveStep] = useState(0);
  const { ref, progress } = useSectionScrollProgress<HTMLElement>();
  const reducedMotion = usePrefersReducedMotion();

  const copy = KINETIC_WALL_COPY[lang];
  const khClass = lang === "kh" ? "font-khmer leading-relaxed" : "";
  const tokenCount = copy.headingTokens.length;

  return (
    <section
      id="how-it-works"
      ref={ref}
      className="relative bg-[#0A0A0C] pt-5 sm:pt-8 lg:pt-12 scroll-mt-4"
    >
      {/* Subtle studio top light catch bridging Chapter 4 Obsidian into the rising Alabaster sheet */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-x-0 top-0 h-28 bg-[radial-gradient(65%_100%_at_50%_100%,rgba(0,168,150,0.12),transparent_72%)]"
      />

      {/* Rising Architectural Alabaster Sheet (Premotio Obsidian -> Alabaster Chapter Handover) */}
      <div className="relative rounded-t-[32px] sm:rounded-t-[44px] lg:rounded-t-[56px] bg-[#F5F5F7] text-[#1D1D1F] pt-14 pb-20 sm:pt-24 sm:pb-28 lg:pt-28 lg:pb-32 shadow-[0_-24px_70px_-24px_rgba(0,0,0,0.55)] ring-1 ring-inset ring-white/80 overflow-hidden">
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-x-0 top-0 h-20 bg-gradient-to-b from-white/75 to-transparent"
        />

        <div className="relative mx-auto max-w-7xl px-4 sm:px-6">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-12 items-center">
            {/* Left 6 cols: Premotio-Inspired Tilted Kinetic Marquee Wall */}
            <div className="lg:col-span-6">
              <div className="toko-marquee-group relative h-[440px] sm:h-[540px] lg:h-[576px] rounded-[28px] bg-[#EBEBEF] border border-black/[0.07] overflow-hidden shadow-[0_18px_50px_-28px_rgba(0,0,0,0.16)]">
                {/* Top & bottom soft mask gradients for smooth card entrance/exit */}
                <div
                  aria-hidden="true"
                  className="pointer-events-none absolute inset-x-0 top-0 z-10 h-20 bg-gradient-to-b from-[#EBEBEF] via-[#EBEBEF]/75 to-transparent"
                />
                <div
                  aria-hidden="true"
                  className="pointer-events-none absolute inset-x-0 bottom-0 z-10 h-24 bg-gradient-to-t from-[#EBEBEF] via-[#EBEBEF]/80 to-transparent"
                />

                {/* Tilted 2-column opposing infinite marquee */}
                <div
                  className="grid h-full grid-cols-2 gap-3.5 sm:gap-4 px-3 sm:px-5"
                  style={{ transform: "rotate(-8deg) scale(1.12)" }}
                >
                  {/* Column A — Glides UP */}
                  <div className="overflow-hidden">
                    <div className="toko-marquee-up flex flex-col">
                      <div className="flex flex-col gap-3.5 sm:gap-4 pb-3.5 sm:pb-4">
                        {copy.columnA.map((card) => (
                          <WallCard key={card.id} card={card} lang={lang} />
                        ))}
                      </div>
                      <div
                        aria-hidden="true"
                        className="flex flex-col gap-3.5 sm:gap-4 pb-3.5 sm:pb-4"
                      >
                        {copy.columnA.map((card) => (
                          <WallCard
                            key={`${card.id}-dup`}
                            card={card}
                            lang={lang}
                          />
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* Column B — Glides DOWN */}
                  <div className="overflow-hidden">
                    <div className="toko-marquee-down flex flex-col">
                      <div className="flex flex-col gap-3.5 sm:gap-4 pb-3.5 sm:pb-4">
                        {copy.columnB.map((card) => (
                          <WallCard key={card.id} card={card} lang={lang} />
                        ))}
                      </div>
                      <div
                        aria-hidden="true"
                        className="flex flex-col gap-3.5 sm:gap-4 pb-3.5 sm:pb-4"
                      >
                        {copy.columnB.map((card) => (
                          <WallCard
                            key={`${card.id}-dup`}
                            card={card}
                            lang={lang}
                          />
                        ))}
                      </div>
                    </div>
                  </div>
                </div>

                {/* Quiet hover-to-pause indicator */}
                <div className="pointer-events-none absolute bottom-3.5 right-3.5 z-20">
                  <span
                    className={`inline-flex items-center gap-1.5 rounded-full border border-black/[0.08] bg-white/90 px-3 py-1 text-[11px] font-medium text-[#6E6E73] backdrop-blur-md shadow-2xs ${khClass}`}
                  >
                    <span
                      className="h-1.5 w-1.5 rounded-full bg-[#1D1D1F]/60"
                      aria-hidden="true"
                    />
                    {copy.hoverHint}
                  </span>
                </div>
              </div>
            </div>

            {/* Right 6 cols: Scroll-Illuminated Editorial Headline + 3 Interactive Workflow Steps */}
            <div className="lg:col-span-6 lg:pl-4">
              <p
                className={`mb-4 inline-flex items-center gap-2 rounded-full border border-black/[0.08] bg-white/85 px-3.5 py-1 text-xs font-medium text-[#6E6E73] shadow-2xs ${khClass}`}
              >
                <span
                  className="h-1.5 w-1.5 rounded-full bg-[#00897B]"
                  aria-hidden="true"
                />
                <span>{copy.chapterTag}</span>
              </p>

              <h2
                className={`text-[#1D1D1F] ${
                  lang === "kh"
                    ? "font-khmer text-[2rem] sm:text-[2.6rem] lg:text-[3rem] font-semibold leading-[1.35]"
                    : "text-[2.35rem] sm:text-[3.1rem] lg:text-[3.65rem] font-medium tracking-[-0.04em] leading-[1.02]"
                }`}
              >
                {copy.headingTokens.map((token, idx) => {
                  const start = 0.05 + (idx / Math.max(1, tokenCount)) * 0.16;
                  const end = start + 0.12;
                  const reveal = reducedMotion
                    ? 1
                    : Math.max(
                        0,
                        Math.min(1, (progress - start) / (end - start)),
                      );
                  const opacity = 0.32 + reveal * 0.68;

                  return (
                    <span
                      key={`${lang}-${idx}-${token.text}`}
                      style={{ opacity }}
                      className={`inline-block mr-[0.22em] last:mr-0 transition-opacity duration-200 toko-ease ${
                        token.accent ? "text-[#00897B]" : ""
                      }`}
                    >
                      {token.text}
                    </span>
                  );
                })}
              </h2>

              <p
                className={`mt-5 max-w-xl text-base sm:text-[1.0625rem] text-[#6E6E73] ${
                  lang === "kh" ? "font-khmer leading-relaxed" : "leading-[1.6]"
                }`}
              >
                {copy.subtitle}
              </p>

              {/* 3 Clean Interactive Workflow Rows */}
              <div
                role="region"
                aria-label={copy.stepsLabel}
                className="mt-9 sm:mt-11 border-t border-black/[0.08]"
              >
                {copy.steps.map((step, index) => {
                  const isActive = activeStep === index;
                  const panelId = `kinetic-step-panel-${step.number}`;

                  return (
                    <div
                      key={step.number}
                      className="border-b border-black/[0.08]"
                    >
                      <button
                        type="button"
                        aria-expanded={isActive}
                        aria-controls={panelId}
                        onClick={() => setActiveStep(index)}
                        className="group flex w-full min-h-14 items-center justify-between gap-4 py-4 sm:py-5 text-left transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] rounded-lg"
                      >
                        <span className="flex items-baseline gap-4 min-w-0">
                          <span
                            className={`shrink-0 text-xs font-medium tabular-nums transition-colors duration-300 toko-ease ${
                              isActive ? "text-[#00897B]" : "text-[#86868B]"
                            }`}
                          >
                            {step.number}
                          </span>
                          <span
                            className={`text-[15px] sm:text-base font-medium tracking-[-0.015em] transition-colors duration-300 toko-ease ${
                              isActive
                                ? "text-[#1D1D1F]"
                                : "text-[#6E6E73] group-hover:text-[#1D1D1F]"
                            } ${khClass}`}
                          >
                            {step.title}
                          </span>
                        </span>

                        <span
                          aria-hidden="true"
                          className={`h-2 w-2 shrink-0 rounded-full transition-all duration-300 toko-ease ${
                            isActive
                              ? "bg-[#00897B] scale-100"
                              : "bg-black/20 scale-75 group-hover:bg-black/40"
                          }`}
                        />
                      </button>

                      <div
                        id={panelId}
                        className={`grid transition-[grid-template-rows,opacity] duration-300 toko-ease ${
                          isActive
                            ? "grid-rows-[1fr] opacity-100"
                            : "grid-rows-[0fr] opacity-0"
                        }`}
                      >
                        <div className="overflow-hidden">
                          <p
                            className={`pb-5 pl-8 pr-2 sm:pr-4 text-sm sm:text-[15px] text-[#6E6E73] ${
                              lang === "kh"
                                ? "font-khmer leading-relaxed"
                                : "leading-[1.6]"
                            }`}
                          >
                            {step.detail}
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
      </div>
    </section>
  );
}
