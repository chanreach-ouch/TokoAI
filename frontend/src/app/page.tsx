"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { TokoLogo } from "@/components/landing/TokoLogo";
import { TokoPreloader } from "@/components/landing/TokoPreloader";
import { PhoneStoryStage } from "@/components/landing/PhoneStoryStage";
import { KineticGalleryWall } from "@/components/landing/KineticGalleryWall";
import { PremotioToolTrace } from "@/components/landing/PremotioToolTrace";
import { LandingSections } from "@/components/landing/LandingSections";
import type { LandingLang } from "@/components/landing/types";

const NAV_COPY = {
  en: {
    skip: "Skip to main content",
    walkthrough: "How it works",
    howItWorks: "Your day",
    liveTrace: "Try it live",
    faqs: "FAQs",
    signIn: "Sign in",
    cta: "Open TokoAI",
  },
  kh: {
    skip: "រំលងទៅមាតិកាសំខាន់",
    walkthrough: "របៀបដំណើរការ",
    howItWorks: "ជីវិតលក់ដូរ",
    liveTrace: "សាកល្បងផ្ទាល់",
    faqs: "សំណួរញឹកញាប់",
    signIn: "ចូលគណនី",
    cta: "បើក TokoAI",
  },
} as const;

export default function LandingPage() {
  const [lang, setLang] = useState<LandingLang>("en");
  const [stageDark, setStageDark] = useState(false);
  const [bandDark, setBandDark] = useState(false);
  const [modelProgress, setModelProgress] = useState(0);

  const handleDarkThemeChange = useCallback((isDark: boolean) => {
    setStageDark(isDark);
  }, []);

  useEffect(() => {
    const checkDarkBands = () => {
      const probeY = 44;
      const bands = document.querySelectorAll<HTMLElement>("[data-dark-band='true']");
      let insideDark = false;
      bands.forEach((band) => {
        const rect = band.getBoundingClientRect();
        if (rect.top <= probeY && rect.bottom >= probeY) {
          insideDark = true;
        }
      });
      setBandDark((prev) => (prev === insideDark ? prev : insideDark));
    };

    checkDarkBands();
    window.addEventListener("scroll", checkDarkBands, { passive: true });
    window.addEventListener("resize", checkDarkBands, { passive: true });
    return () => {
      window.removeEventListener("scroll", checkDarkBands);
      window.removeEventListener("resize", checkDarkBands);
    };
  }, []);

  const navDark = stageDark || bandDark;

  const handleModelProgress = useCallback((pct: number) => {
    setModelProgress((prev) => (pct > prev ? pct : prev));
  }, []);

  const nav = NAV_COPY[lang];
  const khClass = lang === "kh" ? "font-khmer leading-relaxed" : "";

  return (
    <div className="min-h-screen bg-white text-[#0D0D10] toko-editorial antialiased selection:bg-[#0D0D10] selection:text-white overflow-x-clip">
      <TokoPreloader progress={modelProgress} lang={lang} />

      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-full focus:bg-[#0D0D10] focus:px-5 focus:py-2.5 focus:text-sm focus:font-medium focus:text-white"
      >
        {nav.skip}
      </a>

      {/* Adaptive Premotio Floating Translucent Pill Header (Light <-> Obsidian) */}
      <header className="fixed inset-x-0 top-3.5 sm:top-4 z-50 px-3 sm:px-6 pointer-events-none">
        <div
          className={`pointer-events-auto mx-auto flex h-13 sm:h-14 max-w-5xl items-center justify-between gap-3 rounded-full border px-2.5 sm:px-3.5 backdrop-blur-xl transition-colors duration-300 ${
            navDark
              ? "border-white/12 bg-[#141519]/75 shadow-[0_10px_34px_-10px_rgba(0,0,0,0.65)]"
              : "border-black/[0.08] bg-white/80 shadow-[0_8px_30px_-10px_rgba(0,0,0,0.08)]"
          }`}
        >
          <Link
            href="/"
            className="inline-flex min-h-11 items-center pl-1.5 rounded-full focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0D0D10]"
          >
            <TokoLogo size="sm" theme={navDark ? "dark" : "light"} />
          </Link>

          <nav
            aria-label="Primary"
            className={`hidden md:flex items-center gap-1 text-[13px] font-medium ${
              navDark ? "text-[#A1A5B0]" : "text-[#6E6E73]"
            } ${khClass}`}
          >
            <a
              href="#walkthrough"
              className={`toko-link-line min-h-10 inline-flex items-center px-3 transition-colors ${
                navDark ? "hover:text-white" : "hover:text-[#0D0D10]"
              }`}
            >
              {nav.walkthrough}
            </a>
            <a
              href="#how-it-works"
              className={`toko-link-line min-h-10 inline-flex items-center px-3 transition-colors ${
                navDark ? "hover:text-white" : "hover:text-[#0D0D10]"
              }`}
            >
              {nav.howItWorks}
            </a>
            <a
              href="#live-trace"
              className={`toko-link-line min-h-10 inline-flex items-center px-3 transition-colors ${
                navDark ? "hover:text-white" : "hover:text-[#0D0D10]"
              }`}
            >
              {nav.liveTrace}
            </a>
            <a
              href="#faqs"
              className={`toko-link-line min-h-10 inline-flex items-center px-3 transition-colors ${
                navDark ? "hover:text-white" : "hover:text-[#0D0D10]"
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
                      : "bg-white text-[#0D0D10] shadow-2xs"
                    : navDark
                      ? "text-[#A1A5B0] hover:text-white"
                      : "text-[#6E6E73] hover:text-[#0D0D10]"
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
                      : "bg-white text-[#0D0D10] shadow-2xs"
                    : navDark
                      ? "text-[#A1A5B0] hover:text-white"
                      : "text-[#6E6E73] hover:text-[#0D0D10]"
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
                  : "text-[#0D0D10] hover:bg-black/[0.04]"
              } ${khClass}`}
            >
              {nav.signIn}
            </Link>

            <Link
              href="/register"
              className={`group inline-flex min-h-10 items-center justify-center gap-1.5 rounded-full px-4 sm:px-5 text-[13px] font-medium transition-colors whitespace-nowrap ${
                navDark
                  ? "bg-white text-[#0A0A0C] hover:bg-[#F5F5F7]"
                  : "bg-[#0D0D10] text-white hover:bg-black"
              } ${khClass}`}
            >
              <span>{nav.cta}</span>
              <ArrowRight
                size={14}
                aria-hidden="true"
                className="transition-transform duration-300 toko-ease group-hover:translate-x-0.5"
              />
            </Link>
          </div>
        </div>
      </header>

      <main id="main-content">
        {/* Chapters 1–4: Orange Panda x Premotio Depth-Sandwich Hero + WebGL 3D iPhone Runway */}
        <PhoneStoryStage
          lang={lang}
          onDarkThemeChange={handleDarkThemeChange}
          onModelProgress={handleModelProgress}
        />

        {/* Chapter 5: Premotio Tilted Kinetic Marquee Wall (Obsidian -> Pure White handover) */}
        <KineticGalleryWall lang={lang} />

        {/* Chapter 6: Premotio-Style Interactive Khmer DM & Deterministic Tool-Call Trace */}
        <PremotioToolTrace lang={lang} />

        {/* Chapters 7–8: 3D Capability Deck, Smooth FAQs & Pure-Black Ticker Finale */}
        <LandingSections lang={lang} />
      </main>
    </div>
  );
}
