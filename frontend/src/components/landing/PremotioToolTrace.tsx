"use client";

import { useEffect, useRef, useState } from "react";
import Image from "next/image";
import {
  ArrowUp,
  Check,
  Pause,
  Play,
  RotateCcw,
  ShieldCheck,
} from "lucide-react";
import { usePrefersReducedMotion } from "./motion-hooks";
import type { LandingLang } from "./types";

interface SampleProduct {
  id: string;
  name: string;
  khName: string;
  sku: string;
  price: number;
  stock: number;
  sizes: string;
  image: string;
  keywords: readonly string[];
}

interface SandboxMessage {
  id: string;
  sender: "buyer" | "ai" | "owner" | "system";
  text: string;
  meta?: string;
}

interface ActivePassState {
  product: SampleProduct;
  qty: number;
  mode: "khqr" | "cod";
  orderRef: string;
  ownerChecked: boolean;
}

const SAMPLE_CATALOG: readonly SampleProduct[] = [
  {
    id: "tote",
    name: "Heavy Canvas Tote",
    khName: "កាបូប Heavy Canvas Tote",
    sku: "SKU-TOTE-ECR",
    price: 14,
    stock: 9,
    sizes: "One Size · Natural Ecru",
    image: "/images/landing/canvas-tote.png",
    keywords: ["tote", "bag", "ecru", "កាបូប", "កាប៊ូប"],
  },
  {
    id: "jacket",
    name: "Minimalist Work Jacket",
    khName: "អាវក្រៅ Minimalist Work Jacket",
    sku: "SKU-JKT-OLV",
    price: 42,
    stock: 4,
    sizes: "M / L · Olive Twill",
    image: "/images/landing/work-jacket.png",
    keywords: ["jacket", "olive", "coat", "អាវក្រៅ", "អូលីវ"],
  },
  {
    id: "denim",
    name: "Relaxed Indigo Denim",
    khName: "ខោខូវប៊យ Relaxed Indigo Denim",
    sku: "SKU-DNM-IND",
    price: 28,
    stock: 4,
    sizes: "30 / 32 / 34 · Indigo",
    image: "/images/landing/relaxed-denim.png",
    keywords: ["denim", "jean", "pants", "32", "ខោ", "ខូវប៊យ"],
  },
  {
    id: "sneaker",
    name: "Court Low Sneaker",
    khName: "ស្បែកជើង Court Low Sneaker",
    sku: "SKU-SNK-CHK",
    price: 48,
    stock: 5,
    sizes: "40 / 41 / 42 · Chalk",
    image: "/images/landing/minimal-sneaker.png",
    keywords: ["sneaker", "shoe", "42", "ស្បែកជើង"],
  },
  {
    id: "tee",
    name: "Oversized Heavy Tee",
    khName: "អាវយឺត Oversized Heavy Tee",
    sku: "SKU-TEE-BLK",
    price: 18,
    stock: 7,
    sizes: "M / L / XL · Matte Black",
    image: "/images/landing/streetwear-tee.png",
    keywords: ["tee", "shirt", "aov", "អាវ", "size l", "heavy"],
  },
] as const;

type SocialChannelId = "messenger" | "tiktok" | "instagram" | "telegram";

interface SocialChannelMeta {
  id: SocialChannelId;
  label: string;
  buyerHandle: string;
  dotColor: string;
}

const SOCIAL_CHANNELS: readonly SocialChannelMeta[] = [
  {
    id: "messenger",
    label: "Messenger",
    buyerHandle: "Sokha Phan",
    dotColor: "#0084FF",
  },
  {
    id: "tiktok",
    label: "TikTok",
    buyerHandle: "@dara_khm",
    dotColor: "#5EEAD4",
  },
  {
    id: "instagram",
    label: "Instagram",
    buyerHandle: "@nita.pp",
    dotColor: "#F472B6",
  },
  {
    id: "telegram",
    label: "Telegram",
    buyerHandle: "@vanna_kh",
    dotColor: "#38BDF8",
  },
] as const;

const SANDBOX_COPY = {
  en: {
    indexLabel: "06 / Try It Live",
    headlineTop: "Try chatting with TokoAI",
    headlineBottomPrefix: "right",
    headlineAccent: "(now)",
    subtitle:
      "Pick a social app and type any Khmer, Khmeringlish, or English buyer message — or tap Pause AI to reply yourself. Move your cursor over the KHQR card to tilt it in 3D.",
    liveBadge: "AI replying for you",
    pausedBadge: "AI paused · You're replying",
    pauseBtn: "Pause AI",
    resumeBtn: "Resume AI",
    resetBtn: "Reset",
    quickPrompts: [
      "Bong tote bag ni mean stock ot? tlai ponman?",
      "យក ២ ផ្ញើ QR មកបង",
      "Can I pay COD in Phnom Penh? Denim 32",
      "Work jacket size M mean ot?",
    ],
    buyerPlaceholder:
      "Type a buyer message (e.g. “tote 2 qr” or “jacket tlai ponman?”)...",
    ownerPlaceholder: "AI paused — type your own reply to the buyer...",
    ownerModeNotice:
      "You're in control · AI is paused on this chat. Your next message goes straight from you.",
    ownerTag: "You (Owner)",
    aiTag: "TokoAI · Spoken Khmer",
    buyerTag: "Buyer",
    passHint: "Move cursor over card to tilt in 3D",
    khqrPending: "Waiting for your check",
    khqrVerified: "Payment checked (preview)",
    khqrToggleBtn: "Try checking payment",
    khqrResetBtn: "Reset preview",
    codBadge: "Cash on delivery · Ready to pack",
    codSub: "You confirm cash received once the rider delivers.",
    honestyFoot:
      "Sample shop preview · Real social app links and payment checks stay in your control during Early Access.",
  },
  kh: {
    indexLabel: "០៦ / សាកល្បងផ្ទាល់",
    headlineTop: "សាកឆាតលេងជាមួយ TokoAI",
    headlineBottomPrefix: "ភ្លាមៗ",
    headlineAccent: "(ឥឡូវនេះ)",
    subtitle:
      "ជ្រើសរើសកម្មវិធីសង្គម រួចវាយសារខ្មែរ ខ្មែរឡាតាំង ឬអង់គ្លេសខាងក្រោម ឬចុចផ្អាក AI ដើម្បីឆ្លើយផ្ទាល់។ រំកិលកណ្តុរលើសន្លឹក KHQR ខាងស្តាំដើម្បីមើលពន្លឺ 3D។",
    liveBadge: "AI កំពុងជួយឆ្លើយ",
    pausedBadge: "បានផ្អាក AI · បងកំពុងឆ្លើយ",
    pauseBtn: "ផ្អាក AI",
    resumeBtn: "បើក AI វិញ",
    resetBtn: "ចាប់ផ្តើមឡើងវិញ",
    quickPrompts: [
      "Bong tote bag ni mean stock ot? tlai ponman?",
      "យក ២ ផ្ញើ QR មកបង",
      "Can I pay COD in Phnom Penh? Denim 32",
      "Work jacket size M mean ot?",
    ],
    buyerPlaceholder:
      "វាយសារភ្ញៀវ (ឧ. «យកកាបូប ២ ផ្ញើ QR» ឬ «jacket tlai ponman?»)...",
    ownerPlaceholder: "បានផ្អាក AI — វាយសារឆ្លើយផ្ទាល់ទៅកាន់ភ្ញៀវ...",
    ownerModeNotice:
      "បងជាអ្នកគ្រប់គ្រង · បានផ្អាក AI លើឆាតនេះហើយ។ សារបន្ទាប់នឹងផ្ញើចេញពីបងផ្ទាល់។",
    ownerTag: "បង (ម្ចាស់ហាង)",
    aiTag: "TokoAI · ភាសាខ្មែរធម្មជាតិ",
    buyerTag: "ភ្ញៀវ",
    passHint: "រំកិលកណ្តុរលើសន្លឹកដើម្បីបង្វិល 3D",
    khqrPending: "រង់ចាំបងពិនិត្យ",
    khqrVerified: "បានសាកពិនិត្យប្រាក់",
    khqrToggleBtn: "សាកចុចពិនិត្យការទូទាត់",
    khqrResetBtn: "ត្រឡប់ទៅរង់ចាំ",
    codBadge: "ទូទាត់ពេលទទួល (COD) · រួចរាល់វេចខ្ចប់",
    codSub: "បងបញ្ជាក់ការទទួលប្រាក់ដោយផ្ទាល់ក្រោយដឹកជញ្ជូនដល់ដៃភ្ញៀវ។",
    honestyFoot:
      "ការសាកល្បងគំរូហាង · ការភ្ជាប់កម្មវិធីសង្គមពិត និងការពិនិត្យប្រាក់ស្ថិតក្រោមការគ្រប់គ្រងរបស់បងជានិច្ច។",
  },
} as const;

function parseBuyerMessage(
  rawText: string,
  prevProduct: SampleProduct,
): {
  product: SampleProduct;
  qty: number;
  mode: "khqr" | "cod";
  reply: string;
  orderRef: string;
} {
  const lower = rawText.toLowerCase();

  let matched = prevProduct;
  for (const item of SAMPLE_CATALOG) {
    if (item.keywords.some((kw) => lower.includes(kw))) {
      matched = item;
      break;
    }
  }

  let qty = 1;
  if (/(^|\s)(2|២)(\s|$)|two|ពីរ/.test(lower)) qty = 2;
  else if (/(^|\s)(3|៣)(\s|$)|three|បី/.test(lower)) qty = 3;
  else if (/(^|\s)(4|៤)(\s|$)|four|បួន/.test(lower)) qty = 4;
  qty = Math.min(qty, matched.stock);

  const isCod =
    lower.includes("cod") ||
    lower.includes("cash") ||
    lower.includes("ដឹក") ||
    lower.includes("phnom penh") ||
    lower.includes("ភ្នំពេញ");

  const isOrderIntent =
    lower.includes("qr") ||
    lower.includes("khqr") ||
    lower.includes("buy") ||
    lower.includes("order") ||
    lower.includes("យក") ||
    lower.includes("ផ្ញើ") ||
    qty > 1;

  const total = matched.price * qty;
  const totalStr = `$${total.toFixed(2)}`;
  const orderRef = `#TK-${4110 + (matched.price % 80) + qty}`;

  if (isCod) {
    return {
      product: matched,
      qty,
      mode: "cod",
      orderRef,
      reply: `បានណាបង! ${matched.khName} ចំនួន ${qty} (${totalStr}) អាចទូទាត់ COD នៅភ្នំពេញបាន នៅសល់ស្តុក ${matched.stock}។ បងផ្ញើលេខទូរស័ព្ទ និងទីតាំងមកបងណា!`,
    };
  }

  if (isOrderIntent) {
    return {
      product: matched,
      qty,
      mode: "khqr",
      orderRef,
      reply: `ចាសបង! ខ្ញុំរៀបចំការបញ្ជាទិញ ${orderRef} សម្រាប់ ${matched.khName} ចំនួន ${qty} សរុប ${totalStr} USD រួចហើយ។ បងអាចស្កេនសន្លឹក KHQR ខាងស្តាំបានណា!`,
    };
  }

  return {
    product: matched,
    qty,
    mode: "khqr",
    orderRef,
    reply: `ចាសបង! ${matched.khName} (${matched.sizes}) នៅមានស្តុក ${matched.stock} តម្លៃ $${matched.price.toFixed(2)} ណាបង។ បងចង់យកប៉ុន្មាន ដើម្បីខ្ញុំរៀបចំសន្លឹក KHQR ជូន?`,
  };
}

function TactileKhqrMatrix() {
  return (
    <svg
      width="156"
      height="156"
      viewBox="0 0 33 33"
      fill="none"
      aria-hidden="true"
      className="block h-[148px] w-[148px] sm:h-[164px] sm:w-[164px]"
    >
      <rect width="33" height="33" fill="#FFFFFF" />
      <g shapeRendering="crispEdges">
        <rect x="1" y="1" width="7" height="7" fill="#0D0D10" />
        <rect x="2" y="2" width="5" height="5" fill="#FFFFFF" />
        <rect x="3" y="3" width="3" height="3" fill="#0D0D10" />
        <rect x="25" y="1" width="7" height="7" fill="#0D0D10" />
        <rect x="26" y="2" width="5" height="5" fill="#FFFFFF" />
        <rect x="27" y="3" width="3" height="3" fill="#0D0D10" />
        <rect x="1" y="25" width="7" height="7" fill="#0D0D10" />
        <rect x="2" y="26" width="5" height="5" fill="#FFFFFF" />
        <rect x="3" y="27" width="3" height="3" fill="#0D0D10" />
        <rect x="23" y="23" width="5" height="5" fill="#0D0D10" />
        <rect x="24" y="24" width="3" height="3" fill="#FFFFFF" />
        <rect x="25" y="25" width="1" height="1" fill="#0D0D10" />
        <path
          fill="#0D0D10"
          d="M10 1h2v1h-2zm3 0h2v2h-2zm4 0h1v2h-1zm3 0h3v1h-3zM9 3h2v2H9zm4 1h2v1h-2zm4-1h2v2h-2zm4 0h2v2h-2zM10 6h1v2h-1zm3 0h3v1h-3zm5 0h2v2h-2zm4 1h1v2h-1zM1 9h2v2H1zm4 0h3v1H5zm4 0h2v2H9zm4-1h2v2h-2zm5 1h2v1h-2zm4 0h2v2h-2zm4 0h2v2h-2zm4 0h2v1h-2zM2 12h2v2H2zm4-1h2v2H6zm4 1h1v2h-1zm12 0h2v2h-2zm4-1h3v1h-3zm4 1h2v2h-2zM1 15h3v2H1zm5 0h2v1H6zm3 0h2v2H9zm13 0h2v2h-2zm4 0h2v1h-2zm3 0h3v2h-3zM2 18h2v2H2zm4 0h2v2H6zm4-1h1v2h-1zm12 1h2v2h-2zm4-1h2v2h-2zm4 1h2v2h-2zM1 21h2v2H1zm4 0h2v1H5zm4 0h2v2H9zm4 1h2v1h-2zm4-1h2v2h-2zm4 0h1v2h-1zm9 0h2v2h-2zM10 24h2v2h-2zm4 0h2v1h-2zm3 0h2v2h-2zm3 1h2v2h-2zm9-1h2v2h-2zM10 27h2v2h-2zm4-1h3v2h-3zm5 1h2v2h-2zm10 0h2v2h-2zM9 30h2v2H9zm4 0h2v2h-2zm4-1h2v3h-2zm4 1h3v2h-3zm5 0h2v2h-2zm4-1h2v3h-2z"
        />
      </g>
      <circle cx="16.5" cy="16.5" r="4.6" fill="#FFFFFF" />
      <circle cx="16.5" cy="16.5" r="3.8" fill="#E1232E" />
      <path
        d="M16.5 13.7L17.4 14.9L18.9 14.9L18.6 16.3L19.4 17.5L18.0 18.0L17.5 19.3L16.5 18.6L15.5 19.3L15.0 18.0L13.6 17.5L14.4 16.3L14.1 14.9L15.6 14.9L16.5 13.7Z"
        stroke="#FFFFFF"
        strokeWidth="0.65"
        strokeLinejoin="round"
        fill="none"
      />
      <circle
        cx="16.5"
        cy="16.5"
        r="1.05"
        stroke="#FFFFFF"
        strokeWidth="0.65"
        fill="none"
      />
    </svg>
  );
}

const INITIAL_MESSAGES: readonly SandboxMessage[] = [
  {
    id: "init-1",
    sender: "buyer",
    text: "Bong tote bag ni mean stock ot? tlai ponman?",
  },
  {
    id: "init-2",
    sender: "ai",
    text: "ចាសបង! កាបូប Heavy Canvas Tote (One Size · Natural Ecru) នៅមានស្តុក ៩ តម្លៃ $14.00 ណាបង។ បងចង់យកប៉ុន្មាន ដើម្បីខ្ញុំរៀបចំសន្លឹក KHQR ជូន?",
    meta: "Heavy Canvas Tote · $14.00 · 9 in stock",
  },
];

export function PremotioToolTrace({ lang }: { lang: LandingLang }) {
  const copy = SANDBOX_COPY[lang];
  const isKh = lang === "kh";
  const khClass = isKh ? "font-khmer leading-relaxed" : "";
  const reducedMotion = usePrefersReducedMotion();

  const [channelId, setChannelId] = useState<SocialChannelId>("messenger");
  const [messages, setMessages] = useState<readonly SandboxMessage[]>(
    INITIAL_MESSAGES,
  );
  const activeChannel =
    SOCIAL_CHANNELS.find((ch) => ch.id === channelId) ?? SOCIAL_CHANNELS[0];
  const [inputVal, setInputVal] = useState("");
  const [aiPaused, setAiPaused] = useState(false);
  const [pass, setPass] = useState<ActivePassState>({
    product: SAMPLE_CATALOG[0],
    qty: 1,
    mode: "khqr",
    orderRef: "#TK-4124",
    ownerChecked: false,
  });

  const scrollBoxRef = useRef<HTMLDivElement | null>(null);
  const cardRef = useRef<HTMLDivElement | null>(null);
  const glareRef = useRef<HTMLDivElement | null>(null);
  const msgSeqRef = useRef(0);
  const tiltTargetRef = useRef({ rx: 0, ry: 0, gx: 50, gy: 50, active: false });
  const tiltCurrRef = useRef({ rx: 0, ry: 0, gx: 50, gy: 50 });

  // Imperative 60fps 3D lenticular tilt + holographic specular sheen on the Crimson KHQR card
  useEffect(() => {
    if (reducedMotion) return;
    let rafId = 0;

    const tick = () => {
      const t = tiltTargetRef.current;
      const c = tiltCurrRef.current;
      c.rx += (t.rx - c.rx) * 0.12;
      c.ry += (t.ry - c.ry) * 0.12;
      c.gx += (t.gx - c.gx) * 0.14;
      c.gy += (t.gy - c.gy) * 0.14;

      if (cardRef.current) {
        cardRef.current.style.transform = `perspective(1100px) rotateX(${c.rx.toFixed(2)}deg) rotateY(${c.ry.toFixed(2)}deg) translateZ(0)`;
      }
      if (glareRef.current) {
        glareRef.current.style.opacity = t.active ? "0.9" : "0.18";
        glareRef.current.style.background = `radial-gradient(circle at ${c.gx.toFixed(1)}% ${c.gy.toFixed(1)}%, rgba(255,255,255,0.34) 0%, rgba(255,255,255,0.06) 34%, rgba(255,255,255,0) 68%)`;
      }

      rafId = window.requestAnimationFrame(tick);
    };

    rafId = window.requestAnimationFrame(tick);
    return () => window.cancelAnimationFrame(rafId);
  }, [reducedMotion]);

  // Smoothly scroll chat box to newest turn
  useEffect(() => {
    const el = scrollBoxRef.current;
    if (el) {
      el.scrollTop = el.scrollHeight;
    }
  }, [messages]);

  const sendMessage = (textRaw: string) => {
    const text = textRaw.trim();
    if (!text) return;
    msgSeqRef.current += 1;
    const ts = `m-${msgSeqRef.current}`;

    if (aiPaused) {
      setMessages((prev) => [
        ...prev.slice(-6),
        { id: `owner-${ts}`, sender: "owner", text },
      ]);
      setInputVal("");
      return;
    }

    const result = parseBuyerMessage(text, pass.product);
    setPass({
      product: result.product,
      qty: result.qty,
      mode: result.mode,
      orderRef: result.orderRef,
      ownerChecked: false,
    });
    setMessages((prev) => [
      ...prev.slice(-5),
      { id: `buyer-${ts}`, sender: "buyer", text },
      {
        id: `ai-${ts}`,
        sender: "ai",
        text: result.reply,
        meta: `${result.product.name} · $${(result.product.price * result.qty).toFixed(2)} · ${result.product.stock} in stock`,
      },
    ]);
    setInputVal("");
  };

  const handleReset = () => {
    setAiPaused(false);
    setMessages(INITIAL_MESSAGES);
    setPass({
      product: SAMPLE_CATALOG[0],
      qty: 1,
      mode: "khqr",
      orderRef: "#TK-4124",
      ownerChecked: false,
    });
    setInputVal("");
  };

  const handleCardPointerMove = (e: React.PointerEvent<HTMLDivElement>) => {
    if (reducedMotion) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const nx = (e.clientX - rect.left) / rect.width;
    const ny = (e.clientY - rect.top) / rect.height;
    tiltTargetRef.current = {
      rx: (0.5 - ny) * 14,
      ry: (nx - 0.5) * 16,
      gx: nx * 100,
      gy: ny * 100,
      active: true,
    };
  };

  const handleCardPointerLeave = () => {
    tiltTargetRef.current = { rx: 0, ry: 0, gx: 50, gy: 30, active: false };
  };

  const totalUsd = `$${(pass.product.price * pass.qty).toFixed(2)}`;

  return (
    <section
      id="live-trace"
      data-dark-band="true"
      aria-label={copy.indexLabel}
      className="scroll-mt-28 relative overflow-hidden bg-[#0A0A0C] py-28 sm:py-36 text-[#F5F5F7]"
    >
      {/* Subtle monochrome studio skylight */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0"
        style={{
          background:
            "radial-gradient(60% 45% at 72% 48%, rgba(225,35,46,0.08) 0%, rgba(10,10,12,0) 62%), radial-gradient(58% 44% at 24% 12%, rgba(94,234,212,0.06) 0%, rgba(10,10,12,0) 64%)",
        }}
      />

      <div className="relative mx-auto max-w-[1440px] px-6 sm:px-10 lg:px-16">
        {/* Wide Editorial Header */}
        <div className="flex flex-col gap-8 lg:flex-row lg:items-end lg:justify-between">
          <div className="max-w-2xl">
            <p
              className={`text-xs font-semibold tracking-[0.06em] tabular-nums text-[#8E93A0] ${khClass}`}
            >
              {copy.indexLabel}
            </p>
            <h2
              className={`mt-4 text-[2.6rem] sm:text-[3.6rem] lg:text-[4.65rem] font-bold text-white ${
                isKh
                  ? "font-khmer font-semibold leading-[1.34] tracking-normal"
                  : "font-display leading-[0.94] tracking-[-0.032em]"
              }`}
            >
              <span className="block">{copy.headlineTop}</span>
              <span className="block">
                {copy.headlineBottomPrefix}{" "}
                <span className="text-[#5EEAD4]">{copy.headlineAccent}</span>
              </span>
            </h2>
          </div>

          <p
            className={`max-w-md text-[15px] sm:text-base text-[#A1A5B0] lg:pb-1 ${
              isKh ? "font-khmer leading-[1.85]" : "leading-[1.62]"
            }`}
          >
            {copy.subtitle}
          </p>
        </div>

        {/* Main 12-Column Interactive Stage: Live Typing Sandbox (Left) + Physical 3D KHQR Pass (Right) */}
        <div className="mt-14 sm:mt-16 grid grid-cols-1 items-center gap-10 lg:grid-cols-12 lg:gap-12">
          {/* LEFT (7 cols): REAL Interactive Khmer / Khmeringlish Live Chat Sandbox */}
          <div className="lg:col-span-7 flex flex-col overflow-hidden rounded-[28px] border border-white/[0.10] bg-[#111216] shadow-[0_38px_100px_-32px_rgba(0,0,0,0.9)]">
            {/* Sandbox Control Bar */}
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.08] bg-[#15171D] px-5 sm:px-6 py-4">
              <span
                className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-xs font-medium ${khClass} ${
                  aiPaused
                    ? "border-[#FCA5A5]/25 bg-[#EF4444]/10 text-[#FCA5A5]"
                    : "border-[#5EEAD4]/25 bg-[#5EEAD4]/10 text-[#5EEAD4]"
                }`}
              >
                <span
                  className={`h-1.5 w-1.5 rounded-full ${
                    aiPaused ? "bg-[#F87171]" : "bg-[#5EEAD4]"
                  }`}
                  aria-hidden="true"
                />
                {aiPaused ? copy.pausedBadge : copy.liveBadge}
              </span>

              <div className="flex items-center gap-2">
                <button
                  type="button"
                  aria-pressed={aiPaused}
                  onClick={() => setAiPaused((prev) => !prev)}
                  className={`inline-flex min-h-9 items-center gap-1.5 rounded-full px-3.5 text-xs font-semibold transition-colors ${khClass} ${
                    aiPaused
                      ? "bg-[#5EEAD4] text-[#0A0A0C] hover:bg-[#99F6E4]"
                      : "border border-white/15 bg-white/[0.08] text-white hover:bg-white/[0.16]"
                  }`}
                >
                  {aiPaused ? (
                    <Play size={12} aria-hidden="true" />
                  ) : (
                    <Pause size={12} aria-hidden="true" />
                  )}
                  <span>{aiPaused ? copy.resumeBtn : copy.pauseBtn}</span>
                </button>

                <button
                  type="button"
                  onClick={handleReset}
                  aria-label={copy.resetBtn}
                  className="inline-flex h-9 w-9 items-center justify-center rounded-full border border-white/12 bg-white/[0.04] text-[#A1A5B0] transition-colors hover:bg-white/[0.12] hover:text-white"
                >
                  <RotateCcw size={13} aria-hidden="true" />
                </button>
              </div>
            </div>

            {/* 4-Channel Switcher Strip (Facebook Messenger · TikTok · Instagram · Telegram) */}
            <div
              role="tablist"
              aria-label="Choose social channel"
              className="flex items-center gap-1.5 overflow-x-auto no-scrollbar border-b border-white/[0.06] bg-[#121419] px-5 sm:px-6 py-2.5"
            >
              {SOCIAL_CHANNELS.map((channel) => {
                const isActive = channel.id === channelId;
                return (
                  <button
                    key={channel.id}
                    type="button"
                    role="tab"
                    aria-selected={isActive}
                    onClick={() => setChannelId(channel.id)}
                    className={`inline-flex shrink-0 items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-medium transition-colors ${
                      isActive
                        ? "bg-white text-[#0A0A0C]"
                        : "border border-white/10 bg-white/[0.03] text-[#A1A5B0] hover:border-white/20 hover:text-white"
                    }`}
                  >
                    <span
                      className="h-1.5 w-1.5 rounded-full"
                      style={{
                        backgroundColor: isActive
                          ? "#00897B"
                          : channel.dotColor,
                      }}
                      aria-hidden="true"
                    />
                    <span>{channel.label}</span>
                  </button>
                );
              })}
            </div>

            {/* Quick Clickable Phnom Penh Prompts */}
            <div className="flex flex-wrap items-center gap-2 border-b border-white/[0.06] px-5 sm:px-6 py-3">
              {copy.quickPrompts.map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => {
                    if (aiPaused) setAiPaused(false);
                    sendMessage(prompt);
                  }}
                  className="rounded-full border border-white/12 bg-white/[0.04] px-3 py-1.5 text-xs font-medium text-[#D5D8E2] transition-colors hover:border-white/25 hover:bg-white/[0.10] hover:text-white"
                >
                  {prompt}
                </button>
              ))}
            </div>

            {/* Live Message Stream */}
            <div
              ref={scrollBoxRef}
              className="h-[340px] sm:h-[370px] overflow-y-auto px-5 sm:px-6 py-6 space-y-5"
            >
              {messages.map((msg) => {
                if (msg.sender === "buyer") {
                  return (
                    <div
                      key={msg.id}
                      className="toko-msg-enter flex flex-col items-start"
                    >
                      <span className="mb-1.5 inline-flex items-center gap-1.5 text-[11px] font-medium text-[#8E93A0]">
                        <span
                          className="h-1.5 w-1.5 rounded-full"
                          style={{ backgroundColor: activeChannel.dotColor }}
                          aria-hidden="true"
                        />
                        {activeChannel.buyerHandle} · {activeChannel.label}
                      </span>
                      <div className="max-w-[85%] rounded-[20px] rounded-tl-md bg-white/[0.10] px-4 py-3 text-sm sm:text-[15px] leading-[1.55] text-white">
                        {msg.text}
                      </div>
                    </div>
                  );
                }

                if (msg.sender === "owner") {
                  return (
                    <div
                      key={msg.id}
                      className="toko-msg-enter flex flex-col items-end"
                    >
                      <span
                        className={`mb-1.5 text-[11px] font-medium text-[#FCA5A5] ${khClass}`}
                      >
                        {copy.ownerTag}
                      </span>
                      <div className="max-w-[85%] rounded-[20px] rounded-tr-md border border-[#FCA5A5]/25 bg-[#EF4444]/15 px-4 py-3 text-sm sm:text-[15px] leading-[1.55] text-white">
                        {msg.text}
                      </div>
                    </div>
                  );
                }

                return (
                  <div
                    key={msg.id}
                    className="toko-msg-enter flex flex-col items-end"
                  >
                    <span
                      className={`mb-1.5 inline-flex items-center gap-1.5 text-[11px] font-medium text-[#5EEAD4] ${khClass}`}
                    >
                      <span
                        className="h-1.5 w-1.5 rounded-full bg-[#5EEAD4]"
                        aria-hidden="true"
                      />
                      {copy.aiTag}
                    </span>
                    <div className="max-w-[88%] rounded-[20px] rounded-tr-md bg-white px-4 py-3.5 text-[#0D0D10] shadow-[0_14px_34px_-12px_rgba(0,0,0,0.55)]">
                      <p className="font-khmer text-[13.5px] sm:text-sm leading-relaxed">
                        {msg.text}
                      </p>
                      {msg.meta ? (
                        <p className="mt-2 border-t border-black/[0.08] pt-2 font-display text-[11px] font-semibold tabular-nums text-[#00897B]">
                          {msg.meta}
                        </p>
                      ) : null}
                    </div>
                  </div>
                );
              })}

              {aiPaused ? (
                <div className="toko-msg-enter rounded-2xl border border-[#F87171]/25 bg-[#EF4444]/[0.08] px-4 py-3 text-xs text-[#FCA5A5]">
                  <span className={khClass}>{copy.ownerModeNotice}</span>
                </div>
              ) : null}
            </div>

            {/* Real Live Chat Input Form */}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                sendMessage(inputVal);
              }}
              className="border-t border-white/[0.08] bg-[#14161B] p-4 sm:px-6"
            >
              <div className="flex items-center gap-2 rounded-full border border-white/15 bg-[#0C0D10] py-1.5 pl-4 pr-1.5 focus-within:border-[#5EEAD4]/60 transition-colors">
                <input
                  type="text"
                  value={inputVal}
                  onChange={(e) => setInputVal(e.target.value)}
                  placeholder={
                    aiPaused ? copy.ownerPlaceholder : copy.buyerPlaceholder
                  }
                  aria-label="Try sending a Khmer or English message"
                  className={`min-w-0 flex-1 bg-transparent text-sm text-white placeholder:text-[#7A7F8C] focus:outline-none ${khClass}`}
                />
                <button
                  type="submit"
                  aria-label="Send message"
                  className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-white text-[#0A0A0C] transition-transform duration-200 hover:scale-105 active:scale-95"
                >
                  <ArrowUp size={16} aria-hidden="true" />
                </button>
              </div>
            </form>
          </div>

          {/* RIGHT (5 cols): Tactile 3D Mouse-Tiltable Official Crimson KHQR / COD Merchant Pass */}
          <div className="lg:col-span-5 flex flex-col items-center">
            <div
              onPointerMove={handleCardPointerMove}
              onPointerLeave={handleCardPointerLeave}
              className="w-full max-w-[390px] py-2"
            >
              <div
                ref={cardRef}
                className="relative overflow-hidden rounded-[28px] bg-white text-[#0D0D10] shadow-[0_44px_95px_-28px_rgba(0,0,0,0.92),0_0_0_1px_rgba(255,255,255,0.14)] will-change-transform"
              >
                {/* Live Lenticular Cursor Specular Glare */}
                <div
                  ref={glareRef}
                  aria-hidden="true"
                  className="pointer-events-none absolute inset-0 z-20 transition-opacity duration-300"
                  style={{ opacity: 0.18 }}
                />

                {/* Official Crimson KHQR Banner + Signature Right-Corner Diagonal Notch */}
                <div className="relative bg-[#E1232E] px-6 py-4 text-center text-white">
                  <span className="font-display text-base font-bold tracking-[0.18em]">
                    KHQR
                  </span>
                  <svg
                    aria-hidden="true"
                    viewBox="0 0 32 28"
                    fill="none"
                    className="pointer-events-none absolute -bottom-[22px] right-0 h-[23px] w-[26px]"
                  >
                    <path d="M0 0H32V28L0 0Z" fill="#E1232E" />
                  </svg>
                </div>

                {/* Live Matched Order + Authentic KHQR / COD Body */}
                <div className="relative z-10 px-6 pb-6 pt-5">
                  <div className="flex items-center gap-3.5 pr-4">
                    <div className="relative h-14 w-14 shrink-0 overflow-hidden rounded-2xl border border-black/[0.08] bg-[#F5F6F8]">
                      <Image
                        src={pass.product.image}
                        alt={pass.product.name}
                        width={96}
                        height={96}
                        unoptimized
                        className="h-full w-full object-cover"
                      />
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="text-[11px] font-semibold tracking-[0.05em] text-[#6E6E73]">
                        STREETWEAR PHNOM PENH
                      </p>
                      <p className="truncate font-display text-base font-bold tracking-[-0.02em] text-[#0D0D10]">
                        {pass.product.name}
                      </p>
                      <p className="text-xs font-medium text-[#6E6E73] tabular-nums">
                        {pass.orderRef} · Qty {pass.qty}
                      </p>
                    </div>
                  </div>

                  <div className="mt-4 flex items-baseline justify-between border-b border-dashed border-black/15 pb-4">
                    <div className="flex items-baseline gap-1.5">
                      <span className="font-display text-3xl font-bold tracking-[-0.035em] tabular-nums text-[#0D0D10]">
                        {totalUsd}
                      </span>
                      <span className="text-xs font-semibold text-[#6E6E73]">
                        USD
                      </span>
                    </div>
                    <span className="rounded-full bg-[#00897B]/10 px-2.5 py-1 text-[11px] font-semibold tabular-nums text-[#00695C]">
                      {pass.product.stock} in stock
                    </span>
                  </div>

                  {pass.mode === "cod" ? (
                    <div className="my-6 rounded-2xl border border-black/[0.08] bg-[#F6F7F9] p-5 text-center">
                      <span
                        className={`inline-flex items-center gap-1.5 rounded-full bg-[#0D0D10] px-3 py-1 text-xs font-semibold text-white ${khClass}`}
                      >
                        <ShieldCheck size={13} aria-hidden="true" />
                        {copy.codBadge}
                      </span>
                      <p
                        className={`mt-3 text-xs text-[#5C606B] ${
                          isKh ? "font-khmer leading-[1.8]" : "leading-[1.55]"
                        }`}
                      >
                        {copy.codSub}
                      </p>
                    </div>
                  ) : (
                    <div className="my-5 flex flex-col items-center">
                      <TactileKhqrMatrix />

                      <div
                        className={`mt-4 inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-semibold transition-colors ${khClass} ${
                          pass.ownerChecked
                            ? "border-[#00897B]/30 bg-[#00897B]/10 text-[#00695C]"
                            : "border-black/[0.10] bg-[#F6F7F9] text-[#4B505C]"
                        }`}
                      >
                        {pass.ownerChecked ? (
                          <Check size={13} aria-hidden="true" />
                        ) : (
                          <span
                            className="h-1.5 w-1.5 rounded-full bg-[#E1232E]"
                            aria-hidden="true"
                          />
                        )}
                        <span>
                          {pass.ownerChecked
                            ? copy.khqrVerified
                            : copy.khqrPending}
                        </span>
                      </div>
                    </div>
                  )}

                  {pass.mode === "khqr" ? (
                    <button
                      type="button"
                      onClick={() =>
                        setPass((prev) => ({
                          ...prev,
                          ownerChecked: !prev.ownerChecked,
                        }))
                      }
                      className={`min-h-11 w-full rounded-full text-xs sm:text-[13px] font-semibold transition-colors ${khClass} ${
                        pass.ownerChecked
                          ? "border border-black/15 bg-white text-[#0D0D10] hover:bg-[#F5F5F7]"
                          : "bg-[#0D0D10] text-white hover:bg-black"
                      }`}
                    >
                      {pass.ownerChecked
                        ? copy.khqrResetBtn
                        : copy.khqrToggleBtn}
                    </button>
                  ) : null}
                </div>
              </div>
            </div>

            <p className={`mt-4 text-center text-xs text-[#8E93A0] ${khClass}`}>
              {copy.passHint}
            </p>
          </div>
        </div>

        <p
          className={`mt-12 text-center text-xs text-[#7A7F8C] ${
            isKh ? "font-khmer leading-relaxed" : ""
          }`}
        >
          {copy.honestyFoot}
        </p>
      </div>
    </section>
  );
}
