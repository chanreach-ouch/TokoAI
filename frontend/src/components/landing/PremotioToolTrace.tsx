"use client";

import { useEffect, useState } from "react";
import {
  Check,
  Pause,
  Play,
  RotateCcw,
  ShieldCheck,
  Slash,
} from "lucide-react";
import type { LandingLang } from "./types";
import { usePrefersReducedMotion } from "./motion-hooks";

interface TraceStepItem {
  id: string;
  toolName: string;
  label: string;
  detail: string;
  durationMs: string;
  statusLabel: string;
  statusTone: "jade" | "carbon";
}

interface TraceScenario {
  id: "stock" | "khqr" | "cod";
  chipLabel: string;
  chipIsKhmer: boolean;
  buyerHandle: string;
  buyerMessage: string;
  buyerIsKhmer: boolean;
  replyMessage: string;
  attachmentTitle: string;
  attachmentMeta: string;
  attachmentNote: string;
  totalDurationMs: string;
  steps: readonly [TraceStepItem, TraceStepItem, TraceStepItem];
}

interface PremotioToolTraceCopy {
  sectionTag: string;
  headingPrefix: string;
  headingAccent: string;
  headingSuffix: string;
  subtitle: string;
  chatCardTitle: string;
  chatChannelTag: string;
  samplePromptsLabel: string;
  replyTag: string;
  pausedBannerTitle: string;
  pausedBannerDetail: string;
  traceCardTitle: string;
  activeStatusPill: string;
  pausedStatusPill: string;
  pauseButtonLabel: string;
  resumeButtonLabel: string;
  resetButtonLabel: string;
  guardToolName: string;
  guardLabel: string;
  guardDetail: string;
  guardStatus: string;
  skippedStatus: string;
  runningStatus: string;
  queuedStatus: string;
  footerActivePrefix: string;
  footerPausedText: string;
  footerHonestyNote: string;
  scenarios: readonly [TraceScenario, TraceScenario, TraceScenario];
}

const TRACE_COPY: Record<LandingLang, PremotioToolTraceCopy> = {
  en: {
    sectionTag: "06 / Live Trace",
    headingPrefix: "See what happens behind one ",
    headingAccent: "(reply)",
    headingSuffix: "",
    subtitle:
      "Click a real Cambodian buyer DM below or pause AI in one tap to inspect the exact catalog, KHQR, and takeover checks TokoAI runs before answering.",
    chatCardTitle: "Buyer Chat Preview",
    chatChannelTag: "TikTok DM preview",
    samplePromptsLabel: "Try a buyer message",
    replyTag: "TokoAI reply",
    pausedBannerTitle: "AI paused — waiting for owner reply",
    pausedBannerDetail:
      "Automated generation and draft tools stop immediately on this thread. 0 AI tokens spent.",
    traceCardTitle: "TokoAI Tool Trace",
    activeStatusPill: "3 deterministic checks",
    pausedStatusPill: "0 AI tokens spent",
    pauseButtonLabel: "Pause AI",
    resumeButtonLabel: "Resume AI",
    resetButtonLabel: "Reset",
    guardToolName: "toko / check_human_takeover",
    guardLabel: "Human takeover flag active",
    guardDetail: "Thread locked for owner or staff reply before any model call",
    guardStatus: "Paused",
    skippedStatus: "Skipped",
    runningStatus: "Checking",
    queuedStatus: "Waiting",
    footerActivePrefix: "Simulated trace",
    footerPausedText: "Human takeover active · 0 AI tokens spent",
    footerHonestyNote:
      "Preview simulation — live TikTok delivery & bank webhooks stay paused during Early Access.",
    scenarios: [
      {
        id: "stock",
        chipLabel: "Bong aov ni mean size M ot? tlai ponman?",
        chipIsKhmer: false,
        buyerHandle: "@dara_khm",
        buyerMessage: "Bong aov ni mean size M ot? tlai ponman?",
        buyerIsKhmer: false,
        replyMessage:
          "ចាសបង អាវ Minimalist Work Jacket ពណ៌អូលីវ size M នៅមានស្តុក ៤ តម្លៃ $42.00 ណាបង។ បងចង់ដាក់កម្ម៉ង់មួយទេ?",
        attachmentTitle: "Minimalist Work Jacket — Olive Twill",
        attachmentMeta: "Size M · $42.00 · 4 left in saved catalog",
        attachmentNote: "Price & stock read directly from merchant catalog",
        totalDurationMs: "48 ms",
        steps: [
          {
            id: "intent",
            toolName: "toko / parse_khmer_intent",
            label: "Understand Khmeringlish question",
            detail: "Detected size M stock inquiry + price request",
            durationMs: "14 ms",
            statusLabel: "Matched",
            statusTone: "carbon",
          },
          {
            id: "catalog",
            toolName: "toko / check_saved_catalog",
            label: "Verify saved shop stock & price",
            detail: "Minimalist Work Jacket (Size M) · $42.00 · 4 in stock",
            durationMs: "21 ms",
            statusLabel: "In stock",
            statusTone: "jade",
          },
          {
            id: "khqr-ready",
            toolName: "toko / prepare_khqr_crc16",
            label: "Hold Bakong KHQR until buyer confirms",
            detail: "No order drafted yet — waits for explicit buyer quantity",
            durationMs: "13 ms",
            statusLabel: "Standby",
            statusTone: "carbon",
          },
        ],
      },
      {
        id: "khqr",
        chipLabel: "យក ២ ផ្ញើ QR មកបង",
        chipIsKhmer: true,
        buyerHandle: "@nita_pp",
        buyerMessage: "យក ២ ផ្ញើ QR មកបង",
        buyerIsKhmer: true,
        replyMessage:
          "ចាសបង បានកត់ត្រា Heavy Canvas Tote ចំនួន ២ សរុប $28.00 ជូនបងហើយ។ សូមស្កេន Bakong KHQR ខាងក្រោម ហើយម្ចាស់ហាងនឹងផ្ទៀងផ្ទាត់ជូនភ្លាមណាបង។",
        attachmentTitle: "KHQR Prep Slip · Order #TK-4109",
        attachmentMeta: "Qty 2 · $28.00 USD · EMVCo CRC-16",
        attachmentNote: "Owner confirms actual bank receipt before marking paid",
        totalDurationMs: "62 ms",
        steps: [
          {
            id: "intent",
            toolName: "toko / parse_khmer_intent",
            label: "Read Khmer purchase confirmation",
            detail: "Confirmed quantity 2 + Bakong QR payment request",
            durationMs: "16 ms",
            statusLabel: "Confirmed",
            statusTone: "carbon",
          },
          {
            id: "catalog",
            toolName: "toko / check_saved_catalog",
            label: "Reserve exact catalog stock",
            detail: "Heavy Canvas Tote (Natural Ecru) · 2 of 9 reserved · $28.00",
            durationMs: "24 ms",
            statusLabel: "Reserved",
            statusTone: "jade",
          },
          {
            id: "khqr",
            toolName: "toko / prepare_khqr_crc16",
            label: "Build EMVCo Bakong KHQR slip",
            detail: "$28.00 USD payload with CRC-16 checksum · owner verifies",
            durationMs: "22 ms",
            statusLabel: "Slip ready",
            statusTone: "jade",
          },
        ],
      },
      {
        id: "cod",
        chipLabel: "Can I pay COD in Phnom Penh?",
        chipIsKhmer: false,
        buyerHandle: "@sokha_pp",
        buyerMessage: "Can I pay COD in Phnom Penh?",
        buyerIsKhmer: false,
        replyMessage:
          "ចាសបង អាចបង់ប្រាក់ពេលទទួលទំនិញ (COD) នៅភ្នំពេញបានបង។ ថ្លៃដឹក $1.50 ហើយសូមបងផ្ញើលេខទូរស័ព្ទ និងទីតាំងមកបង ដើម្បីហាងរៀបចំបង្កាន់ដៃដឹកជូន។",
        attachmentTitle: "COD Order Draft · Phnom Penh",
        attachmentMeta: "Manual courier dispatch · Owner attests cash receipt",
        attachmentNote: "Delivery handover never settles COD automatically",
        totalDurationMs: "55 ms",
        steps: [
          {
            id: "intent",
            toolName: "toko / parse_khmer_intent",
            label: "Detect COD & Phnom Penh zone",
            detail: "Identified cash-on-delivery request inside Phnom Penh",
            durationMs: "15 ms",
            statusLabel: "Matched",
            statusTone: "carbon",
          },
          {
            id: "catalog",
            toolName: "toko / check_saved_catalog",
            label: "Check store rules & delivery fee",
            detail: "Phnom Penh COD enabled · standard delivery rule $1.50",
            durationMs: "19 ms",
            statusLabel: "Allowed",
            statusTone: "jade",
          },
          {
            id: "cod",
            toolName: "toko / create_cod_draft",
            label: "Prepare manual COD order draft",
            detail: "Waits for phone/landmark; owner records cash receipt later",
            durationMs: "21 ms",
            statusLabel: "Drafted",
            statusTone: "jade",
          },
        ],
      },
    ],
  },
  kh: {
    sectionTag: "០៦ / ជំហានផ្ទៀងផ្ទាត់ពិត",
    headingPrefix: "មើលអ្វីដែលកើតឡើងនៅពីក្រោយការឆ្លើយ ",
    headingAccent: "(សារមួយ)",
    headingSuffix: "",
    subtitle:
      "ចុចជ្រើសរើសសារភ្ញៀវខាងក្រោម ឬចុចផ្អាក AI ភ្លាមៗ ដើម្បីមើលជំហានផ្ទៀងផ្ទាត់ស្តុក Bakong KHQR និងការផ្ទេរឱ្យម្ចាស់ហាងឆ្លើយ។",
    chatCardTitle: "គំរូប្រអប់សារភ្ញៀវ",
    chatChannelTag: "គំរូសារ TikTok DM",
    samplePromptsLabel: "សាកល្បងសារភ្ញៀវ",
    replyTag: "ការឆ្លើយរបស់ TokoAI",
    pausedBannerTitle: "បានផ្អាក AI — កំពុងរង់ចាំម្ចាស់ហាងឆ្លើយ",
    pausedBannerDetail:
      "ការបង្កើតសារស្វ័យប្រវត្តិ និងឧបករណ៍កត់ត្រាត្រូវបានផ្អាកភ្លាមលើសារនេះ។ ប្រើ AI token ០។",
    traceCardTitle: "ដំណើរការឧបករណ៍ TokoAI",
    activeStatusPill: "ផ្ទៀងផ្ទាត់ ៣ ជំហាន",
    pausedStatusPill: "ប្រើ AI token ០",
    pauseButtonLabel: "ផ្អាក AI",
    resumeButtonLabel: "បើក AI វិញ",
    resetButtonLabel: "កំណត់ឡើងវិញ",
    guardToolName: "toko / check_human_takeover",
    guardLabel: "កំពុងបើកការឆ្លើយដោយមនុស្ស",
    guardDetail: "បានផ្អាក AI មុនពេលហៅម៉ូដែល ដើម្បីឱ្យម្ចាស់ហាង ឬបុគ្គលិកឆ្លើយផ្ទាល់",
    guardStatus: "បានផ្អាក",
    skippedStatus: "រំលង",
    runningStatus: "កំពុងពិនិត្យ",
    queuedStatus: "រង់ចាំ",
    footerActivePrefix: "គំរូដំណើរការ",
    footerPausedText: "កំពុងឆ្លើយដោយមនុស្ស · ប្រើ AI token ០",
    footerHonestyNote:
      "គំរូសាកល្បង — ការផ្ញើសារ TikTok ផ្ទាល់ និងការភ្ជាប់ធនាគារស្វ័យប្រវត្តិនៅផ្អាកសិនក្នុងដំណាក់កាលសាកល្បង។",
    scenarios: [
      {
        id: "stock",
        chipLabel: "Bong aov ni mean size M ot? tlai ponman?",
        chipIsKhmer: false,
        buyerHandle: "@dara_khm",
        buyerMessage: "Bong aov ni mean size M ot? tlai ponman?",
        buyerIsKhmer: false,
        replyMessage:
          "ចាសបង អាវ Minimalist Work Jacket ពណ៌អូលីវ size M នៅមានស្តុក ៤ តម្លៃ $42.00 ណាបង។ បងចង់ដាក់កម្ម៉ង់មួយទេ?",
        attachmentTitle: "Minimalist Work Jacket — ពណ៌អូលីវ",
        attachmentMeta: "ទំហំ M · $42.00 · នៅសល់ ៤ ក្នុងបញ្ជីហាង",
        attachmentNote: "តម្លៃ និងស្តុកអានផ្ទាល់ពីបញ្ជីទំនិញរបស់ហាង",
        totalDurationMs: "48 ms",
        steps: [
          {
            id: "intent",
            toolName: "toko / parse_khmer_intent",
            label: "យល់សំណួរជាភាសាខ្មែរឡាតាំង",
            detail: "ចាប់បានការសួររកទំហំ M និងតម្លៃទំនិញ",
            durationMs: "14 ms",
            statusLabel: "ត្រឹមត្រូវ",
            statusTone: "carbon",
          },
          {
            id: "catalog",
            toolName: "toko / check_saved_catalog",
            label: "ផ្ទៀងផ្ទាត់ស្តុក និងតម្លៃក្នុងហាង",
            detail: "Minimalist Work Jacket (Size M) · $42.00 · នៅសល់ ៤",
            durationMs: "21 ms",
            statusLabel: "មានស្តុក",
            statusTone: "jade",
          },
          {
            id: "khqr-ready",
            toolName: "toko / prepare_khqr_crc16",
            label: "រង់ចាំភ្ញៀវបញ្ជាក់មុនបង្កើត KHQR",
            detail: "មិនទាន់បង្កើតបង្កាន់ដៃទេ — រង់ចាំភ្ញៀវប្រាប់ចំនួនជាក់លាក់",
            durationMs: "13 ms",
            statusLabel: "រង់ចាំ",
            statusTone: "carbon",
          },
        ],
      },
      {
        id: "khqr",
        chipLabel: "យក ២ ផ្ញើ QR មកបង",
        chipIsKhmer: true,
        buyerHandle: "@nita_pp",
        buyerMessage: "យក ២ ផ្ញើ QR មកបង",
        buyerIsKhmer: true,
        replyMessage:
          "ចាសបង បានកត់ត្រា Heavy Canvas Tote ចំនួន ២ សរុប $28.00 ជូនបងហើយ។ សូមស្កេន Bakong KHQR ខាងក្រោម ហើយម្ចាស់ហាងនឹងផ្ទៀងផ្ទាត់ជូនភ្លាមណាបង។",
        attachmentTitle: "បង្កាន់ដៃ KHQR · កម្ម៉ង់ #TK-4109",
        attachmentMeta: "ចំនួន ២ · $28.00 USD · EMVCo CRC-16",
        attachmentNote: "ម្ចាស់ហាងផ្ទៀងផ្ទាត់ប្រាក់ចូលធនាគារមុនដាក់ថាបានបង់",
        totalDurationMs: "62 ms",
        steps: [
          {
            id: "intent",
            toolName: "toko / parse_khmer_intent",
            label: "អានការបញ្ជាក់ទិញជាភាសាខ្មែរ",
            detail: "ចាប់បានចំនួន ២ និងការសុំលេខ QR បង់ប្រាក់",
            durationMs: "16 ms",
            statusLabel: "បញ្ជាក់",
            statusTone: "carbon",
          },
          {
            id: "catalog",
            toolName: "toko / check_saved_catalog",
            label: "កក់ស្តុកតាមចំនួនជាក់ស្តែង",
            detail: "Heavy Canvas Tote (Ecru) · កក់ ២ ក្នុងចំណោម ៩ · $28.00",
            durationMs: "24 ms",
            statusLabel: "បានកក់",
            statusTone: "jade",
          },
          {
            id: "khqr",
            toolName: "toko / prepare_khqr_crc16",
            label: "រៀបចំបង្កាន់ដៃ Bakong KHQR",
            detail: "ទម្រង់ EMVCo CRC-16 $28.00 USD · ម្ចាស់ហាងជាអ្នកផ្ទៀងផ្ទាត់",
            durationMs: "22 ms",
            statusLabel: "រួចរាល់",
            statusTone: "jade",
          },
        ],
      },
      {
        id: "cod",
        chipLabel: "Can I pay COD in Phnom Penh?",
        chipIsKhmer: false,
        buyerHandle: "@sokha_pp",
        buyerMessage: "Can I pay COD in Phnom Penh?",
        buyerIsKhmer: false,
        replyMessage:
          "ចាសបង អាចបង់ប្រាក់ពេលទទួលទំនិញ (COD) នៅភ្នំពេញបានបង។ ថ្លៃដឹក $1.50 ហើយសូមបងផ្ញើលេខទូរស័ព្ទ និងទីតាំងមកបង ដើម្បីហាងរៀបចំបង្កាន់ដៃដឹកជូន។",
        attachmentTitle: "បង្កាន់ដៃ COD · ភ្នំពេញ",
        attachmentMeta: "រៀបចំដឹកដោយផ្ទាល់ · ម្ចាស់ហាងបញ្ជាក់ប្រាក់សុទ្ធ",
        attachmentNote: "ការប្រគល់ទំនិញមិនអាចកាត់ថាបានទទួលប្រាក់ស្វ័យប្រវត្តិទេ",
        totalDurationMs: "55 ms",
        steps: [
          {
            id: "intent",
            toolName: "toko / parse_khmer_intent",
            label: "សម្គាល់ការសុំបង់ COD និងតំបន់ដឹក",
            detail: "ចាប់បានសំណើបង់ប្រាក់ពេលទទួលទំនិញនៅភ្នំពេញ",
            durationMs: "15 ms",
            statusLabel: "ត្រឹមត្រូវ",
            statusTone: "carbon",
          },
          {
            id: "catalog",
            toolName: "toko / check_saved_catalog",
            label: "ពិនិត្យលក្ខខណ្ឌហាង និងថ្លៃដឹក",
            detail: "អនុញ្ញាត COD ភ្នំពេញ · ថ្លៃដឹកស្តង់ដារ $1.50",
            durationMs: "19 ms",
            statusLabel: "អនុញ្ញាត",
            statusTone: "jade",
          },
          {
            id: "cod",
            toolName: "toko / create_cod_draft",
            label: "រៀបចំបង្កាន់ដៃ COD ទុកមុន",
            detail: "រង់ចាំលេខទូរស័ព្ទ និងទីតាំង · ម្ចាស់ហាងកត់ត្រាការទទួលប្រាក់",
            durationMs: "21 ms",
            statusLabel: "បានរៀបចំ",
            statusTone: "jade",
          },
        ],
      },
    ],
  },
};

export function PremotioToolTrace({ lang }: { lang: LandingLang }) {
  const [selectedIndex, setSelectedIndex] = useState(0);
  const [aiPaused, setAiPaused] = useState(false);
  const [completedSteps, setCompletedSteps] = useState(3);
  const [runNonce, setRunNonce] = useState(0);
  const reducedMotion = usePrefersReducedMotion();

  const copy = TRACE_COPY[lang];
  const scenario = copy.scenarios[selectedIndex] ?? copy.scenarios[0];
  const khClass =
    lang === "kh" ? "font-khmer leading-relaxed tracking-normal" : "";

  useEffect(() => {
    if (aiPaused || reducedMotion) {
      return;
    }

    const t0 = window.setTimeout(() => setCompletedSteps(0), 0);
    const t1 = window.setTimeout(() => setCompletedSteps(1), 170);
    const t2 = window.setTimeout(() => setCompletedSteps(2), 390);
    const t3 = window.setTimeout(() => setCompletedSteps(3), 620);

    return () => {
      window.clearTimeout(t0);
      window.clearTimeout(t1);
      window.clearTimeout(t2);
      window.clearTimeout(t3);
    };
  }, [selectedIndex, aiPaused, runNonce, reducedMotion]);

  const effectiveCompleted = aiPaused ? 0 : reducedMotion ? 3 : completedSteps;

  const handleSelectScenario = (index: number) => {
    setSelectedIndex(index);
    setRunNonce((n) => n + 1);
  };

  const handleTogglePause = () => {
    setAiPaused((prev) => {
      const next = !prev;
      if (!next) {
        setRunNonce((n) => n + 1);
      }
      return next;
    });
  };

  const handleReset = () => {
    setAiPaused(false);
    setSelectedIndex(0);
    setRunNonce((n) => n + 1);
  };

  return (
    <section
      id="live-trace"
      className="bg-white py-24 sm:py-32 border-t border-black/[0.06] scroll-mt-16"
    >
      <div className="mx-auto max-w-7xl px-4 sm:px-6">
        {/* Editorial Header */}
        <div className="mx-auto max-w-3xl text-center">
          <p
            className={`mb-5 text-xs font-medium text-[#6E6E73] ${
              lang === "kh"
                ? "font-khmer leading-relaxed tracking-normal"
                : "font-display tracking-[0.04em] tabular-nums"
            }`}
          >
            {copy.sectionTag}
          </p>

          <h2
            className={`text-[#1D1D1F] ${
              lang === "kh"
                ? "font-khmer text-[2rem] sm:text-[2.65rem] lg:text-[3.1rem] font-semibold leading-[1.35] tracking-normal"
                : "font-display text-[2.625rem] sm:text-[3.25rem] lg:text-[3.625rem] font-bold tracking-[-0.04em] leading-[0.98]"
            }`}
          >
            {copy.headingPrefix}
            <span className="text-[#00897B]">{copy.headingAccent}</span>
            {copy.headingSuffix}
          </h2>

          <p
            className={`mx-auto mt-5 max-w-2xl text-base sm:text-[1.0625rem] text-[#6E6E73] ${
              lang === "kh"
                ? "font-khmer leading-relaxed tracking-normal"
                : "leading-[1.6]"
            }`}
          >
            {copy.subtitle}
          </p>
        </div>

        {/* Premotio Floating Split Grid */}
        <div className="mt-14 sm:mt-16 grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8 items-stretch">
          {/* Left Floating Card: Buyer Chat Preview */}
          <div className="lg:col-span-6 flex flex-col justify-between rounded-[28px] border border-black/[0.08] bg-[#FAFAFC] p-5 sm:p-7 shadow-[0_28px_70px_-32px_rgba(13,13,16,0.16)]">
            <div>
              {/* Card Header */}
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-black/[0.08] pb-4">
                <div className="flex items-center gap-2.5 min-w-0">
                  <span
                    aria-hidden="true"
                    className={`h-2 w-2 shrink-0 rounded-full transition-colors duration-300 ${
                      aiPaused ? "bg-[#DC2626]" : "bg-[#00897B]"
                    }`}
                  />
                  <h3
                    className={`text-sm sm:text-[15px] font-semibold text-[#1D1D1F] ${
                      lang === "kh"
                        ? "font-khmer leading-relaxed tracking-normal"
                        : "font-display tracking-[-0.02em]"
                    }`}
                  >
                    {copy.chatCardTitle}
                  </h3>
                </div>
                <span
                  className={`rounded-full border border-black/[0.08] bg-white px-3 py-1 text-[11px] font-medium text-[#6E6E73] ${khClass}`}
                >
                  {copy.chatChannelTag}
                </span>
              </div>

              {/* Sample Cambodian Buyer DM Chips */}
              <div className="mt-5">
                <p
                  className={`text-xs font-medium text-[#6E6E73] mb-2.5 ${khClass}`}
                >
                  {copy.samplePromptsLabel}
                </p>
                <div
                  role="group"
                  aria-label={copy.samplePromptsLabel}
                  className="flex flex-wrap gap-2"
                >
                  {copy.scenarios.map((item, idx) => {
                    const isSelected = idx === selectedIndex;
                    return (
                      <button
                        key={item.id}
                        type="button"
                        aria-pressed={isSelected}
                        onClick={() => handleSelectScenario(idx)}
                        className={`min-h-10 rounded-full border px-3.5 py-2 text-left text-xs sm:text-[13px] font-medium transition-all duration-200 toko-ease focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] ${
                          isSelected
                            ? "border-[#1D1D1F] bg-[#1D1D1F] text-white shadow-xs"
                            : "border-black/[0.08] bg-white text-[#1D1D1F] hover:border-black/20 hover:bg-[#F6F7F9]"
                        } ${
                          item.chipIsKhmer
                            ? "font-khmer leading-relaxed tracking-normal"
                            : ""
                        }`}
                      >
                        {item.chipLabel}
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* Conversation Thread */}
              <div
                aria-live="polite"
                className="mt-6 space-y-4 rounded-[22px] border border-black/[0.08] bg-white p-4 sm:p-5"
              >
                {/* Buyer Bubble */}
                <div
                  key={`buyer-${scenario.id}-${runNonce}`}
                  className="toko-msg-enter max-w-[92%]"
                >
                  <div className="mb-1.5 flex items-center gap-2 text-[11px] text-[#6E6E73]">
                    <span className="font-medium text-[#1D1D1F]">
                      {scenario.buyerHandle}
                    </span>
                    <span aria-hidden="true">·</span>
                    <span>DM</span>
                  </div>
                  <div
                    className={`inline-block rounded-2xl rounded-tl-md bg-[#1D1D1F] px-4 py-3 text-sm text-[#F5F5F7] shadow-2xs ${
                      scenario.buyerIsKhmer
                        ? "font-khmer leading-relaxed tracking-normal"
                        : "leading-[1.5]"
                    }`}
                  >
                    &ldquo;{scenario.buyerMessage}&rdquo;
                  </div>
                </div>

                {/* TokoAI Deterministic Reply OR Human Takeover Paused Banner */}
                {aiPaused ? (
                  <div
                    key={`paused-${scenario.id}`}
                    className="toko-msg-enter rounded-2xl border border-[#DC2626]/20 bg-[#FEF2F2] p-4"
                  >
                    <div className="flex items-center gap-2 text-xs font-semibold text-[#B91C1C]">
                      <span
                        aria-hidden="true"
                        className="h-2 w-2 shrink-0 rounded-full bg-[#DC2626]"
                      />
                      <span className={khClass}>{copy.pausedBannerTitle}</span>
                    </div>
                    <p
                      className={`mt-1.5 text-xs sm:text-[13px] text-[#7F1D1D]/85 ${
                        lang === "kh"
                          ? "font-khmer leading-relaxed tracking-normal"
                          : "leading-[1.55]"
                      }`}
                    >
                      {copy.pausedBannerDetail}
                    </p>
                  </div>
                ) : (
                  <div
                    key={`reply-${scenario.id}-${runNonce}`}
                    className={`toko-msg-enter ml-auto max-w-[95%] transition-opacity duration-300 ${
                      effectiveCompleted >= 3 ? "opacity-100" : "opacity-65"
                    }`}
                  >
                    <div className="mb-1.5 flex items-center justify-end gap-1.5 text-[11px] font-medium text-[#00897B]">
                      <span
                        aria-hidden="true"
                        className="h-1.5 w-1.5 rounded-full bg-[#00897B]"
                      />
                      <span className={khClass}>{copy.replyTag}</span>
                    </div>
                    <div className="rounded-2xl rounded-tr-md border border-[#00897B]/20 bg-white p-4 shadow-2xs">
                      <p className="font-khmer text-[13px] sm:text-sm leading-relaxed tracking-normal text-[#1D1D1F]">
                        &ldquo;{scenario.replyMessage}&rdquo;
                      </p>

                      {/* Structured Catalog / Slip Context Strip */}
                      <div className="mt-3.5 rounded-xl border border-black/[0.08] bg-[#F6F7F9] px-3.5 py-2.5">
                        <p
                          className={`text-xs font-semibold text-[#1D1D1F] ${khClass}`}
                        >
                          {scenario.attachmentTitle}
                        </p>
                        <p
                          className={`mt-0.5 text-[11px] tabular-nums text-[#6E6E73] ${khClass}`}
                        >
                          {scenario.attachmentMeta}
                        </p>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Quiet Bottom Truth Line */}
            <div className="mt-4 flex items-center gap-2 pt-3.5 border-t border-black/[0.08] text-xs text-[#6E6E73]">
              <ShieldCheck
                size={14}
                aria-hidden="true"
                className="shrink-0 text-[#00897B]"
              />
              <span className={khClass}>
                {aiPaused ? copy.pausedBannerTitle : scenario.attachmentNote}
              </span>
            </div>
          </div>

          {/* Right Floating Card: TokoAI Tool Trace */}
          <div className="lg:col-span-6 flex flex-col justify-between rounded-[28px] border border-black/[0.08] bg-[#FAFAFC] p-5 sm:p-7 shadow-[0_28px_70px_-32px_rgba(13,13,16,0.16)]">
            <div>
              {/* Trace Header + Controls */}
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-black/[0.08] pb-4">
                <div className="flex flex-wrap items-center gap-2.5 min-w-0">
                  <h3
                    className={`text-sm sm:text-[15px] font-semibold text-[#1D1D1F] ${
                      lang === "kh"
                        ? "font-khmer leading-relaxed tracking-normal"
                        : "font-display tracking-[-0.02em]"
                    }`}
                  >
                    {copy.traceCardTitle}
                  </h3>
                  <span
                    className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-[11px] font-medium tabular-nums ${
                      aiPaused
                        ? "bg-[#FEF2F2] text-[#B91C1C]"
                        : "bg-[#00897B]/10 text-[#00897B]"
                    } ${khClass}`}
                  >
                    <span
                      aria-hidden="true"
                      className={`h-1.5 w-1.5 rounded-full ${
                        aiPaused ? "bg-[#DC2626]" : "bg-[#00897B]"
                      }`}
                    />
                    {aiPaused ? copy.pausedStatusPill : copy.activeStatusPill}
                  </span>
                </div>

                {/* 1-Tap Pause AI + Reset */}
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    aria-pressed={aiPaused}
                    onClick={handleTogglePause}
                    className={`inline-flex min-h-10 items-center gap-1.5 rounded-full border px-3.5 text-xs font-medium transition-all duration-200 toko-ease focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] ${
                      aiPaused
                        ? "border-[#1D1D1F] bg-[#1D1D1F] text-white hover:bg-black"
                        : "border-black/[0.10] bg-white text-[#1D1D1F] hover:border-black/25 hover:bg-[#F5F5F7]"
                    } ${khClass}`}
                  >
                    {aiPaused ? (
                      <Play size={13} aria-hidden="true" />
                    ) : (
                      <Pause size={13} aria-hidden="true" />
                    )}
                    <span>
                      {aiPaused
                        ? copy.resumeButtonLabel
                        : copy.pauseButtonLabel}
                    </span>
                  </button>

                  <button
                    type="button"
                    onClick={handleReset}
                    className={`inline-flex min-h-10 items-center gap-1.5 rounded-full border border-black/[0.08] bg-white px-3 text-xs font-medium text-[#6E6E73] hover:text-[#1D1D1F] hover:bg-[#F6F7F9] transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#1D1D1F] ${khClass}`}
                  >
                    <RotateCcw size={13} aria-hidden="true" />
                    <span>{copy.resetButtonLabel}</span>
                  </button>
                </div>
              </div>

              {/* Human Takeover Short-Circuit Row when Paused */}
              {aiPaused && (
                <div className="toko-msg-enter mt-5 rounded-2xl border border-[#DC2626]/20 bg-[#FEF2F2]/75 px-4 py-3.5">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono text-xs font-medium text-[#991B1B]">
                      {copy.guardToolName}
                    </span>
                    <div className="flex items-center gap-2 shrink-0">
                      <span className="text-[11px] font-medium tabular-nums text-[#991B1B]/75">
                        0 ms
                      </span>
                      <span
                        className={`rounded-full bg-[#FEE2E2] px-2.5 py-0.5 text-[11px] font-medium text-[#B91C1C] ${khClass}`}
                      >
                        {copy.guardStatus}
                      </span>
                    </div>
                  </div>
                  <p
                    className={`mt-1.5 text-sm font-medium text-[#7F1D1D] ${khClass}`}
                  >
                    {copy.guardLabel}
                  </p>
                  <p
                    className={`mt-0.5 text-xs text-[#7F1D1D]/80 ${
                      lang === "kh"
                        ? "font-khmer leading-relaxed tracking-normal"
                        : "leading-[1.5]"
                    }`}
                  >
                    {copy.guardDetail}
                  </p>
                </div>
              )}

              {/* 3 Deterministic Backend Tool Steps */}
              <ol className="mt-5 space-y-3" aria-label={copy.traceCardTitle}>
                {scenario.steps.map((step, idx) => {
                  const isDone = !aiPaused && effectiveCompleted > idx;
                  const isRunning = !aiPaused && effectiveCompleted === idx;

                  return (
                    <li
                      key={`${scenario.id}-${step.id}`}
                      className={`rounded-2xl border px-4 py-3.5 transition-all duration-300 toko-ease ${
                        aiPaused
                          ? "border-black/[0.07] bg-white/60 opacity-55"
                          : isDone
                            ? "border-black/[0.08] bg-white shadow-2xs"
                            : isRunning
                              ? "border-[#00897B]/40 bg-white shadow-2xs"
                              : "border-black/[0.06] bg-white/55 opacity-60"
                      }`}
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div className="flex items-center gap-2.5 min-w-0">
                          <span
                            aria-hidden="true"
                            className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-[11px] font-medium tabular-nums transition-colors duration-300 ${
                              aiPaused
                                ? "bg-black/[0.06] text-[#86868B]"
                                : isDone
                                  ? step.statusTone === "jade"
                                    ? "bg-[#00897B] text-white"
                                    : "bg-[#1D1D1F] text-white"
                                  : isRunning
                                    ? "border border-[#00897B] text-[#00897B] bg-white"
                                    : "bg-black/[0.06] text-[#86868B]"
                            }`}
                          >
                            {aiPaused ? (
                              <Slash size={11} />
                            ) : isDone ? (
                              <Check size={12} />
                            ) : (
                              idx + 1
                            )}
                          </span>

                          <span className="truncate font-mono text-xs font-medium text-[#1D1D1F]">
                            {step.toolName}
                          </span>
                        </div>

                        <div className="flex items-center gap-2 shrink-0">
                          <span className="text-[11px] font-medium tabular-nums text-[#86868B]">
                            {aiPaused ? "—" : step.durationMs}
                          </span>
                          <span
                            className={`rounded-full px-2.5 py-0.5 text-[11px] font-medium ${
                              aiPaused
                                ? "bg-black/[0.05] text-[#6E6E73]"
                                : isDone
                                  ? step.statusTone === "jade"
                                    ? "bg-[#00897B]/12 text-[#00897B]"
                                    : "bg-[#1D1D1F]/8 text-[#1D1D1F]"
                                  : isRunning
                                    ? "bg-[#00897B]/10 text-[#00897B]"
                                    : "bg-black/[0.05] text-[#86868B]"
                            } ${khClass}`}
                          >
                            {aiPaused
                              ? copy.skippedStatus
                              : isDone
                                ? step.statusLabel
                                : isRunning
                                  ? copy.runningStatus
                                  : copy.queuedStatus}
                          </span>
                        </div>
                      </div>

                      <div className="mt-2 pl-8">
                        <p
                          className={`text-sm font-medium text-[#1D1D1F] ${khClass}`}
                        >
                          {step.label}
                        </p>
                        <p
                          className={`mt-0.5 text-xs text-[#6E6E73] ${
                            lang === "kh"
                              ? "font-khmer leading-relaxed tracking-normal"
                              : "leading-[1.5]"
                          }`}
                        >
                          {step.detail}
                        </p>
                      </div>
                    </li>
                  );
                })}
              </ol>
            </div>

            {/* Footer Telemetry & Honesty Bar */}
            <div className="mt-5 border-t border-black/[0.08] pt-3.5">
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                <span
                  className={`font-medium tabular-nums ${
                    aiPaused ? "text-[#B91C1C]" : "text-[#1D1D1F]"
                  } ${khClass}`}
                >
                  {aiPaused
                    ? copy.footerPausedText
                    : `${copy.footerActivePrefix} · ${scenario.totalDurationMs}`}
                </span>
              </div>
              <p
                className={`mt-1 text-[11px] text-[#86868B] ${
                  lang === "kh"
                    ? "font-khmer leading-relaxed tracking-normal"
                    : "leading-[1.5]"
                }`}
              >
                {copy.footerHonestyNote}
              </p>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
