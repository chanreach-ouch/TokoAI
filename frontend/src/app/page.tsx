"use client";

import { useCallback, useState } from "react";
import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { TokoLogo } from "@/components/landing/TokoLogo";
import { PhoneStoryStage } from "@/components/landing/PhoneStoryStage";
import { KineticGalleryWall } from "@/components/landing/KineticGalleryWall";
import { LandingSections } from "@/components/landing/LandingSections";
import type { LandingLang } from "@/components/landing/types";

const NAV_COPY = {
  en: {
    skip: "Skip to main content",
    walkthrough: "3D tour",
    howItWorks: "How it works",
    capabilities: "Capabilities",
    faqs: "FAQs",
    signIn: "Sign in",
    cta: "Open TokoAI",
  },
  kh: {
    skip: "រំលងទៅមាតិកាសំខាន់",
    walkthrough: "ដំណើរការ 3D",
    howItWorks: "របៀបដំណើរការ",
    capabilities: "សមត្ថភាព",
    faqs: "សំណួរញឹកញាប់",
    signIn: "ចូលគណនី",
    cta: "បើក TokoAI",
  },
} as const;

export default function LandingPage() {
  const [lang, setLang] = useState<LandingLang>("en");
  const [navDark, setNavDark] = useState(false);

  const handleDarkThemeChange = useCallback((isDark: boolean) => {
    setNavDark(isDark);
  }, []);

  const nav = NAV_COPY[lang];
  const khClass = lang === "kh" ? "font-khmer leading-relaxed" : "";

  return (
    <div className="min-h-screen bg-[#F5F5F7] text-[#1D1D1F] font-sans antialiased selection:bg-[#1D1D1F] selection:text-white overflow-x-clip">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-full focus:bg-[#1D1D1F] focus:px-5 focus:py-2.5 focus:text-sm focus:font-medium focus:text-white"
      >
        {nav.skip}
      </a>

      {/* Adaptive Premotio Floating Translucent Pill Header (Light <-> Obsidian) */}
      <header className="fixed inset-x-0 top-3.5 sm:top-4 z-50 px-3 sm:px-6 pointer-events-none">
        <div
          className={`pointer-events-auto mx-auto flex h-14 max-w-5xl items-center justify-between gap-3 rounded-full border px-2.5 sm:px-3.5 backdrop-blur-xl transition-colors duration-300 ${
            navDark
              ? "border-white/12 bg-[#141519]/80 shadow-[0_10px_34px_-10px_rgba(0,0,0,0.65)]"
              : "border-black/[0.08] bg-white/80 shadow-[0_8px_30px_-10px_rgba(0,0,0,0.10)]"
          }`}
        >
          <Link
            href="/"
            className="inline-flex min-h-11 items-center pl-1.5 rounded-full focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F]"
          >
            <TokoLogo size="sm" theme={navDark ? "dark" : "light"} />
          </Link>

          <nav
            aria-label="Primary"
            className={`hidden md:flex items-center gap-0.5 text-[13px] font-medium ${
              navDark ? "text-[#A1A5B0]" : "text-[#6E6E73]"
            } ${khClass}`}
          >
            <a
              href="#walkthrough"
              className={`min-h-10 inline-flex items-center rounded-full px-3.5 transition-colors ${
                navDark
                  ? "hover:bg-white/[0.08] hover:text-white"
                  : "hover:bg-black/[0.04] hover:text-[#1D1D1F]"
              }`}
            >
              {nav.walkthrough}
            </a>
            <a
              href="#how-it-works"
              className={`min-h-10 inline-flex items-center rounded-full px-3.5 transition-colors ${
                navDark
                  ? "hover:bg-white/[0.08] hover:text-white"
                  : "hover:bg-black/[0.04] hover:text-[#1D1D1F]"
              }`}
            >
              {nav.howItWorks}
            </a>
            <a
              href="#capabilities"
              className={`min-h-10 inline-flex items-center rounded-full px-3.5 transition-colors ${
                navDark
                  ? "hover:bg-white/[0.08] hover:text-white"
                  : "hover:bg-black/[0.04] hover:text-[#1D1D1F]"
              }`}
            >
              {nav.capabilities}
            </a>
            <a
              href="#faqs"
              className={`min-h-10 inline-flex items-center rounded-full px-3.5 transition-colors ${
                navDark
                  ? "hover:bg-white/[0.08] hover:text-white"
                  : "hover:bg-black/[0.04] hover:text-[#1D1D1F]"
              }`}
            >
              {nav.faqs}
            </a>
          </nav>

          <div className="flex items-center gap-1.5 sm:gap-2 shrink-0">
            <div
              role="group"
              aria-label="Language"
              className={`inline-flex items-center rounded-full p-0.5 transition-colors ${
                navDark ? "bg-white/[0.08]" : "bg-black/[0.05]"
              }`}
            >
              <button
                type="button"
                aria-pressed={lang === "en"}
                onClick={() => setLang("en")}
                className={`min-h-9 px-2.5 rounded-full text-xs font-medium transition-colors ${
                  lang === "en"
                    ? navDark
                      ? "bg-white text-[#0A0A0C]"
                      : "bg-white text-[#1D1D1F] shadow-2xs"
                    : navDark
                      ? "text-[#A1A5B0] hover:text-white"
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
                    ? navDark
                      ? "bg-white text-[#0A0A0C]"
                      : "bg-white text-[#1D1D1F] shadow-2xs"
                    : navDark
                      ? "text-[#A1A5B0] hover:text-white"
                      : "text-[#6E6E73] hover:text-[#1D1D1F]"
                }`}
              >
                ខ្មែរ
              </button>
            </div>

            <Link
              href="/login"
              className={`hidden sm:inline-flex min-h-10 items-center justify-center rounded-full px-3.5 text-[13px] font-medium transition-colors ${
                navDark
                  ? "text-[#F5F5F7] hover:bg-white/[0.08]"
                  : "text-[#1D1D1F] hover:bg-black/[0.04]"
              } ${khClass}`}
            >
              {nav.signIn}
            </Link>

            <Link
              href="/register"
              className={`inline-flex min-h-10 items-center justify-center gap-1.5 rounded-full px-4 sm:px-5 text-[13px] font-medium transition-colors whitespace-nowrap ${
                navDark
                  ? "bg-white text-[#0A0A0C] hover:bg-[#F5F5F7]"
                  : "bg-[#1D1D1F] text-white hover:bg-black"
              } ${khClass}`}
            >
              <span>{nav.cta}</span>
              <ArrowRight size={14} aria-hidden="true" />
            </Link>
          </div>
        </div>
      </header>

      <main id="main-content">
        {/* Chapters 1–4: 60fps Scroll-Driven 3D Titanium Smartphone Scrollytelling Runway */}
        <PhoneStoryStage
          lang={lang}
          onDarkThemeChange={handleDarkThemeChange}
        />

        {/* Chapter 5: Premotio Tilted Kinetic Marquee Wall (seamless Obsidian -> Alabaster handover) */}
        <KineticGalleryWall lang={lang} />

        {/* Chapters 6–7: Interactive 3D Capability Deck, Smooth FAQs & Pure-Black Ticker Finale */}
        <LandingSections lang={lang} />
      </main>
    </div>
  );
}
