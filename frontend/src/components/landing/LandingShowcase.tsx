"use client";

import { useEffect, useState } from "react";
import Image from "next/image";
import {
  CheckCircle2,
  MapPin,
  PackageCheck,
  PauseCircle,
  PlayCircle,
  RotateCcw,
  Search,
  SendHorizontal,
  ShieldCheck,
} from "lucide-react";
import type { LandingLang } from "./types";
import { useInViewOnce, usePrefersReducedMotion } from "./motion-hooks";

type ScenarioId = "khmer" | "khmeringlish" | "khqr";
type CatalogScenarioId = "khmer" | "khmeringlish";

interface LocalizedText {
  en: string;
  kh: string;
}

interface ChatTurn {
  id: string;
  buyerMessage: string;
  buyerIsKhmer: boolean;
  buyerTime: string;
  replyMessage: string;
  replyTime: string;
}

interface CatalogMatchData {
  imageSrc: string;
  imageAlt: LocalizedText;
  productName: LocalizedText;
  sku: string;
  priceUsd: string;
  approxKhr: string;
  stockCount: number;
  sizes: readonly string[];
  matchedSize: string;
}

interface ScenarioConfig {
  id: ScenarioId;
  tabLabel: LocalizedText;
  buyerHandle: string;
  buyerInitials: string;
  checkIcon: "catalog" | "search" | "shield";
  checkText: LocalizedText;
  turns: readonly [ChatTurn, ChatTurn];
  catalog?: CatalogMatchData;
}

const SCENARIOS: readonly ScenarioConfig[] = [
  {
    id: "khmer",
    tabLabel: {
      en: "Spoken Khmer",
      kh: "ខ្មែរធម្មជាតិ",
    },
    buyerHandle: "@sreyneath_pp",
    buyerInitials: "SN",
    checkIcon: "catalog",
    checkText: {
      en: "Saved catalog match · SKU-TEE-BLK · 14 in stock",
      kh: "ផ្ទៀងផ្ទាត់បញ្ជីទំនិញ · SKU-TEE-BLK · នៅសល់ ១៤",
    },
    turns: [
      {
        id: "khmer-1",
        buyerMessage:
          "បង អាវយឺតខ្មៅ oversized មានស្តុកអត់? តម្លៃប៉ុន្មានដែរ?",
        buyerIsKhmer: true,
        buyerTime: "10:14 AM",
        replyMessage:
          "ចាសបង អាវយឺតខ្មៅ Oversized នៅមានស្តុក ១៤ អាវ តម្លៃ $19.00 (ប្រហែល 78,000 ៛)។ មានទំហំ M, L និង XL បងចង់យកទំហំណាដែរ?",
        replyTime: "10:14 AM",
      },
      {
        id: "khmer-2",
        buyerMessage: "យក Size L មួយបង ដឹកក្នុងភ្នំពេញប៉ុន្មាន?",
        buyerIsKhmer: true,
        buyerTime: "10:15 AM",
        replyMessage:
          "បានបង Size L នៅមានស្តុក ដឹកក្នុងភ្នំពេញ $1.50 ដល់ក្នុងថ្ងៃ។ ផ្ញើលេខទូរស័ព្ទ និងទីតាំងមកបង ខ្ញុំកត់កម្ម៉ង់ជូនភ្លាម។",
        replyTime: "10:15 AM",
      },
    ],
    catalog: {
      imageSrc: "/images/landing/streetwear-tee.png",
      imageAlt: {
        en: "Oversized Heavy Tee in black from sample shop catalog",
        kh: "អាវយឺតខ្មៅ Oversized ក្នុងបញ្ជីទំនិញគំរូ",
      },
      productName: {
        en: "Oversized Heavy Tee — Black",
        kh: "អាវយឺតខ្មៅ Oversized",
      },
      sku: "SKU-TEE-BLK",
      priceUsd: "$19.00 USD",
      approxKhr: "~78,000 ៛",
      stockCount: 14,
      sizes: ["M", "L", "XL"],
      matchedSize: "L",
    },
  },
  {
    id: "khmeringlish",
    tabLabel: {
      en: "Khmeringlish",
      kh: "ខ្មែរឡាតាំង",
    },
    buyerHandle: "@vichea_k",
    buyerInitials: "VK",
    checkIcon: "search",
    checkText: {
      en: "Understood Khmeringlish · Matched SKU-JEANS-01",
      kh: "យល់ខ្មែរឡាតាំង · ត្រូវនឹង SKU-JEANS-01",
    },
    turns: [
      {
        id: "khmeringlish-1",
        buyerMessage:
          "Bong, jean khao veyng size 32 mean stock ot? Tlai ponman?",
        buyerIsKhmer: false,
        buyerTime: "10:21 AM",
        replyMessage:
          "បាទបង ខោខៅប៊យវែង Indigo ទំហំ 32 នៅមានស្តុក ៦ ខោ តម្លៃ $28.00 (ប្រហែល 115,000 ៛)។ មានទំហំ 30, 32 និង 34 បង។",
        replyTime: "10:21 AM",
      },
      {
        id: "khmeringlish-2",
        buyerMessage: "Ok bong, yok 32 muy. Ban baeu COD ot?",
        buyerIsKhmer: false,
        buyerTime: "10:22 AM",
        replyMessage:
          "បានបង អាចបង់ពេលទទួលទំនិញ (COD) ឬស្កេន Bakong KHQR ក៏បាន។ ផ្ញើលេខទូរស័ព្ទ និងទីតាំងមកបង ខ្ញុំកត់ទុកជូនភ្លាម។",
        replyTime: "10:22 AM",
      },
    ],
    catalog: {
      imageSrc: "/images/landing/relaxed-denim.png",
      imageAlt: {
        en: "Relaxed Straight Jeans in indigo from sample shop catalog",
        kh: "ខោខៅប៊យវែងពណ៌ Indigo ក្នុងបញ្ជីទំនិញគំរូ",
      },
      productName: {
        en: "Relaxed Straight Jeans — Indigo",
        kh: "ខោខៅប៊យវែង — Indigo",
      },
      sku: "SKU-JEANS-01",
      priceUsd: "$28.00 USD",
      approxKhr: "~115,000 ៛",
      stockCount: 6,
      sizes: ["30", "32", "34"],
      matchedSize: "32",
    },
  },
  {
    id: "khqr",
    tabLabel: {
      en: "Bakong KHQR",
      kh: "Bakong KHQR",
    },
    buyerHandle: "@dara_pp",
    buyerInitials: "DP",
    checkIcon: "shield",
    checkText: {
      en: "Order #ORD-8821 ready · EMVCo KHQR CRC-16",
      kh: "រៀបចំការបញ្ជាទិញ #ORD-8821 · EMVCo KHQR CRC-16",
    },
    turns: [
      {
        id: "khqr-1",
        buyerMessage:
          "យកអាវយឺតខ្មៅ Size L ១ ផ្ញើមកផ្លូវ ២០០៤ ភ្នំពេញ លេខ 012 884 921 សុំ QR បង់លុយផងបង",
        buyerIsKhmer: true,
        buyerTime: "10:28 AM",
        replyMessage:
          "ចាសបង អរគុណច្រើន! ខ្ញុំបានកត់ការបញ្ជាទិញ #ORD-8821 អាវយឺតខ្មៅ Size L ១ តម្លៃ $19.00 ផ្ញើទៅផ្លូវ ២០០៤ ភ្នំពេញ (012 884 921) រួចហើយ។ បងអាចស្កេន Bakong KHQR ខាងនេះដើម្បីទូទាត់។",
        replyTime: "10:28 AM",
      },
      {
        id: "khqr-2",
        buyerMessage: "បាទបង ខ្ញុំស្កេនបង់ឥឡូវហើយ ពេលរួចផ្ញើវិក្កយបត្រមកឱ្យបងណា",
        buyerIsKhmer: true,
        buyerTime: "10:29 AM",
        replyMessage:
          "ចាសបង អរគុណ! ពេលបងបង់រួច ម្ចាស់ហាងនឹងពិនិត្យបញ្ជាក់លើគណនីធនាគារ ហើយរៀបចំដឹកជញ្ជូនជូនបងភ្លាម។",
        replyTime: "10:29 AM",
      },
    ],
  },
];

const UI_COPY = {
  en: {
    sectionSubtitle:
      "Switch scenarios, replay the live typing sequence, inspect saved catalog matching and Bakong KHQR slips, or pause AI for staff takeover.",
    consoleSubtitle: "Interactive inbox preview",
    scenarioGroupLabel: "Sample conversation scenarios",
    replay: "Replay",
    replayAria: "Replay conversation sequence",
    pauseAi: "Pause AI",
    aiPaused: "AI paused",
    channelTag: "TikTok DM · Sample",
    assistantLabel: "TokoAI",
    typingLabel: "TokoAI is checking stock",
    earlierReplyLabel: "Earlier reply before staff pause",
    pauseBannerTitle: "Automatic replies paused for this thread",
    pauseBannerBody:
      "TokoAI stops replying right away so your team can answer directly.",
    composerActive: "Your team can reply directly here",
    composerBadge: "Staff mode",
    threadFootnote: "Pulled from your saved shop catalog",
    panelCatalogTitle: "Saved catalog match",
    panelKhqrTitle: "Owner confirmation",
    inStockSuffix: "in stock",
    sizesLabel: "Available sizes",
    sizeGroupLabel: "Select a size to inspect",
    matchedSizePrefix: "Matched",
    selectedSizePrefix: "Selected",
    automationLabel: "Thread replies",
    automationActive: "Auto-reply active",
    automationPaused: "Paused for staff",
    catalogNote:
      "Prices and stock are always pulled from your saved shop catalog.",
    khqrHeaderCode: "Order #ORD-8821",
    khqrItemName: "Oversized Heavy Tee (L) × 1",
    khqrItemAlt: "Oversized Heavy Tee in black for order ORD-8821",
    khqrDelivery: "012 884 921 · St. 2004, Phnom Penh",
    khqrCodeLabel: "EMVCo CRC-16",
    khqrSvgAria: "Sample Bakong KHQR code preview for order ORD-8821",
    khqrStatusPending: "Waiting for owner confirmation",
    khqrStatusConfirmed: "Confirmed by owner (preview)",
    previewOwnerConfirmation: "Preview owner confirmation",
    resetSample: "Reset sample",
    khqrNote:
      "Preview only — live bank confirmation is paused and screenshots never mark an order paid.",
  },
  kh: {
    sectionSubtitle:
      "ប្តូរគំរូសន្ទនា ចាក់មើលការឆ្លើយតបឡើងវិញ ពិនិត្យការផ្ទៀងផ្ទាត់បញ្ជីទំនិញ និងគំរូ Bakong KHQR ឬផ្អាក AI ឱ្យបុគ្គលិកឆ្លើយផ្ទាល់។",
    consoleSubtitle: "គំរូប្រអប់សារសាកល្បង",
    scenarioGroupLabel: "ជម្រើសគំរូសន្ទនា",
    replay: "ចាក់ឡើងវិញ",
    replayAria: "ចាក់គំរូសន្ទនាឡើងវិញ",
    pauseAi: "ផ្អាក AI",
    aiPaused: "បានផ្អាក AI",
    channelTag: "សារ TikTok · គំរូ",
    assistantLabel: "TokoAI",
    typingLabel: "TokoAI កំពុងពិនិត្យស្តុក",
    earlierReplyLabel: "សារមុនពេលបុគ្គលិកផ្អាក AI",
    pauseBannerTitle: "បានផ្អាកការឆ្លើយតបស្វ័យប្រវត្តិសម្រាប់សន្ទនានេះ",
    pauseBannerBody:
      "TokoAI ឈប់ឆ្លើយភ្លាមៗ ដើម្បីឱ្យក្រុមការងាររបស់អ្នកអាចឆ្លើយតបដោយផ្ទាល់។",
    composerActive: "បុគ្គលិកអាចឆ្លើយដោយផ្ទាល់នៅទីនេះ",
    composerBadge: "របៀបបុគ្គលិក",
    threadFootnote: "ទាញចេញពីបញ្ជីទំនិញរបស់ហាង",
    panelCatalogTitle: "ទំនិញផ្ទៀងផ្ទាត់ពីបញ្ជីហាង",
    panelKhqrTitle: "ការបញ្ជាក់ដោយម្ចាស់ហាង",
    inStockSuffix: "ក្នុងស្តុក",
    sizesLabel: "ទំហំដែលមាន",
    sizeGroupLabel: "ជ្រើសរើសទំហំដើម្បីពិនិត្យ",
    matchedSizePrefix: "ត្រូវនឹង",
    selectedSizePrefix: "បានជ្រើស",
    automationLabel: "ការឆ្លើយតបសន្ទនា",
    automationActive: "AI កំពុងឆ្លើយស្វ័យប្រវត្តិ",
    automationPaused: "ផ្អាកសម្រាប់បុគ្គលិក",
    catalogNote:
      "តម្លៃ និងស្តុកត្រូវបានទាញចេញពីបញ្ជីទំនិញពិតរបស់ហាងជានិច្ច។",
    khqrHeaderCode: "ការបញ្ជាទិញ #ORD-8821",
    khqrItemName: "អាវយឺតខ្មៅ Oversized (L) × 1",
    khqrItemAlt: "អាវយឺតខ្មៅ Oversized សម្រាប់ការបញ្ជាទិញ ORD-8821",
    khqrDelivery: "012 884 921 · ផ្លូវ ២០០៤ ភ្នំពេញ",
    khqrCodeLabel: "EMVCo CRC-16",
    khqrSvgAria: "គំរូកូដ Bakong KHQR សម្រាប់ការបញ្ជាទិញ ORD-8821",
    khqrStatusPending: "រង់ចាំម្ចាស់ហាងបញ្ជាក់ការទូទាត់",
    khqrStatusConfirmed: "ម្ចាស់ហាងបានបញ្ជាក់ (គំរូសាកល្បង)",
    previewOwnerConfirmation: "សាកល្បងម្ចាស់ហាងបញ្ជាក់",
    resetSample: "កំណត់គំរូឡើងវិញ",
    khqrNote:
      "សម្រាប់ការបង្ហាញសាកល្បងតែប៉ុណ្ណោះ — ការបញ្ជាក់ធនាគារពិតកំពុងផ្អាក ហើយរូបភាពវិក្កយបត្រមិនបញ្ជាក់ការទូទាត់ឡើយ។",
  },
} as const;

// Deterministic 21x21 QR modules outside finder patterns and center badge
const QR_DATA_MODULES: readonly (readonly [number, number])[] = [
  [8, 0], [10, 0], [12, 0],
  [9, 1], [11, 1],
  [8, 2], [10, 2], [11, 2], [12, 2],
  [9, 3], [12, 3],
  [8, 4], [10, 4], [12, 4],
  [9, 5], [11, 5],
  [8, 6], [10, 6], [12, 6],
  [0, 8], [2, 8], [4, 8], [6, 8], [14, 8], [16, 8], [19, 8], [20, 8],
  [1, 9], [3, 9], [5, 9], [15, 9], [17, 9], [18, 9],
  [0, 10], [2, 10], [4, 10], [6, 10], [14, 10], [16, 10], [18, 10], [20, 10],
  [1, 11], [4, 11], [5, 11], [15, 11], [17, 11], [19, 11],
  [0, 12], [2, 12], [3, 12], [6, 12], [14, 12], [16, 12], [18, 12], [20, 12],
  [8, 14], [10, 14], [12, 14], [14, 14], [16, 14], [18, 14], [20, 14],
  [9, 15], [11, 15], [13, 15], [15, 15], [17, 15], [19, 15],
  [8, 16], [10, 16], [12, 16], [15, 16], [16, 16], [18, 16], [20, 16],
  [9, 17], [11, 17], [14, 17], [17, 17], [19, 17],
  [8, 18], [10, 18], [12, 18], [13, 18], [16, 18], [18, 18], [20, 18],
  [9, 19], [12, 19], [14, 19], [15, 19], [17, 19], [19, 19],
  [8, 20], [10, 20], [11, 20], [14, 20], [16, 20], [18, 20], [20, 20],
];

function SampleKhqrSvg({ ariaLabel }: { ariaLabel: string }) {
  return (
    <svg
      viewBox="0 0 21 21"
      role="img"
      aria-label={ariaLabel}
      className="h-28 w-28 shrink-0 rounded-xl border border-black/[0.08] bg-white p-2.5"
    >
      <g shapeRendering="crispEdges">
        {/* Top-left finder */}
        <rect x="0" y="0" width="7" height="7" fill="#1D1D1F" />
        <rect x="1" y="1" width="5" height="5" fill="#FFFFFF" />
        <rect x="2" y="2" width="3" height="3" fill="#1D1D1F" />

        {/* Top-right finder */}
        <rect x="14" y="0" width="7" height="7" fill="#1D1D1F" />
        <rect x="15" y="1" width="5" height="5" fill="#FFFFFF" />
        <rect x="16" y="2" width="3" height="3" fill="#1D1D1F" />

        {/* Bottom-left finder */}
        <rect x="0" y="14" width="7" height="7" fill="#1D1D1F" />
        <rect x="1" y="15" width="5" height="5" fill="#FFFFFF" />
        <rect x="2" y="16" width="3" height="3" fill="#1D1D1F" />

        {/* Deterministic sample modules */}
        {QR_DATA_MODULES.map(([x, y]) => (
          <rect
            key={`${x}-${y}`}
            x={x}
            y={y}
            width="1"
            height="1"
            fill="#1D1D1F"
          />
        ))}
      </g>

      {/* Bakong trust teal center badge */}
      <rect x="8" y="8" width="5" height="5" fill="#FFFFFF" />
      <rect x="8.5" y="8.5" width="4" height="4" rx="0.8" fill="#00897B" />
      <rect x="9.6" y="9.6" width="1.8" height="1.8" rx="0.3" fill="#FFFFFF" />
    </svg>
  );
}

export function LandingShowcase({ lang }: { lang: LandingLang }) {
  const { ref: sectionRef, visible: isInView } =
    useInViewOnce<HTMLElement>(0.14);
  const prefersReducedMotion = usePrefersReducedMotion();

  const [activeScenario, setActiveScenario] = useState<ScenarioId>("khmer");
  const [replayCount, setReplayCount] = useState(0);
  const [sequenceStep, setSequenceStep] = useState(0);
  const [showAllImmediate, setShowAllImmediate] = useState(false);
  const [isHumanTakeover, setIsHumanTakeover] = useState(false);
  const [ownerConfirmedPreview, setOwnerConfirmedPreview] = useState(false);
  const [selectedSizes, setSelectedSizes] = useState<
    Record<CatalogScenarioId, string>
  >({
    khmer: "L",
    khmeringlish: "32",
  });

  useEffect(() => {
    if (!isInView || prefersReducedMotion || showAllImmediate) {
      return;
    }

    const timer1 = window.setTimeout(() => setSequenceStep(1), 320);
    const timer2 = window.setTimeout(() => setSequenceStep(2), 780);
    const timer3 = window.setTimeout(() => setSequenceStep(3), 1200);

    return () => {
      window.clearTimeout(timer1);
      window.clearTimeout(timer2);
      window.clearTimeout(timer3);
    };
  }, [activeScenario, replayCount, isInView, prefersReducedMotion, showAllImmediate]);

  const effectiveStep =
    prefersReducedMotion || showAllImmediate ? 3 : sequenceStep;

  const copy = UI_COPY[lang];
  const khClass = lang === "kh" ? "font-khmer leading-relaxed" : "";
  const scenario =
    SCENARIOS.find((item) => item.id === activeScenario) ?? SCENARIOS[0];

  const CheckIcon =
    scenario.checkIcon === "catalog"
      ? PackageCheck
      : scenario.checkIcon === "search"
        ? Search
        : ShieldCheck;

  const handleSelectScenario = (nextScenario: ScenarioId) => {
    setActiveScenario(nextScenario);
    setShowAllImmediate(false);
    setSequenceStep(0);
    setReplayCount((prev) => prev + 1);
  };

  const handleReplay = () => {
    setShowAllImmediate(false);
    setSequenceStep(0);
    setReplayCount((prev) => prev + 1);
  };

  const handleToggleTakeover = () => {
    setIsHumanTakeover((prev) => !prev);
    setShowAllImmediate(true);
  };

  const handleSelectSize = (scenarioId: CatalogScenarioId, size: string) => {
    setSelectedSizes((prev) => ({ ...prev, [scenarioId]: size }));
    setShowAllImmediate(true);
  };

  const handleToggleOwnerConfirmation = () => {
    setOwnerConfirmedPreview((prev) => !prev);
    setShowAllImmediate(true);
  };

  const headerRevealed = isInView || prefersReducedMotion;
  const activeCatalogSize =
    scenario.id === "khmer" || scenario.id === "khmeringlish"
      ? selectedSizes[scenario.id]
      : undefined;

  return (
    <section
      id="walkthrough"
      ref={sectionRef}
      className="bg-[#0A0A0C] text-[#F5F5F7] py-24 sm:py-32 px-4 sm:px-6 overflow-hidden"
    >
      {/* Monumental Editorial Header */}
      <div
        className={`max-w-6xl mx-auto mb-12 sm:mb-16 flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between transition-all duration-700 toko-ease ${
          headerRevealed
            ? "opacity-100 translate-y-0"
            : "opacity-0 translate-y-6"
        }`}
      >
        <h2
          className={
            lang === "kh"
              ? "max-w-3xl text-3xl sm:text-5xl lg:text-[3.5rem] font-medium font-khmer leading-[1.35] text-[#F5F5F7]"
              : "max-w-3xl text-4xl sm:text-5xl lg:text-[4rem] font-medium tracking-[-0.04em] leading-[1.02] text-[#F5F5F7]"
          }
        >
          {lang === "kh" ? (
            <>
              បញ្ឈប់ការឆ្លើយឆាតបែប{" "}
              <span className="text-[#00C4B4]">(ម៉ាស៊ីនរឹងៗ)</span>
            </>
          ) : (
            <>
              Kill the robotic{" "}
              <span className="text-[#00C4B4]">(chatbot)</span> feel
            </>
          )}
        </h2>

        <p
          className={`max-w-md text-sm sm:text-[0.9375rem] text-[#A1A1AA] ${
            lang === "kh" ? "font-khmer leading-[1.85]" : "leading-relaxed"
          }`}
        >
          {copy.sectionSubtitle}
        </p>
      </div>

      {/* Sleek Dark-Glass Studio Console */}
      <div
        className={`max-w-6xl mx-auto rounded-[28px] border border-white/[0.10] bg-[#131316] shadow-[0_30px_90px_-30px_rgba(0,0,0,0.85)] overflow-hidden transition-all duration-700 delay-100 toko-ease ${
          headerRevealed
            ? "opacity-100 translate-y-0"
            : "opacity-0 translate-y-8"
        }`}
      >
        {/* Top Console Bar */}
        <div className="border-b border-white/[0.08] bg-[#18181C] px-4 py-3.5 sm:px-6">
          <div className="flex flex-col gap-3.5 xl:flex-row xl:items-center xl:justify-between">
            <div className="flex items-center gap-3 min-w-0">
              <div
                aria-hidden="true"
                className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-white text-xs font-semibold tracking-tight text-[#1D1D1F]"
              >
                SP
              </div>
              <div className="min-w-0">
                <p className="truncate text-sm font-semibold text-[#F5F5F7]">
                  Streetwear Phnom Penh
                </p>
                <p className={`text-xs text-[#A1A1AA] ${khClass}`}>
                  {copy.consoleSubtitle}
                </p>
              </div>
            </div>

            <div className="flex flex-col sm:flex-row sm:flex-wrap sm:items-center gap-2.5">
              {/* Mobile-safe 3-tab segmented switcher */}
              <div
                role="group"
                aria-label={copy.scenarioGroupLabel}
                className="grid w-full grid-cols-3 sm:inline-flex sm:w-auto items-center rounded-xl sm:rounded-full bg-white/[0.06] border border-white/[0.08] p-1"
              >
                {SCENARIOS.map((item) => {
                  const isSelected = item.id === activeScenario;
                  const tabIsKhmer = lang === "kh" && item.id !== "khqr";
                  return (
                    <button
                      key={item.id}
                      type="button"
                      aria-pressed={isSelected}
                      onClick={() => handleSelectScenario(item.id)}
                      className={`min-h-11 rounded-lg sm:rounded-full px-2 sm:px-4 text-xs sm:text-[13px] font-medium transition-all duration-200 toko-ease text-center focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#00C4B4] focus-visible:ring-offset-2 focus-visible:ring-offset-[#18181C] ${
                        tabIsKhmer ? "font-khmer leading-relaxed" : ""
                      } ${
                        isSelected
                          ? "bg-[#F5F5F7] text-[#1D1D1F] shadow-xs"
                          : "text-[#A1A1AA] hover:text-[#F5F5F7]"
                      }`}
                    >
                      {item.tabLabel[lang]}
                    </button>
                  );
                })}
              </div>

              <div className="flex items-center gap-2">
                {/* Replay button */}
                <button
                  type="button"
                  aria-label={copy.replayAria}
                  onClick={handleReplay}
                  className={`inline-flex min-h-11 flex-1 sm:flex-none items-center justify-center gap-2 rounded-full border border-white/[0.10] bg-white/[0.04] px-4 text-xs sm:text-[13px] font-medium text-[#E4E4E7] hover:bg-white/[0.09] hover:text-white transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#00C4B4] focus-visible:ring-offset-2 focus-visible:ring-offset-[#18181C] ${khClass}`}
                >
                  <RotateCcw className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                  <span>{copy.replay}</span>
                </button>

                {/* Live Pause AI toggle */}
                <button
                  type="button"
                  aria-pressed={isHumanTakeover}
                  onClick={handleToggleTakeover}
                  className={`inline-flex min-h-11 flex-1 sm:flex-none items-center justify-center gap-2 rounded-full border px-4 text-xs sm:text-[13px] font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#00C4B4] focus-visible:ring-offset-2 focus-visible:ring-offset-[#18181C] ${khClass} ${
                    isHumanTakeover
                      ? "bg-[#3B1518] border-[#7F1D1D] text-[#FCA5A5] hover:bg-[#491A1E]"
                      : "border-white/[0.10] bg-white/[0.04] text-[#F5F5F7] hover:bg-white/[0.09]"
                  }`}
                >
                  {isHumanTakeover ? (
                    <PlayCircle
                      className="h-4 w-4 shrink-0 text-[#FCA5A5]"
                      aria-hidden="true"
                    />
                  ) : (
                    <PauseCircle
                      className="h-4 w-4 shrink-0 text-[#A1A1AA]"
                      aria-hidden="true"
                    />
                  )}
                  <span>{isHumanTakeover ? copy.aiPaused : copy.pauseAi}</span>
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Main 2-column split */}
        <div className="grid grid-cols-1 lg:grid-cols-12 divide-y lg:divide-y-0 lg:divide-x divide-white/[0.08]">
          {/* Left 7 cols — Animated Conversation Choreography */}
          <div className="lg:col-span-7 bg-[#111114] p-5 sm:p-7 flex flex-col justify-between gap-6 min-h-[470px]">
            <div className="space-y-4">
              {/* Buyer context header */}
              <div className="flex items-center justify-between gap-3 pb-3 border-b border-white/[0.08]">
                <div className="flex items-center gap-2.5 min-w-0">
                  <span
                    aria-hidden="true"
                    className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-white/[0.08] text-[11px] font-semibold text-[#E4E4E7]"
                  >
                    {scenario.buyerInitials}
                  </span>
                  <span className="truncate text-xs font-medium text-[#F5F5F7]">
                    {scenario.buyerHandle}
                  </span>
                </div>
                <span className={`text-xs text-[#8E8E93] shrink-0 ${khClass}`}>
                  {copy.channelTag}
                </span>
              </div>

              {/* Choreographed message sequence */}
              <div
                key={`${activeScenario}-${replayCount}`}
                className="space-y-3.5"
              >
                {/* Step 0 (0ms): Buyer Turn 1 */}
                <div className="flex flex-col items-end toko-msg-enter">
                  <div
                    className={`max-w-[90%] sm:max-w-[82%] rounded-2xl rounded-br-sm bg-[#242429] px-4 py-2.5 text-[0.9375rem] text-[#F5F5F7] ${
                      scenario.turns[0].buyerIsKhmer
                        ? "font-khmer leading-relaxed"
                        : "leading-relaxed"
                    }`}
                  >
                    {scenario.turns[0].buyerMessage}
                  </div>
                  <span className="mt-1 text-[11px] text-[#71717A] tabular-nums">
                    {scenario.turns[0].buyerTime}
                  </span>
                </div>

                {/* Step 1 (320ms): Quiet catalog / order lookup chip */}
                {effectiveStep >= 1 && (
                  <div className="toko-msg-enter flex items-center gap-2 rounded-xl border border-white/[0.08] bg-white/[0.04] px-3.5 py-2 text-xs text-[#A1A1AA]">
                    <CheckIcon
                      className="h-3.5 w-3.5 shrink-0 text-[#00C4B4]"
                      aria-hidden="true"
                    />
                    <span className={khClass}>{scenario.checkText[lang]}</span>
                  </div>
                )}

                {/* Step 1 only (320ms–780ms): Quiet typing indicator */}
                {effectiveStep === 1 && (
                  <div
                    role="status"
                    aria-live="polite"
                    className="flex flex-col items-start toko-msg-enter"
                  >
                    <div className="mb-1 flex items-center gap-2 text-[11px] text-[#8E8E93]">
                      <span className={`font-medium ${khClass}`}>
                        {copy.assistantLabel}
                      </span>
                    </div>
                    <div className="inline-flex items-center gap-2.5 rounded-2xl rounded-bl-sm border border-white/[0.08] bg-[#1B1B20] px-4 py-3">
                      <span className="sr-only">{copy.typingLabel}</span>
                      <span
                        aria-hidden="true"
                        className="h-1.5 w-1.5 rounded-full bg-[#00C4B4] toko-typing-dot"
                        style={{ animationDelay: "0ms" }}
                      />
                      <span
                        aria-hidden="true"
                        className="h-1.5 w-1.5 rounded-full bg-[#00C4B4] toko-typing-dot"
                        style={{ animationDelay: "160ms" }}
                      />
                      <span
                        aria-hidden="true"
                        className="h-1.5 w-1.5 rounded-full bg-[#00C4B4] toko-typing-dot"
                        style={{ animationDelay: "320ms" }}
                      />
                    </div>
                  </div>
                )}

                {/* Step 2 (780ms): TokoAI Turn 1 natural spoken Khmer reply */}
                {effectiveStep >= 2 && (
                  <div
                    className={`flex flex-col items-start toko-msg-enter transition-opacity duration-300 ${
                      isHumanTakeover ? "opacity-65" : "opacity-100"
                    }`}
                  >
                    <div className="mb-1 flex items-center gap-2 text-[11px] text-[#8E8E93]">
                      <span className={`font-medium text-[#D4D4D8] ${khClass}`}>
                        {isHumanTakeover
                          ? copy.earlierReplyLabel
                          : copy.assistantLabel}
                      </span>
                      <span className="text-[#71717A] tabular-nums">
                        {scenario.turns[0].replyTime}
                      </span>
                    </div>
                    <div className="max-w-[92%] sm:max-w-[86%] rounded-2xl rounded-bl-sm border border-white/[0.10] bg-[#1B1B20] px-4 py-2.5 text-[0.9375rem] text-[#F5F5F7] font-khmer leading-relaxed">
                      {scenario.turns[0].replyMessage}
                    </div>
                  </div>
                )}

                {/* Step 3 (1200ms): Buyer Turn 2 + TokoAI Turn 2 */}
                {effectiveStep >= 3 && (
                  <>
                    <div className="flex flex-col items-end pt-0.5 toko-msg-enter">
                      <div
                        className={`max-w-[90%] sm:max-w-[82%] rounded-2xl rounded-br-sm bg-[#242429] px-4 py-2.5 text-[0.9375rem] text-[#F5F5F7] ${
                          scenario.turns[1].buyerIsKhmer
                            ? "font-khmer leading-relaxed"
                            : "leading-relaxed"
                        }`}
                      >
                        {scenario.turns[1].buyerMessage}
                      </div>
                      <span className="mt-1 text-[11px] text-[#71717A] tabular-nums">
                        {scenario.turns[1].buyerTime}
                      </span>
                    </div>

                    <div
                      className={`flex flex-col items-start toko-msg-enter transition-opacity duration-300 ${
                        isHumanTakeover ? "opacity-65" : "opacity-100"
                      }`}
                      style={
                        prefersReducedMotion || showAllImmediate
                          ? undefined
                          : { animationDelay: "180ms" }
                      }
                    >
                      <div className="mb-1 flex items-center gap-2 text-[11px] text-[#8E8E93]">
                        <span className={`font-medium text-[#D4D4D8] ${khClass}`}>
                          {copy.assistantLabel}
                        </span>
                        <span className="text-[#71717A] tabular-nums">
                          {scenario.turns[1].replyTime}
                        </span>
                      </div>
                      <div className="max-w-[92%] sm:max-w-[86%] rounded-2xl rounded-bl-sm border border-white/[0.10] bg-[#1B1B20] px-4 py-2.5 text-[0.9375rem] text-[#F5F5F7] font-khmer leading-relaxed">
                        {scenario.turns[1].replyMessage}
                      </div>
                    </div>
                  </>
                )}

                {/* Inline Staff Takeover Pause Bar */}
                {isHumanTakeover && (
                  <div
                    role="status"
                    className="toko-msg-enter rounded-xl border border-[#7F1D1D] bg-[#3B1518]/85 px-4 py-3 flex items-start gap-3"
                  >
                    <PauseCircle
                      className="mt-0.5 h-4 w-4 shrink-0 text-[#FCA5A5]"
                      aria-hidden="true"
                    />
                    <div className="space-y-0.5">
                      <p
                        className={`text-sm font-medium text-[#FEE2E2] ${khClass}`}
                      >
                        {copy.pauseBannerTitle}
                      </p>
                      <p className={`text-xs text-[#FCA5A5]/90 ${khClass}`}>
                        {copy.pauseBannerBody}
                      </p>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Bottom Thread Bar */}
            {isHumanTakeover ? (
              <div className="toko-msg-enter flex items-center justify-between gap-3 rounded-xl border border-white/[0.10] bg-[#18181C] px-3.5 py-2.5">
                <div className="flex items-center gap-2.5 min-w-0">
                  <span
                    className={`inline-flex shrink-0 items-center rounded-full border border-[#7F1D1D] bg-[#3B1518] px-2.5 py-0.5 text-xs font-medium text-[#FCA5A5] ${khClass}`}
                  >
                    {copy.composerBadge}
                  </span>
                  <span className={`truncate text-sm text-[#A1A1AA] ${khClass}`}>
                    {copy.composerActive}
                  </span>
                </div>
                <SendHorizontal
                  className="h-4 w-4 shrink-0 text-[#8E8E93]"
                  aria-hidden="true"
                />
              </div>
            ) : (
              <div className="flex items-center justify-between gap-3 border-t border-white/[0.08] pt-3.5 text-xs text-[#8E8E93]">
                <span className={khClass}>{copy.threadFootnote}</span>
                <span className="font-medium text-[#00C4B4] tabular-nums">
                  {scenario.catalog ? scenario.catalog.sku : "#ORD-8821"}
                </span>
              </div>
            )}
          </div>

          {/* Right 5 cols — High-Contrast Tactile Commerce Card */}
          <div className="lg:col-span-5 bg-[#16161A] p-5 sm:p-7 flex flex-col justify-between gap-5">
            {scenario.catalog &&
            (scenario.id === "khmer" || scenario.id === "khmeringlish") ? (
              <>
                <div className="space-y-4">
                  <div className="flex items-center justify-between gap-2">
                    <h3
                      className={`text-sm font-medium text-[#E4E4E7] ${khClass}`}
                    >
                      {copy.panelCatalogTitle}
                    </h3>
                    <span className="text-xs font-medium text-[#8E8E93] tabular-nums">
                      {scenario.catalog.sku}
                    </span>
                  </div>

                  {/* Crisp White Tactile Product Match Card */}
                  <div
                    key={activeScenario}
                    className="bg-[#F5F5F7] text-[#1D1D1F] rounded-2xl p-5 shadow-[0_24px_60px_-24px_rgba(0,0,0,0.75)] toko-msg-enter space-y-4"
                  >
                    {/* Product studio photo + price + stock */}
                    <div className="flex items-start gap-4">
                      <Image
                        src={scenario.catalog.imageSrc}
                        alt={scenario.catalog.imageAlt[lang]}
                        width={96}
                        height={96}
                        unoptimized
                        className="h-24 w-24 shrink-0 rounded-xl object-cover bg-white border border-black/[0.08]"
                      />

                      <div className="min-w-0 flex-1">
                        <h4
                          className={`text-[0.9375rem] font-semibold text-[#1D1D1F] leading-snug ${khClass}`}
                        >
                          {scenario.catalog.productName[lang]}
                        </h4>
                        <p className="mt-0.5 text-xs text-[#6E6E73] tabular-nums">
                          {scenario.catalog.sku}
                        </p>

                        <div className="mt-2.5 flex flex-wrap items-baseline gap-x-2 gap-y-0.5">
                          <span className="text-lg font-semibold tracking-tight text-[#1D1D1F] tabular-nums">
                            {scenario.catalog.priceUsd}
                          </span>
                          <span className="text-xs text-[#6E6E73] font-khmer leading-relaxed tabular-nums">
                            {scenario.catalog.approxKhr}
                          </span>
                        </div>

                        <div className="mt-2.5">
                          <span
                            className={`inline-flex items-center gap-1.5 rounded-full bg-[#DCFCE7] px-2.5 py-0.5 text-xs font-medium text-[#15803D] tabular-nums ${khClass}`}
                          >
                            <span
                              aria-hidden="true"
                              className="h-1.5 w-1.5 rounded-full bg-[#15803D]"
                            />
                            {scenario.catalog.stockCount} {copy.inStockSuffix}
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* Interactive Size Pills */}
                    <div className="border-t border-black/[0.08] pt-4">
                      <div className="flex items-center justify-between gap-2 text-xs">
                        <span className={`text-[#6E6E73] ${khClass}`}>
                          {copy.sizesLabel}
                        </span>
                        <span
                          className={`font-medium text-[#00897B] tabular-nums ${khClass}`}
                        >
                          {activeCatalogSize === scenario.catalog.matchedSize
                            ? copy.matchedSizePrefix
                            : copy.selectedSizePrefix}
                          : {activeCatalogSize}
                        </span>
                      </div>

                      <div
                        role="group"
                        aria-label={copy.sizeGroupLabel}
                        className="mt-2.5 flex flex-wrap gap-2"
                      >
                        {scenario.catalog.sizes.map((size) => {
                          const isSelected = size === activeCatalogSize;
                          const catalogScenarioId = scenario.id as CatalogScenarioId;
                          return (
                            <button
                              key={size}
                              type="button"
                              aria-pressed={isSelected}
                              onClick={() =>
                                handleSelectSize(catalogScenarioId, size)
                              }
                              className={`inline-flex min-h-10 min-w-12 items-center justify-center rounded-xl border px-3.5 text-xs font-semibold tabular-nums transition-all duration-200 toko-ease focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#00897B] focus-visible:ring-offset-2 focus-visible:ring-offset-[#F5F5F7] ${
                                isSelected
                                  ? "border-[#1D1D1F] bg-[#1D1D1F] text-white shadow-2xs"
                                  : "border-black/[0.10] bg-white text-[#52525B] hover:border-black/25 hover:text-[#1D1D1F]"
                              }`}
                            >
                              {size}
                            </button>
                          );
                        })}
                      </div>
                    </div>

                    {/* Live Auto-reply / Staff status bar */}
                    <div className="rounded-xl border border-black/[0.06] bg-white px-3.5 py-2.5 flex items-center justify-between gap-3">
                      <span className={`text-xs text-[#6E6E73] ${khClass}`}>
                        {copy.automationLabel}
                      </span>
                      <span
                        className={`inline-flex items-center gap-1.5 text-xs font-medium ${khClass} ${
                          isHumanTakeover ? "text-[#B91C1C]" : "text-[#15803D]"
                        }`}
                      >
                        <span
                          aria-hidden="true"
                          className={`h-2 w-2 rounded-full ${
                            isHumanTakeover ? "bg-[#DC2626]" : "bg-[#16A34A]"
                          }`}
                        />
                        {isHumanTakeover
                          ? copy.automationPaused
                          : copy.automationActive}
                      </span>
                    </div>
                  </div>
                </div>

                <p
                  className={`text-xs text-[#8E8E93] leading-relaxed ${khClass}`}
                >
                  {copy.catalogNote}
                </p>
              </>
            ) : (
              <>
                <div className="space-y-4">
                  <div className="flex items-center justify-between gap-2">
                    <h3
                      className={`text-sm font-medium text-[#E4E4E7] ${khClass}`}
                    >
                      {copy.panelKhqrTitle}
                    </h3>
                    <span
                      className={`inline-flex items-center gap-1.5 text-xs font-medium ${khClass} ${
                        isHumanTakeover ? "text-[#FCA5A5]" : "text-[#34D399]"
                      }`}
                    >
                      <span
                        aria-hidden="true"
                        className={`h-1.5 w-1.5 rounded-full ${
                          isHumanTakeover ? "bg-[#EF4444]" : "bg-[#10B981]"
                        }`}
                      />
                      {isHumanTakeover
                        ? copy.automationPaused
                        : copy.automationActive}
                    </span>
                  </div>

                  {/* Gleaming Tactile White & #00897B Bakong KHQR Slip */}
                  <div
                    key="khqr"
                    className="rounded-2xl bg-white text-[#1D1D1F] overflow-hidden shadow-[0_24px_60px_-24px_rgba(0,0,0,0.75)] toko-msg-enter"
                  >
                    {/* Bakong trust teal header */}
                    <div className="bg-[#00897B] px-4 py-3 text-white flex items-center justify-between gap-2">
                      <span className="text-xs font-semibold tracking-wide">
                        BAKONG KHQR
                      </span>
                      <span
                        className={`text-xs font-medium text-white/95 tabular-nums ${khClass}`}
                      >
                        {copy.khqrHeaderCode}
                      </span>
                    </div>

                    {/* Folded tee photo + amount */}
                    <div className="px-4 py-3.5 border-b border-dashed border-black/[0.12] flex items-center justify-between gap-3">
                      <div className="flex items-center gap-3 min-w-0">
                        <Image
                          src="/images/landing/streetwear-tee.png"
                          alt={copy.khqrItemAlt}
                          width={44}
                          height={44}
                          unoptimized
                          className="h-11 w-11 shrink-0 rounded-lg object-cover bg-[#F5F5F7] border border-black/[0.08]"
                        />
                        <div className="min-w-0">
                          <p
                            className={`truncate text-xs font-medium text-[#1D1D1F] ${khClass}`}
                          >
                            {copy.khqrItemName}
                          </p>
                          <p className="text-[11px] text-[#6E6E73] font-khmer leading-relaxed tabular-nums">
                            ~78,000 ៛
                          </p>
                        </div>
                      </div>
                      <span className="shrink-0 text-sm font-semibold text-[#1D1D1F] tabular-nums">
                        $19.00 USD
                      </span>
                    </div>

                    {/* QR SVG + Delivery details + Owner confirmation preview */}
                    <div className="px-4 py-4 flex flex-col items-center text-center gap-3.5">
                      <SampleKhqrSvg ariaLabel={copy.khqrSvgAria} />

                      <div className="space-y-2 w-full">
                        <div className="flex items-center justify-center gap-1.5 text-xs text-[#1D1D1F]">
                          <MapPin
                            className="h-3.5 w-3.5 shrink-0 text-[#6E6E73]"
                            aria-hidden="true"
                          />
                          <span className={`tabular-nums ${khClass}`}>
                            {copy.khqrDelivery}
                          </span>
                        </div>

                        <div className="flex flex-wrap items-center justify-center gap-2 text-xs">
                          <span className="inline-flex items-center rounded-full bg-[#E0F2F1] px-2.5 py-0.5 font-medium text-[#00695C] tabular-nums">
                            {copy.khqrCodeLabel}
                          </span>
                          <span
                            className={`inline-flex items-center gap-1 ${khClass} ${
                              ownerConfirmedPreview
                                ? "font-medium text-[#15803D]"
                                : "text-[#6E6E73]"
                            }`}
                          >
                            {ownerConfirmedPreview && (
                              <CheckCircle2
                                className="h-3.5 w-3.5 shrink-0 text-[#15803D]"
                                aria-hidden="true"
                              />
                            )}
                            <span>
                              {ownerConfirmedPreview
                                ? copy.khqrStatusConfirmed
                                : copy.khqrStatusPending}
                            </span>
                          </span>
                        </div>
                      </div>

                      <button
                        type="button"
                        aria-pressed={ownerConfirmedPreview}
                        onClick={handleToggleOwnerConfirmation}
                        className={`inline-flex min-h-11 w-full items-center justify-center rounded-full px-4 text-xs sm:text-[13px] font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#00897B] focus-visible:ring-offset-2 focus-visible:ring-offset-white ${khClass} ${
                          ownerConfirmedPreview
                            ? "border border-black/[0.12] bg-[#F5F5F7] text-[#1D1D1F] hover:bg-[#EAEAEF]"
                            : "bg-[#00897B] text-white hover:bg-[#00695C]"
                        }`}
                      >
                        {ownerConfirmedPreview
                          ? copy.resetSample
                          : copy.previewOwnerConfirmation}
                      </button>
                    </div>
                  </div>
                </div>

                <p
                  className={`text-xs text-[#8E8E93] leading-relaxed ${khClass}`}
                >
                  {copy.khqrNote}
                </p>
              </>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
