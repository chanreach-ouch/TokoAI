"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { TokoLogo } from "@/components/landing/TokoLogo";
import { HeroKineticStage } from "@/components/landing/HeroKineticStage";
import { KineticGalleryWall } from "@/components/landing/KineticGalleryWall";
import { LandingShowcase } from "@/components/landing/LandingShowcase";
import { LandingSections } from "@/components/landing/LandingSections";
import type { LandingLang } from "@/components/landing/types";

const HERO_COPY = {
  en: {
    skip: "Skip to main content",
    nav: {
      howItWorks: "How it works",
      walkthrough: "Live studio",
      capabilities: "Capabilities",
      faqs: "FAQs",
      signIn: "Sign in",
      cta: "Open TokoAI",
    },
    line1: ["Chats", "arrive."],
    line2Prefix: ["Turn", "them", "into"],
    line2Accent: "(orders)",
    subtitle:
      "An AI sales assistant for Cambodian shops. Reply in natural spoken Khmer and Khmeringlish from your saved catalog, prepare Bakong KHQR details, and pause automation in one tap.",
    primaryCta: "Try TokoAI free",
    secondaryCta: "Watch it reply",
    previewNote:
      "Early access preview using sample shop items. Live messaging, bank confirmation, and carrier booking stay paused in preview.",
  },
  kh: {
    skip: "រំលងទៅមាតិកាសំខាន់",
    nav: {
      howItWorks: "របៀបដំណើរការ",
      walkthrough: "សាកមើលផ្ទាល់",
      capabilities: "សមត្ថភាព",
      faqs: "សំណួរញឹកញាប់",
      signIn: "ចូលគណនី",
      cta: "បើក TokoAI",
    },
    line1: ["សារចូលភ្លាម"],
    line2Prefix: ["បង្វែរទៅជា"],
    line2Accent: "(ការបញ្ជាទិញ)",
    subtitle:
      "ជំនួយការលក់សម្រាប់ហាងនៅកម្ពុជា។ ឆ្លើយសារជាភាសាខ្មែរធម្មជាតិ និងខ្មែរឡាតាំងតាមបញ្ជីទំនិញពិត រៀបចំ KHQR តាមការបញ្ជាទិញ និងផ្អាក AI ភ្លាមៗពេលបុគ្គលិកចង់ឆ្លើយផ្ទាល់។",
    primaryCta: "សាកល្បង TokoAI ឥតគិតថ្លៃ",
    secondaryCta: "មើលការឆ្លើយសារ",
    previewNote:
      "ការបង្ហាញសាកល្បងដំណាក់កាលដំបូងដោយប្រើទំនិញគំរូ។ ការផ្ញើសារពិត ការបញ្ជាក់ធនាគារ និងការកក់ដឹកជញ្ជូនមិនទាន់បើកទេ។",
  },
} as const;

export default function LandingPage() {
  const [lang, setLang] = useState<LandingLang>("en");
  const t = HERO_COPY[lang];
  const khClass = lang === "kh" ? "font-khmer leading-relaxed" : "";

  return (
    <div className="min-h-screen bg-[#F5F5F7] text-[#1D1D1F] font-sans antialiased selection:bg-[#1D1D1F] selection:text-white overflow-x-clip">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-full focus:bg-[#1D1D1F] focus:px-5 focus:py-2.5 focus:text-sm focus:font-medium focus:text-white"
      >
        {t.skip}
      </a>

      {/* Premotio-Inspired Floating Translucent Pill Header */}
      <header className="fixed inset-x-0 top-3.5 sm:top-4 z-50 px-3 sm:px-6 pointer-events-none">
        <div className="pointer-events-auto mx-auto flex h-14 max-w-5xl items-center justify-between gap-3 rounded-full border border-black/[0.08] bg-white/80 px-2.5 sm:px-3.5 backdrop-blur-xl shadow-[0_8px_30px_-10px_rgba(0,0,0,0.10)]">
          <Link
            href="/"
            className="inline-flex min-h-11 items-center pl-1.5 rounded-full focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F]"
          >
            <TokoLogo size="sm" theme="light" />
          </Link>

          <nav
            aria-label="Primary"
            className={`hidden md:flex items-center gap-0.5 text-[13px] font-medium text-[#6E6E73] ${khClass}`}
          >
            <a
              href="#how-it-works"
              className="min-h-10 inline-flex items-center rounded-full px-3.5 hover:bg-black/[0.04] hover:text-[#1D1D1F] transition-colors"
            >
              {t.nav.howItWorks}
            </a>
            <a
              href="#walkthrough"
              className="min-h-10 inline-flex items-center rounded-full px-3.5 hover:bg-black/[0.04] hover:text-[#1D1D1F] transition-colors"
            >
              {t.nav.walkthrough}
            </a>
            <a
              href="#capabilities"
              className="min-h-10 inline-flex items-center rounded-full px-3.5 hover:bg-black/[0.04] hover:text-[#1D1D1F] transition-colors"
            >
              {t.nav.capabilities}
            </a>
            <a
              href="#faqs"
              className="min-h-10 inline-flex items-center rounded-full px-3.5 hover:bg-black/[0.04] hover:text-[#1D1D1F] transition-colors"
            >
              {t.nav.faqs}
            </a>
          </nav>

          <div className="flex items-center gap-1.5 sm:gap-2 shrink-0">
            <div
              role="group"
              aria-label="Language"
              className="inline-flex items-center rounded-full bg-black/[0.05] p-0.5"
            >
              <button
                type="button"
                aria-pressed={lang === "en"}
                onClick={() => setLang("en")}
                className={`min-h-9 px-2.5 rounded-full text-xs font-medium transition-colors ${
                  lang === "en"
                    ? "bg-white text-[#1D1D1F] shadow-2xs"
                    : "text-[#6E6E73] hover:text-[#1D1D1F]"
                }`}
              >
                EN
              </button>
              <button
                type="button"
                aria-pressed={lang === "kh"}
                onClick={() => setLang("kh")}
                className={`min-h-9 px-2.5 rounded-full text-xs font-medium font-khmer transition-colors ${
                  lang === "kh"
                    ? "bg-white text-[#1D1D1F] shadow-2xs"
                    : "text-[#6E6E73] hover:text-[#1D1D1F]"
                }`}
              >
                ខ្មែរ
              </button>
            </div>

            <Link
              href="/login"
              className={`hidden sm:inline-flex min-h-10 items-center justify-center rounded-full px-3.5 text-[13px] font-medium text-[#1D1D1F] hover:bg-black/[0.04] transition-colors ${khClass}`}
            >
              {t.nav.signIn}
            </Link>

            <Link
              href="/register"
              className={`inline-flex min-h-10 items-center justify-center gap-1.5 rounded-full bg-[#1D1D1F] px-4 sm:px-5 text-[13px] font-medium text-white hover:bg-black transition-colors whitespace-nowrap ${khClass}`}
            >
              <span>{t.nav.cta}</span>
              <ArrowRight size={14} aria-hidden="true" />
            </Link>
          </div>
        </div>
      </header>

      <main id="main-content">
        {/* Chapter 1: Monumental Kinetic Hero + Interactive 3D Fanned Commerce Deck */}
        <section className="relative pt-28 pb-16 sm:pt-36 sm:pb-24 px-4 sm:px-6">
          <div className="mx-auto max-w-5xl text-center">
            <h1
              key={lang}
              className={`text-[2.75rem] sm:text-[4.25rem] lg:text-[5.25rem] font-medium text-[#1D1D1F] ${
                lang === "kh"
                  ? "font-khmer leading-[1.3] tracking-[-0.01em]"
                  : "leading-[0.96] tracking-[-0.045em]"
              }`}
            >
              <span className="block">
                {t.line1.map((word, idx) => (
                  <span
                    key={word}
                    className="inline-block overflow-hidden align-bottom mr-[0.22em] last:mr-0 pb-[0.06em]"
                  >
                    <span
                      className="inline-block toko-word-reveal"
                      style={{ animationDelay: `${idx * 70}ms` }}
                    >
                      {word}
                    </span>
                  </span>
                ))}
              </span>
              <span className="block mt-1">
                {t.line2Prefix.map((word, idx) => (
                  <span
                    key={word}
                    className="inline-block overflow-hidden align-bottom mr-[0.22em] pb-[0.06em]"
                  >
                    <span
                      className="inline-block toko-word-reveal"
                      style={{ animationDelay: `${(idx + 2) * 70}ms` }}
                    >
                      {word}
                    </span>
                  </span>
                ))}
                <span className="inline-block overflow-hidden align-bottom pb-[0.06em]">
                  <span
                    className="inline-block toko-word-reveal text-[#00897B]"
                    style={{ animationDelay: "360ms" }}
                  >
                    {t.line2Accent}
                  </span>
                </span>
              </span>
            </h1>

            <p
              className={`mx-auto mt-6 sm:mt-8 max-w-2xl text-base sm:text-[1.125rem] text-[#6E6E73] ${
                lang === "kh" ? "font-khmer leading-[1.85]" : "leading-[1.6]"
              }`}
            >
              {t.subtitle}
            </p>

            <div className="mt-8 sm:mt-10 flex flex-col sm:flex-row items-stretch sm:items-center justify-center gap-3 max-w-sm sm:max-w-none mx-auto">
              <Link
                href="/register"
                className={`inline-flex min-h-12 items-center justify-center gap-2 rounded-full bg-[#1D1D1F] px-7 text-sm font-medium text-white hover:bg-black shadow-[0_10px_28px_-10px_rgba(0,0,0,0.35)] transition-all duration-300 toko-ease hover:-translate-y-0.5 ${khClass}`}
              >
                <span>{t.primaryCta}</span>
                <ArrowRight size={15} aria-hidden="true" />
              </Link>
              <a
                href="#walkthrough"
                className={`inline-flex min-h-12 items-center justify-center rounded-full border border-black/[0.12] bg-white px-7 text-sm font-medium text-[#1D1D1F] hover:bg-black/[0.03] transition-colors ${khClass}`}
              >
                {t.secondaryCta}
              </a>
            </div>
          </div>

          {/* 3D Interactive Fanned Commerce Deck */}
          <HeroKineticStage lang={lang} />

          <p className={`mt-6 text-center text-xs text-[#86868B] ${khClass}`}>
            {t.previewNote}
          </p>
        </section>

        {/* Chapter 2: Premotio-Style Split Tilted Kinetic Marquee Wall (Antigravity 3) */}
        <KineticGalleryWall lang={lang} />

        {/* Chapter 3: Cinema Obsidian Interactive Sales Studio (Antigravity 2) */}
        <LandingShowcase lang={lang} />

        {/* Chapter 4 & 5: Interactive 3D Deck, Smooth FAQs & Pure-Black Ticker Finale (Antigravity 3) */}
        <LandingSections lang={lang} />
      </main>
    </div>
  );
}
