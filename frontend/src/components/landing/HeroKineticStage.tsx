"use client";

import { useState } from "react";
import Image from "next/image";
import type { LandingLang } from "./types";
import { useSectionScrollProgress } from "./motion-hooks";

interface DeckCard {
  id: string;
  image: string;
  alt: string;
  tag: { en: string; kh: string };
  title: string;
  price: string;
  stock: { en: string; kh: string };
  chatSnippet: string;
  isKhmerSnippet: boolean;
  accent?: "teal" | "ink";
}

const DECK_CARDS: readonly DeckCard[] = [
  {
    id: "sneaker",
    image: "/images/landing/minimal-sneaker.png",
    alt: "Minimalist chalk leather low-top sneaker",
    tag: { en: "Size check", kh: "សួរទំហំ" },
    title: "Court Low Sneaker",
    price: "$48",
    stock: { en: "5 left", kh: "នៅសល់ ៥" },
    chatSnippet: "Size 42 mean stock ot bong?",
    isKhmerSnippet: false,
  },
  {
    id: "denim",
    image: "/images/landing/relaxed-denim.png",
    alt: "Vintage washed indigo relaxed denim jeans",
    tag: { en: "Khmeringlish", kh: "ខ្មែរឡាតាំង" },
    title: "Relaxed Indigo Jeans",
    price: "$28",
    stock: { en: "6 left", kh: "នៅសល់ ៦" },
    chatSnippet: "Jean size L tlai ponman?",
    isKhmerSnippet: false,
  },
  {
    id: "tee",
    image: "/images/landing/streetwear-tee.png",
    alt: "Heavyweight matte-black oversized cotton t-shirt",
    tag: { en: "Spoken Khmer", kh: "ខ្មែរធម្មជាតិ" },
    title: "Oversized Heavy Tee",
    price: "$19",
    stock: { en: "14 in stock", kh: "នៅសល់ ១៤" },
    chatSnippet: "អាវយឺតខ្មៅ Size L មានស្តុកអត់បង?",
    isKhmerSnippet: true,
    accent: "teal",
  },
  {
    id: "tote",
    image: "/images/landing/canvas-tote.png",
    alt: "Structured natural ecru cotton canvas tote bag",
    tag: { en: "KHQR ready", kh: "រួចរាល់ KHQR" },
    title: "Heavy Canvas Tote",
    price: "$14",
    stock: { en: "9 in stock", kh: "នៅសល់ ៩" },
    chatSnippet: "យក ១ ផ្ញើមកផ្លូវ ២០០៤ ណាបង",
    isKhmerSnippet: true,
  },
  {
    id: "jacket",
    image: "/images/landing/work-jacket.png",
    alt: "Charcoal olive heavyweight cotton twill chore jacket",
    tag: { en: "Instant reply", kh: "ឆ្លើយភ្លាមៗ" },
    title: "Twill Chore Jacket",
    price: "$42",
    stock: { en: "4 left", kh: "នៅសល់ ៤" },
    chatSnippet: "អាវក្រៅពណ៌អូលីវ មានទំហំ M ទេ?",
    isKhmerSnippet: true,
  },
];

export function HeroKineticStage({ lang }: { lang: LandingLang }) {
  const [activeIndex, setActiveIndex] = useState(2);
  const { ref, progress } = useSectionScrollProgress<HTMLDivElement>();
  const khClass = lang === "kh" ? "font-khmer leading-relaxed" : "";

  // Subtle scroll-linked fan expansion: as the visitor scrolls past the hero,
  // cards breathe outward slightly in 3D space (Premotio-inspired kinetic feel).
  const scrollSpread = Math.max(0, Math.min(1, (progress - 0.28) * 1.8));

  return (
    <div
      ref={ref}
      className="relative mx-auto mt-10 sm:mt-14 max-w-6xl px-2 sm:px-6"
    >
      {/* Desktop & tablet interactive 3D fanned deck */}
      <div
        className="relative mx-auto hidden md:flex h-[390px] lg:h-[430px] items-center justify-center"
        style={{ perspective: "1400px" }}
      >
        {DECK_CARDS.map((card, index) => {
          const fanSlot = index - 2;
          const offset = index - activeIndex;
          const absOffset = Math.abs(offset);
          const isCenter = offset === 0;

          const baseSpreadX = 166 + scrollSpread * 20;
          const translateX = fanSlot * baseSpreadX;
          const translateY = isCenter
            ? -18
            : Math.abs(fanSlot) * Math.abs(fanSlot) * 12 + 10;
          const rotateZ = isCenter ? 0 : fanSlot * (5.5 + scrollSpread * 1.5);
          const rotateY = isCenter ? 0 : fanSlot * -9;
          const scale = isCenter ? 1.06 : Math.max(0.88, 1 - absOffset * 0.045);
          const zIndex = isCenter ? 40 : 25 - absOffset * 4;

          return (
            <button
              key={card.id}
              type="button"
              onClick={() => setActiveIndex(index)}
              onMouseEnter={() => setActiveIndex(index)}
              aria-pressed={isCenter}
              aria-label={`${card.title} — ${card.price}`}
              style={{
                transform: `translate3d(${translateX}px, ${translateY}px, 0) rotateY(${rotateY}deg) rotateZ(${rotateZ}deg) scale(${scale})`,
                zIndex,
              }}
              className={`group absolute w-[252px] lg:w-[272px] rounded-[24px] bg-white p-3.5 text-left border transition-[transform,opacity,box-shadow,border-color] duration-500 toko-ease focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] ${
                isCenter
                  ? "border-black/15 shadow-[0_32px_70px_-24px_rgba(0,0,0,0.22)]"
                  : "border-black/[0.08] shadow-[0_14px_34px_-18px_rgba(0,0,0,0.14)]"
              }`}
            >
              <div className="relative aspect-square w-full overflow-hidden rounded-[18px] bg-[#F3F5F8]">
                <Image
                  src={card.image}
                  alt={card.alt}
                  width={320}
                  height={320}
                  unoptimized
                  priority={index === 2}
                  className="h-full w-full object-cover transition-transform duration-700 toko-ease group-hover:scale-[1.03]"
                />
                <span
                  className={`absolute left-2.5 top-2.5 inline-flex items-center rounded-full px-2.5 py-1 text-[11px] font-medium backdrop-blur-md ${
                    card.accent === "teal"
                      ? "bg-[#00897B] text-white"
                      : "bg-white/90 text-[#1D1D1F] border border-black/[0.06]"
                  } ${khClass}`}
                >
                  {card.tag[lang]}
                </span>
              </div>

              <div className="mt-3 px-0.5">
                <div className="flex items-baseline justify-between gap-2">
                  <p className="truncate text-sm font-semibold tracking-[-0.02em] text-[#1D1D1F]">
                    {card.title}
                  </p>
                  <span className="shrink-0 text-sm font-semibold tabular-nums text-[#1D1D1F]">
                    {card.price}
                  </span>
                </div>

                <div className="mt-1 flex items-center justify-between gap-2">
                  <p
                    className={`truncate text-xs text-[#6E6E73] ${
                      card.isKhmerSnippet ? "font-khmer leading-relaxed" : ""
                    }`}
                  >
                    &ldquo;{card.chatSnippet}&rdquo;
                  </p>
                </div>

                <div className="mt-2.5 flex items-center justify-between border-t border-black/[0.06] pt-2 text-[11px]">
                  <span className={`font-medium text-[#00897B] ${khClass}`}>
                    {card.stock[lang]}
                  </span>
                  <span className="text-[#86868B] font-medium">TokoAI</span>
                </div>
              </div>
            </button>
          );
        })}
      </div>

      {/* Mobile horizontal tactile swipe rail */}
      <div className="md:hidden -mx-2 flex gap-3.5 overflow-x-auto px-4 pb-3 snap-x snap-mandatory no-scrollbar">
        {DECK_CARDS.map((card, index) => (
          <div
            key={card.id}
            className="w-[240px] shrink-0 snap-center rounded-[22px] border border-black/[0.08] bg-white p-3 shadow-[0_12px_28px_-16px_rgba(0,0,0,0.14)]"
          >
            <div className="relative aspect-square w-full overflow-hidden rounded-[16px] bg-[#F3F5F8]">
              <Image
                src={card.image}
                alt={card.alt}
                width={260}
                height={260}
                unoptimized
                priority={index === 2}
                className="h-full w-full object-cover"
              />
              <span
                className={`absolute left-2.5 top-2.5 inline-flex items-center rounded-full px-2.5 py-1 text-[11px] font-medium ${
                  card.accent === "teal"
                    ? "bg-[#00897B] text-white"
                    : "bg-white/90 text-[#1D1D1F]"
                } ${khClass}`}
              >
                {card.tag[lang]}
              </span>
            </div>
            <div className="mt-2.5 flex items-baseline justify-between gap-2">
              <p className="truncate text-sm font-semibold text-[#1D1D1F]">
                {card.title}
              </p>
              <span className="text-sm font-semibold tabular-nums text-[#1D1D1F]">
                {card.price}
              </span>
            </div>
            <p
              className={`mt-1 truncate text-xs text-[#6E6E73] ${
                card.isKhmerSnippet ? "font-khmer leading-relaxed" : ""
              }`}
            >
              &ldquo;{card.chatSnippet}&rdquo;
            </p>
          </div>
        ))}
      </div>

      {/* Quiet interactive deck indicator */}
      <div className="mt-5 hidden md:flex items-center justify-center gap-2">
        {DECK_CARDS.map((card, index) => (
          <button
            key={card.id}
            type="button"
            onClick={() => setActiveIndex(index)}
            aria-label={`Focus ${card.title}`}
            className={`h-1.5 rounded-full transition-all duration-300 toko-ease ${
              index === activeIndex
                ? "w-7 bg-[#1D1D1F]"
                : "w-1.5 bg-black/20 hover:bg-black/40"
            }`}
          />
        ))}
      </div>
    </div>
  );
}
