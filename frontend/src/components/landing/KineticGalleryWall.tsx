"use client";

import { useEffect, useRef } from "react";
import Image from "next/image";
import type { LandingLang } from "./types";
import { usePrefersReducedMotion } from "./motion-hooks";

interface ManifestoToken {
  text: string;
  accent?: boolean;
}

interface EditorialPlate {
  id: string;
  image: string;
  alt: string;
  label: string;
  caption: string;
}

interface ChapterFiveCopy {
  sectionLabel: string;
  lookbookAriaLabel: string;
  manifestoTokens: readonly ManifestoToken[];
  plates: readonly [EditorialPlate, EditorialPlate, EditorialPlate];
}

const UNLIT_RGB: readonly [number, number, number] = [184, 188, 198]; // #B8BCC6
const LIT_INK_RGB: readonly [number, number, number] = [13, 13, 16]; // #0D0D10
const LIT_JADE_RGB: readonly [number, number, number] = [0, 137, 123]; // #00897B

const EN_MANIFESTO_TOKENS: readonly ManifestoToken[] = [
  { text: "Phnom" },
  { text: "Penh" },
  { text: "buys" },
  { text: "at" },
  { text: "midnight." },
  { text: "You" },
  { text: "shouldn't" },
  { text: "lose" },
  { text: "sleep" },
  { text: "to" },
  { text: "sell." },
  { text: "Connect" },
  { text: "Facebook,", accent: true },
  { text: "TikTok,", accent: true },
  { text: "Instagram", accent: true },
  { text: "&", accent: true },
  { text: "Telegram", accent: true },
  { text: "once" },
  { text: "—" },
  { text: "wake" },
  { text: "up" },
  { text: "to" },
  { text: "neat", accent: true },
  { text: "orders,", accent: true },
  { text: "happy" },
  { text: "buyers," },
  { text: "and" },
  { text: "zero", accent: true },
  { text: "missed", accent: true },
  { text: "chats.", accent: true },
];

// Never split Khmer by character — keep natural phrases intact so ligatures and diacritics never break.
const KH_MANIFESTO_TOKENS: readonly ManifestoToken[] = [
  { text: "ភ្ញៀវភ្នំពេញឆាតទិញដល់យប់ជ្រៅ" },
  { text: "តែបងមិនបាច់អត់ងងុយទេ។" },
  { text: "ភ្ជាប់" },
  { text: "Facebook, TikTok, Instagram និង Telegram", accent: true },
  { text: "ម្តង — ព្រឹកឡើងមាន" },
  { text: "បញ្ជីអីវ៉ាន់រៀបរយ", accent: true },
  { text: "ភ្ញៀវសប្បាយចិត្ត និង" },
  { text: "មិនបាត់សារសូម្បីមួយ។", accent: true },
];

const CHAPTER_FIVE_COPY: Record<LandingLang, ChapterFiveCopy> = {
  en: {
    sectionLabel: "05 / Your Day",
    lookbookAriaLabel: "TokoAI editorial studio lookbook",
    manifestoTokens: EN_MANIFESTO_TOKENS,
    plates: [
      {
        id: "editorial-boutique",
        image: "/images/landing/editorial-boutique.png",
        alt: "Sunlit architectural Phnom Penh boutique interior with neatly racked garments and warm shelving",
        label: "01 · Connect all 4 social apps",
        caption:
          "Bring Facebook, TikTok, Instagram & Telegram chats together in one calm shop inbox.",
      },
      {
        id: "editorial-packing",
        image: "/images/landing/editorial-packing.png",
        alt: "Merchant hands packing a matte-black garment parcel on a clean studio counter",
        label: "02 · Add your products once",
        caption:
          "Your real photos, prices, and remaining sizes guide every reply — never guessed.",
      },
      {
        id: "editorial-counter",
        image: "/images/landing/editorial-counter.png",
        alt: "Sunlit architectural boutique counter with a smartphone and canvas tote",
        label: "03 · Wake up ready to pack",
        caption:
          "Clean Bakong KHQR and COD orders wait neatly for your morning check and handover.",
      },
    ],
  },
  kh: {
    sectionLabel: "០៥ / ជីវិតលក់ដូរ",
    lookbookAriaLabel: "វិចិត្រសាលទិដ្ឋភាពហាង TokoAI",
    manifestoTokens: KH_MANIFESTO_TOKENS,
    plates: [
      {
        id: "editorial-boutique",
        image: "/images/landing/editorial-boutique.png",
        alt: "ទិដ្ឋភាពហាងសម្លៀកបំពាក់ទំនើបមានពន្លឺថ្ងៃ និងធ្នើររៀបចំទំនិញស្អាតបាត",
        label: "០១ · ភ្ជាប់គ្រប់ ៤ កម្មវិធីសង្គម",
        caption:
          "ប្រមូលសារពី Facebook, TikTok, Instagram និង Telegram ចូលក្នុងប្រអប់សារហាងតែមួយយ៉ាងស្រួល។",
      },
      {
        id: "editorial-packing",
        image: "/images/landing/editorial-packing.png",
        alt: "ដៃម្ចាស់ហាងកំពុងវេចខ្ចប់សម្លៀកបំពាក់ក្នុងប្រអប់ពណ៌ខ្មៅស្អាតបាត",
        label: "០២ · បញ្ចូលបញ្ជីទំនិញម្តងគត់",
        caption:
          "រូបភាព តម្លៃ និងទំហំស្តុកពិតរបស់បងជាមូលដ្ឋានសម្រាប់រាល់ការឆ្លើយតប — មិនច្រឡំឡើយ។",
      },
      {
        id: "editorial-counter",
        image: "/images/landing/editorial-counter.png",
        alt: "តុគិតលុយហាងទំនើបមានពន្លឺថ្ងៃ ជាមួយទូរស័ព្ទ និងកាបូបក្រណាត់",
        label: "០៣ · ព្រឹកឡើងរៀបចំវេចខ្ចប់តែម្តង",
        caption:
          "បញ្ជីអីវ៉ាន់ Bakong KHQR និង COD រៀបរយស្រាប់ រង់ចាំបងពិនិត្យ និងរៀបចំដឹកជូនពេលព្រឹក។",
      },
    ],
  },
};

function clamp01(value: number): number {
  return value < 0 ? 0 : value > 1 ? 1 : value;
}

function interpolateRgb(
  from: readonly [number, number, number],
  to: readonly [number, number, number],
  t: number,
): string {
  const r = Math.round(from[0] + (to[0] - from[0]) * t);
  const g = Math.round(from[1] + (to[1] - from[1]) * t);
  const b = Math.round(from[2] + (to[2] - from[2]) * t);
  return `rgb(${r}, ${g}, ${b})`;
}

export function KineticGalleryWall({ lang }: { lang: LandingLang }) {
  const reducedMotion = usePrefersReducedMotion();
  const copy = CHAPTER_FIVE_COPY[lang];
  const isKh = lang === "kh";

  const manifestoRef = useRef<HTMLDivElement | null>(null);
  const tokenRefs = useRef<(HTMLSpanElement | null)[]>([]);
  const plateCurtainRefs = useRef<(HTMLDivElement | null)[]>([]);
  const plateMediaRefs = useRef<(HTMLDivElement | null)[]>([]);

  useEffect(() => {
    const tokens = CHAPTER_FIVE_COPY[lang].manifestoTokens;
    tokenRefs.current.length = tokens.length;

    const applyReducedState = () => {
      for (let i = 0; i < tokens.length; i += 1) {
        const span = tokenRefs.current[i];
        if (!span) continue;
        span.style.opacity = "1";
        span.style.color = tokens[i].accent ? "#00897B" : "#0D0D10";
      }

      for (let i = 0; i < 3; i += 1) {
        const curtain = plateCurtainRefs.current[i];
        const media = plateMediaRefs.current[i];
        if (curtain) {
          curtain.style.clipPath = "inset(0% 0 0 0 round 28px)";
        }
        if (media) {
          media.style.transform = "scale(1)";
        }
      }
    };

    if (reducedMotion) {
      applyReducedState();
      return;
    }

    let rafId = 0;

    const updateScrollChoreography = () => {
      rafId = 0;
      const vh = window.innerHeight || 800;

      // Part A: Scroll-scrubbed manifesto illumination (0.16 -> 1.0, #B8BCC6 -> #0D0D10 / #00897B)
      const manifestoEl = manifestoRef.current;
      if (manifestoEl) {
        const rect = manifestoEl.getBoundingClientRect();
        const startY = vh * 0.84;
        const endY = Math.min(vh * 0.22, vh * 0.68 - rect.height);
        const progress = clamp01(
          (startY - rect.top) / Math.max(1, startY - endY),
        );

        const count = tokens.length;
        const windowSpan = Math.min(0.24, 2.2 / Math.max(1, count));
        const travelSpan = Math.max(0.0001, 1 - windowSpan);

        for (let i = 0; i < count; i += 1) {
          const span = tokenRefs.current[i];
          if (!span) continue;
          const tokenStart = (i / Math.max(1, count)) * travelSpan;
          const local = clamp01((progress - tokenStart) / windowSpan);
          const eased = local * local * (3 - 2 * local);

          span.style.opacity = (0.16 + 0.84 * eased).toFixed(3);
          span.style.color = interpolateRgb(
            UNLIT_RGB,
            tokens[i].accent ? LIT_JADE_RGB : LIT_INK_RGB,
            eased,
          );
        }
      }

      // Part B: Architectural clip-path curtain (14% -> 0%) + inner image scale settle (1.10 -> 1.00)
      for (let i = 0; i < 3; i += 1) {
        const curtain = plateCurtainRefs.current[i];
        const media = plateMediaRefs.current[i];
        if (!curtain || !media) continue;

        const rect = curtain.getBoundingClientRect();
        const enterY = vh * 0.96;
        const settleY = vh * 0.28;
        const raw = clamp01((enterY - rect.top) / Math.max(1, enterY - settleY));
        const eased = 1 - Math.pow(1 - raw, 3);

        const insetTop = (14 * (1 - eased)).toFixed(2);
        const scale = (1.1 - 0.1 * eased).toFixed(4);

        curtain.style.clipPath = `inset(${insetTop}% 0 0 0 round 28px)`;
        media.style.transform = `translate3d(0, 0, 0) scale(${scale})`;
      }
    };

    const scheduleFrame = () => {
      if (!rafId) {
        rafId = window.requestAnimationFrame(updateScrollChoreography);
      }
    };

    updateScrollChoreography();
    window.addEventListener("scroll", scheduleFrame, { passive: true });
    window.addEventListener("resize", scheduleFrame, { passive: true });

    return () => {
      if (rafId) {
        window.cancelAnimationFrame(rafId);
      }
      window.removeEventListener("scroll", scheduleFrame);
      window.removeEventListener("resize", scheduleFrame);
    };
  }, [lang, reducedMotion]);

  const [leadPlate, packingPlate, counterPlate] = copy.plates;

  return (
    <section
      id="how-it-works"
      className="relative bg-[#0A0A0C] pt-5 sm:pt-8 lg:pt-12 scroll-mt-24"
    >
      {/* Subtle studio light catch bridging Chapter 4 Obsidian into the rising pure-white sheet */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-x-0 top-0 h-28 bg-[radial-gradient(65%_100%_at_50%_100%,rgba(0,168,150,0.12),transparent_72%)]"
      />

      {/* Rising Architectural Pure-White Sheet (Obsidian -> Pure #FFFFFF Handover) */}
      <div className="relative rounded-t-[32px] sm:rounded-t-[44px] lg:rounded-t-[56px] bg-white text-[#0D0D10] shadow-[0_-24px_70px_-24px_rgba(0,0,0,0.55)] ring-1 ring-inset ring-black/[0.05] overflow-hidden">
        {/* Part A: Full-Viewport Scroll-Scrubbed Editorial Manifesto */}
        <div
          ref={manifestoRef}
          className="mx-auto max-w-[1320px] px-6 sm:px-10 lg:px-16 py-28 sm:py-36 lg:py-44"
        >
          <p
            className={`mb-8 sm:mb-10 text-xs font-semibold text-[#86868B] ${
              isKh
                ? "font-khmer leading-relaxed tracking-normal"
                : "font-display tracking-[0.06em] tabular-nums"
            }`}
          >
            {copy.sectionLabel}
          </p>

          <h2
            className={`text-[2.15rem] sm:text-[3.35rem] lg:text-[4.45rem] ${
              isKh
                ? "font-khmer font-semibold leading-[1.42] tracking-normal"
                : "font-display font-bold leading-[1.04] tracking-[-0.03em]"
            }`}
          >
            {copy.manifestoTokens.map((token, index) => (
              <span key={`${lang}-${index}`}>
                <span
                  ref={(el) => {
                    tokenRefs.current[index] = el;
                  }}
                  style={{
                    opacity: reducedMotion ? 1 : 0.16,
                    color: reducedMotion
                      ? token.accent
                        ? "#00897B"
                        : "#0D0D10"
                      : "#B8BCC6",
                  }}
                  className={reducedMotion ? undefined : "will-change-[opacity]"}
                >
                  {token.text}
                </span>
                {index < copy.manifestoTokens.length - 1 ? " " : null}
              </span>
            ))}
          </h2>
        </div>

        {/* Part B: Architectural Editorial Lookbook with Scroll-Linked Clip-Path Curtains */}
        <div
          role="region"
          aria-label={copy.lookbookAriaLabel}
          className="mx-auto max-w-[1440px] px-6 sm:px-10 lg:px-16 pb-28 sm:pb-36"
        >
          {/* Plate 01 — Lead Full-Width Cinema Frame */}
          <figure>
            <div
              ref={(el) => {
                plateCurtainRefs.current[0] = el;
              }}
              style={{
                clipPath: reducedMotion
                  ? "inset(0% 0 0 0 round 28px)"
                  : "inset(14% 0 0 0 round 28px)",
              }}
              className={`relative aspect-[16/9] lg:aspect-[21/9] w-full overflow-hidden rounded-[28px] bg-[#F4F4F6] ${
                reducedMotion ? "" : "will-change-[clip-path]"
              }`}
            >
              <div
                ref={(el) => {
                  plateMediaRefs.current[0] = el;
                }}
                style={{
                  transform: reducedMotion
                    ? "scale(1)"
                    : "translate3d(0, 0, 0) scale(1.1)",
                }}
                className={`relative h-full w-full ${
                  reducedMotion ? "" : "will-change-transform"
                }`}
              >
                <Image
                  src={leadPlate.image}
                  alt={leadPlate.alt}
                  fill
                  sizes="(min-width: 1440px) 1312px, (min-width: 1024px) calc(100vw - 128px), (min-width: 640px) calc(100vw - 80px), calc(100vw - 48px)"
                  unoptimized
                  className="object-cover"
                />
              </div>
            </div>

            <figcaption className="mt-4 pt-4 border-t border-black/[0.08] flex flex-col sm:flex-row sm:items-baseline sm:justify-between gap-2 sm:gap-4">
              <span
                className={`shrink-0 text-[13px] sm:text-[14px] font-semibold text-[#0D0D10] ${
                  isKh
                    ? "font-khmer leading-relaxed tracking-normal"
                    : "font-display tracking-[-0.01em] tabular-nums"
                }`}
              >
                {leadPlate.label}
              </span>
              <span
                className={`text-[13.5px] sm:text-[14.5px] text-[#6E6E73] sm:text-right max-w-xl ${
                  isKh
                    ? "font-khmer leading-relaxed tracking-normal"
                    : "leading-[1.55]"
                }`}
              >
                {leadPlate.caption}
              </span>
            </figcaption>
          </figure>

          {/* Asymmetric 2-Column Editorial Split Below */}
          <div className="mt-8 sm:mt-10 grid grid-cols-1 lg:grid-cols-12 gap-8 sm:gap-10">
            {/* Plate 02 — Left 7 Columns */}
            <figure className="lg:col-span-7">
              <div
                ref={(el) => {
                  plateCurtainRefs.current[1] = el;
                }}
                style={{
                  clipPath: reducedMotion
                    ? "inset(0% 0 0 0 round 28px)"
                    : "inset(14% 0 0 0 round 28px)",
                }}
                className={`relative aspect-[4/3] w-full overflow-hidden rounded-[28px] bg-[#F4F4F6] ${
                  reducedMotion ? "" : "will-change-[clip-path]"
                }`}
              >
                <div
                  ref={(el) => {
                    plateMediaRefs.current[1] = el;
                  }}
                  style={{
                    transform: reducedMotion
                      ? "scale(1)"
                      : "translate3d(0, 0, 0) scale(1.1)",
                  }}
                  className={`relative h-full w-full ${
                    reducedMotion ? "" : "will-change-transform"
                  }`}
                >
                  <Image
                    src={packingPlate.image}
                    alt={packingPlate.alt}
                    fill
                    sizes="(min-width: 1440px) 748px, (min-width: 1024px) 54vw, (min-width: 640px) calc(100vw - 80px), calc(100vw - 48px)"
                    unoptimized
                    className="object-cover"
                  />
                </div>
              </div>

              <figcaption className="mt-4 pt-4 border-t border-black/[0.08] flex flex-col md:flex-row md:items-baseline md:justify-between gap-2 md:gap-4">
                <span
                  className={`shrink-0 text-[13px] sm:text-[14px] font-semibold text-[#0D0D10] ${
                    isKh
                      ? "font-khmer leading-relaxed tracking-normal"
                      : "font-display tracking-[-0.01em] tabular-nums"
                  }`}
                >
                  {packingPlate.label}
                </span>
                <span
                  className={`text-[13.5px] sm:text-[14.5px] text-[#6E6E73] md:text-right max-w-md ${
                    isKh
                      ? "font-khmer leading-relaxed tracking-normal"
                      : "leading-[1.55]"
                  }`}
                >
                  {packingPlate.caption}
                </span>
              </figcaption>
            </figure>

            {/* Plate 03 — Right 5 Columns with Staggered Gallery Rhythm */}
            <figure className="lg:col-span-5 lg:pt-16">
              <div
                ref={(el) => {
                  plateCurtainRefs.current[2] = el;
                }}
                style={{
                  clipPath: reducedMotion
                    ? "inset(0% 0 0 0 round 28px)"
                    : "inset(14% 0 0 0 round 28px)",
                }}
                className={`relative aspect-[4/3.6] w-full overflow-hidden rounded-[28px] bg-[#F4F4F6] ${
                  reducedMotion ? "" : "will-change-[clip-path]"
                }`}
              >
                <div
                  ref={(el) => {
                    plateMediaRefs.current[2] = el;
                  }}
                  style={{
                    transform: reducedMotion
                      ? "scale(1)"
                      : "translate3d(0, 0, 0) scale(1.1)",
                  }}
                  className={`relative h-full w-full ${
                    reducedMotion ? "" : "will-change-transform"
                  }`}
                >
                  <Image
                    src={counterPlate.image}
                    alt={counterPlate.alt}
                    fill
                    sizes="(min-width: 1440px) 524px, (min-width: 1024px) 38vw, (min-width: 640px) calc(100vw - 80px), calc(100vw - 48px)"
                    unoptimized
                    className="object-cover"
                  />
                </div>
              </div>

              <figcaption className="mt-4 pt-4 border-t border-black/[0.08] flex flex-col xl:flex-row xl:items-baseline xl:justify-between gap-2 xl:gap-4">
                <span
                  className={`shrink-0 text-[13px] sm:text-[14px] font-semibold text-[#0D0D10] ${
                    isKh
                      ? "font-khmer leading-relaxed tracking-normal"
                      : "font-display tracking-[-0.01em] tabular-nums"
                  }`}
                >
                  {counterPlate.label}
                </span>
                <span
                  className={`text-[13.5px] sm:text-[14.5px] text-[#6E6E73] xl:text-right max-w-sm ${
                    isKh
                      ? "font-khmer leading-relaxed tracking-normal"
                      : "leading-[1.55]"
                  }`}
                >
                  {counterPlate.caption}
                </span>
              </figcaption>
            </figure>
          </div>
        </div>
      </div>
    </section>
  );
}
