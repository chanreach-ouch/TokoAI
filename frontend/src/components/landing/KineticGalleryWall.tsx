"use client";

import {
  type CSSProperties,
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import Image from "next/image";
import {
  ArrowDown,
  BookOpen,
  Check,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  CreditCard,
  MapPin,
  MessageSquare,
  Mic,
  Minus,
  Package,
  Pause,
  Play,
  QrCode,
  ScanLine,
  Search,
  SendHorizontal,
  Settings,
  ShieldCheck,
  ShoppingBag,
  Sparkles,
  Stethoscope,
  Truck,
  Users,
  Volume2,
} from "lucide-react";
import type { LandingLang } from "./types";
import { usePrefersReducedMotion } from "./motion-hooks";
import { TokoLogo } from "./TokoLogo";

type IndustryId = "skincare" | "electronics" | "cafe" | "fashion" | "clinic";
type ModuleIndex = 0 | 1 | 2 | 3 | 4;
type ChannelKey = "messenger" | "tiktok" | "instagram" | "telegram";
type OrderStage = "pending" | "packed" | "handed_over";
type PaymentMethod = "khqr" | "cod";

interface LocalizedText {
  en: string;
  kh: string;
}

interface IndustryThread {
  id: string;
  channel: ChannelKey;
  buyerName: string;
  buyerHandle: string;
  initials: string;
  time: string;
  followUpTime: string;
  unread: boolean;
  preview: string;
  buyerMessage: string;
  buyerIsKhmer: boolean;
  lookupNote: LocalizedText;
  aiReply: string;
  buyerFollowUp: string;
  buyerFollowUpIsKhmer: boolean;
  ownerDraft: string;
}

interface IndustryOrder {
  id: string;
  code: string;
  buyerName: string;
  phone: string;
  district: LocalizedText;
  qtySummary: LocalizedText;
  totalUsd: string;
  totalKhr: string;
  paymentMethod: PaymentMethod;
  courierNote: LocalizedText;
  initialStage: OrderStage;
}

interface IndustryProfile {
  id: IndustryId;
  label: LocalizedText;
  shopName: string;
  shopInitials: string;
  ownerEmail: string;
  productImage: string | null;
  productImageAlt: LocalizedText;
  productTitle: LocalizedText;
  sku: string;
  priceUsd: string;
  priceKhr: string;
  stockSummary: LocalizedText;
  options: readonly string[];
  faqRules: readonly [LocalizedText, LocalizedText, LocalizedText];
  voiceTranscript: string;
  voiceAiReply: string;
  orders: readonly [IndustryOrder, IndustryOrder, IndustryOrder];
  leadCustomer: {
    name: string;
    phone: string;
    carrier: "Smart" | "Cellcard" | "Metfone";
    district: LocalizedText;
    orders: number;
    totalUsd: string;
  };
  threads: readonly [
    IndustryThread,
    IndustryThread,
    IndustryThread,
    IndustryThread,
  ];
}

interface StaticCustomerRow {
  id: string;
  name: string;
  phone: string;
  carrier: "Smart" | "Cellcard" | "Metfone";
  district: LocalizedText;
  orders: number;
  totalUsd: string;
}

interface GuardrailKeyConfig {
  id: "autoPriceStock" | "pauseVip" | "ownerOnlyPayment" | "staffInboxPacking";
  title: LocalizedText;
  description: LocalizedText;
  tag: LocalizedText;
}

interface PermissionMatrixRow {
  id: string;
  label: LocalizedText;
  owner: boolean;
  staff: boolean;
}

const CHANNEL_META: Record<ChannelKey, { label: string; short: string }> = {
  messenger: { label: "Messenger", short: "FB" },
  tiktok: { label: "TikTok", short: "TT" },
  instagram: { label: "Instagram", short: "IG" },
  telegram: { label: "Telegram", short: "TG" },
};

const INDUSTRIES: readonly IndustryProfile[] = [
  {
    id: "skincare",
    label: { en: "Skincare", kh: "គ្រឿងសម្អាង" },
    shopName: "Malis Skincare PP",
    shopInitials: "MS",
    ownerEmail: "malis@malisskincare.kh",
    productImage: "/images/landing/skincare-serum.jpg",
    productImageAlt: {
      en: "Glow Vitamin C Serum 30ml bottle from Malis Skincare PP",
      kh: "ដបសេរ៉ូម Glow Vitamin C 30ml របស់ Malis Skincare PP",
    },
    productTitle: {
      en: "Glow Vitamin C Serum 30ml",
      kh: "សេរ៉ូម Glow Vitamin C 30ml",
    },
    sku: "SKU-SRM-30",
    priceUsd: "$16.00",
    priceKhr: "~65,600 ៛",
    stockSummary: { en: "12 bottles in stock", kh: "នៅសល់ ១២ ដបក្នុងស្តុក" },
    options: ["30ml Single", "2× Bundle · $30", "Sensitive Skin"],
    faqRules: [
      {
        en: "Phnom Penh same-day delivery $1.50 · Provinces $2.00 via Virak Buntham.",
        kh: "ដឹកក្នុងភ្នំពេញដល់ក្នុងថ្ងៃ $1.50 · តាមខេត្ត $2.00 តាមវីរៈប៊ុនថាំ។",
      },
      {
        en: "100% sealed bottles · Suitable for oily & sensitive skin.",
        kh: "ទំនិញថ្មីមានតែមបិទជិត · ប្រើបានទាំងស្បែកខ្លាញ់ និងស្បែកងាយប្រតិកម្ម។",
      },
      {
        en: "Bakong KHQR or Phnom Penh COD accepted · Owner verifies bank slips.",
        kh: "ទទួលទាំង Bakong KHQR និង COD ភ្នំពេញ · ម្ចាស់ហាងពិនិត្យលុយធនាគារផ្ទាល់។",
      },
    ],
    voiceTranscript:
      "បង អាសេរ៉ូមវីតាមីន C ហ្នឹងប្រើសម្រាប់ស្បែកមុខខ្លាញ់បានអត់? បើបានយកមួយដប ផ្ញើមកបឹងកេងកង។",
    voiceAiReply:
      "ចាសបង! សេរ៉ូម Glow Vitamin C ប្រើបានស្បែកខ្លាញ់ និងមិនស្អិតមុខទេ។ តម្លៃ $16.00 បូកដឹកបឹងកេងកង $1.50 ស្មើ $17.50។ បងផ្ញើលេខទូរស័ព្ទមក ខ្ញុំកត់ជូនភ្លាម។",
    orders: [
      {
        id: "sk-ord-1",
        code: "#TK-4029",
        buyerName: "Dalin Meas",
        phone: "012 884 921",
        district: { en: "BKK1 · St. 310", kh: "បឹងកេងកង១ · ផ្លូវ ៣១០" },
        qtySummary: {
          en: "2× Glow Vitamin C Bundle 30ml",
          kh: "២× ឈុតសេរ៉ូម Glow Vitamin C 30ml",
        },
        totalUsd: "$31.50",
        totalKhr: "~129,150 ៛",
        paymentMethod: "khqr",
        courierNote: {
          en: "Same-day PP rider · BKK1",
          kh: "អ្នកដឹកភ្នំពេញក្នុងថ្ងៃ · បឹងកេងកង១",
        },
        initialStage: "pending",
      },
      {
        id: "sk-ord-2",
        code: "#TK-4030",
        buyerName: "Channary Kim",
        phone: "093 612 409",
        district: { en: "Toul Kork · St. 592", kh: "ទួលគោក · ផ្លូវ ៥៩២" },
        qtySummary: {
          en: "1× Glow Vitamin C Serum 30ml",
          kh: "១× សេរ៉ូម Glow Vitamin C 30ml",
        },
        totalUsd: "$17.50",
        totalKhr: "~71,750 ៛",
        paymentMethod: "cod",
        courierNote: {
          en: "Phnom Penh Rider · Toul Kork",
          kh: "អ្នកដឹកភ្នំពេញ · ទួលគោក",
        },
        initialStage: "packed",
      },
      {
        id: "sk-ord-3",
        code: "#TK-4028",
        buyerName: "Raksa Nhem",
        phone: "011 904 287",
        district: {
          en: "Siem Reap · Virak Buntham",
          kh: "សៀមរាប · វីរៈប៊ុនថាំ",
        },
        qtySummary: {
          en: "1× Glow Vitamin C Serum 30ml",
          kh: "១× សេរ៉ូម Glow Vitamin C 30ml",
        },
        totalUsd: "$18.00",
        totalKhr: "~73,800 ៛",
        paymentMethod: "khqr",
        courierNote: {
          en: "Virak Buntham · Pub Street branch",
          kh: "វីរៈប៊ុនថាំ · សាខាសៀមរាប",
        },
        initialStage: "handed_over",
      },
    ],
    leadCustomer: {
      name: "Dalin Meas",
      phone: "012 884 921",
      carrier: "Cellcard",
      district: { en: "BKK1 · St. 310", kh: "បឹងកេងកង១ · ផ្លូវ ៣១០" },
      orders: 4,
      totalUsd: "$92.50",
    },
    threads: [
      {
        id: "sk-1",
        channel: "tiktok",
        buyerName: "Dalin Meas",
        buyerHandle: "@dalin_beauty",
        initials: "DM",
        time: "2:14 PM",
        followUpTime: "2:15 PM",
        unread: true,
        preview: "ឈុតសេរ៉ូម ២ ដបមានបញ្ចុះតម្លៃអត់បង? ដឹកបឹងកេងកងប៉ុន្មាន?",
        buyerMessage: "ឈុតសេរ៉ូម ២ ដបមានបញ្ចុះតម្លៃអត់បង? ដឹកបឹងកេងកងប៉ុន្មាន?",
        buyerIsKhmer: true,
        lookupNote: {
          en: "Matched SKU-SRM-30 · 2× Bundle $30.00 · BKK1 $1.50",
          kh: "ផ្ទៀងផ្ទាត់ SKU-SRM-30 · ឈុត ២ ដប $30.00 · ដឹក $1.50",
        },
        aiReply:
          "ចាសបង! ឈុតសេរ៉ូម Glow Vitamin C ២ ដបតម្លៃពិសេស $30.00 សន្សំបាន $2.00 ដឹកក្នុងបឹងកេងកង $1.50 ស្មើ $31.50 នៅមានស្តុកស្រាប់បង។",
        buyerFollowUp:
          "ចាស យក ១ ឈុតបង ផ្ញើមកផ្លូវ ៣១០ បឹងកេងកង១ លេខ 012 884 921។",
        buyerFollowUpIsKhmer: true,
        ownerDraft:
          "ចាសបង ខ្ញុំកត់លេខ 012 884 921 និងថែមសំណាកឡេការពារកម្តៅថ្ងៃជូនបង ១ កញ្ចប់ផងណា!",
      },
      {
        id: "sk-2",
        channel: "instagram",
        buyerName: "Raksa Nhem",
        buyerHandle: "@raksa.daily",
        initials: "RN",
        time: "1:52 PM",
        followUpTime: "1:54 PM",
        unread: false,
        preview: "Send to Siem Reap how many days?",
        buyerMessage: "Send to Siem Reap how many days?",
        buyerIsKhmer: false,
        lookupNote: {
          en: "FAQ matched · Province courier 1–2 days",
          kh: "ទាញចម្លើយពី FAQ · ផ្ញើតាមខេត្ត ១–២ ថ្ងៃ",
        },
        aiReply:
          "ចាសបង ផ្ញើទៅសៀមរាបតាមវីរៈប៊ុនថាំប្រើពេល ១ ថ្ងៃ ថ្លៃដឹក $2.00 បង។ បងចង់យក ១ ដប ឬ ២ ដបដែរ?",
        buyerFollowUp:
          "Take 1 bottle bong, Virak Buntham Pub Street branch, 011 904 287.",
        buyerFollowUpIsKhmer: false,
        ownerDraft: "បងផ្ញើវិក្កយបត្រ KHQR មកណា ខ្ញុំដាក់ផ្ញើជើងឡានល្ងាចនេះជូន។",
      },
      {
        id: "sk-3",
        channel: "telegram",
        buyerName: "Vannak Tep",
        buyerHandle: "@vannak_tk",
        initials: "VT",
        time: "1:30 PM",
        followUpTime: "1:31 PM",
        unread: false,
        preview: "បានផ្ញើវិក្កយបត្រ KHQR ហើយបង",
        buyerMessage: "បានផ្ញើវិក្កយបត្រ KHQR ហើយបង",
        buyerIsKhmer: true,
        lookupNote: {
          en: "Flagged for owner bank check · Never auto-marked paid",
          kh: "រង់ចាំម្ចាស់ហាងពិនិត្យធនាគារ · មិនបញ្ជាក់ស្វ័យប្រវត្តិទេ",
        },
        aiReply:
          "អរគុណច្រើនបង! ម្ចាស់ហាងកំពុងពិនិត្យផ្ទៀងផ្ទាត់លើគណនីធនាគារ រួចនឹងរៀបចំវេចខ្ចប់ជូនបងភ្លាម។",
        buyerFollowUp: "បាទបង ផ្ញើមកផ្លូវ ៥៩២ ទួលគោក លេខ 093 612 409 ណា។",
        buyerFollowUpIsKhmer: true,
        ownerDraft: "ខ្ញុំបានពិនិត្យឃើញលុយចូលគណនីរួចហើយបង កំពុងខ្ចប់ជូនឥឡូវនេះ!",
      },
      {
        id: "sk-4",
        channel: "messenger",
        buyerName: "Sreyka Ouk",
        buyerHandle: "@sreyka.pp",
        initials: "SO",
        time: "1:12 PM",
        followUpTime: "1:14 PM",
        unread: false,
        preview: "ស្បែកមុខងាយប្រតិកម្មប្រើសេរ៉ូមនេះបានអត់បង?",
        buyerMessage: "ស្បែកមុខងាយប្រតិកម្មប្រើសេរ៉ូមនេះបានអត់បង?",
        buyerIsKhmer: true,
        lookupNote: {
          en: "Catalog matched · Alcohol-free sensitive formula",
          kh: "ផ្ទៀងផ្ទាត់បញ្ជី · រូបមន្តទន់ភ្លន់សម្រាប់ស្បែកងាយប្រតិកម្ម",
        },
        aiReply:
          "ប្រើបានបង! រូបមន្តទន់ភ្លន់គ្មានជាតិអាល់កុល ប្រើបានទាំងស្បែកខ្លាញ់ និងស្បែកងាយប្រតិកម្ម តម្លៃ $16.00។",
        buyerFollowUp: "ចាស យក ១ ដបសាកមើលសិន ផ្ញើមកសែនសុខ 096 318 442។",
        buyerFollowUpIsKhmer: true,
        ownerDraft: "ចាសបង ខ្ញុំកត់ទុកជូនហើយ អ្នកដឹកចេញម៉ោង ៣:៣០ រសៀលនេះណា!",
      },
    ],
  },
  {
    id: "electronics",
    label: { en: "Electronics", kh: "អេឡិចត្រូនិក" },
    shopName: "KhmTech Audio PP",
    shopInitials: "KT",
    ownerEmail: "sophea@khmtechaudio.kh",
    productImage: "/images/landing/wireless-earbuds.jpg",
    productImageAlt: {
      en: "ANC Pro Wireless Earbuds with charging case from KhmTech Audio PP",
      kh: "កាសប៊្លូធូស ANC Pro ជាមួយប្រអប់សាករបស់ KhmTech Audio PP",
    },
    productTitle: {
      en: "ANC Pro Wireless Earbuds USB-C",
      kh: "កាសប៊្លូធូស ANC Pro USB-C",
    },
    sku: "SKU-ANC-WHT",
    priceUsd: "$29.00",
    priceKhr: "~118,900 ៛",
    stockSummary: { en: "9 units in stock", kh: "នៅសល់ ៩ ប្រអប់ក្នុងស្តុក" },
    options: ["Matte White", "Obsidian Black", "6-Month Warranty"],
    faqRules: [
      {
        en: "6-month local replacement warranty for charging & Bluetooth faults.",
        kh: "ធានាប្តូរថ្មី ៦ ខែសម្រាប់បញ្ហាការសាកថ្ម និងការភ្ជាប់ Bluetooth។",
      },
      {
        en: "Test before paying COD in Phnom Penh · Delivery $1.50.",
        kh: "អាចតេស្តសំឡេងមុនបង់លុយ COD ក្នុងភ្នំពេញ · ដឹក $1.50។",
      },
      {
        en: "Works with iPhone, Samsung & Android · USB-C cable included in box.",
        kh: "ភ្ជាប់បានទាំង iPhone និង Android · មានខ្សែសាក USB-C ក្នុងប្រអប់ស្រាប់។",
      },
    ],
    voiceTranscript:
      "បង កាស ANC ហ្នឹងភ្ជាប់ iPhone 15 បានស្រួលអត់? ហើយថ្មប្រើបានប៉ុន្មានម៉ោង?",
    voiceAiReply:
      "បាទបង! ភ្ជាប់ iPhone និង Android បានភ្លាមៗ ថ្មកាសប្រើបាន ៦ ម៉ោង និងរួមប្រអប់សាក ២៨ ម៉ោង មានធានា ៦ ខែ តម្លៃ $29.00។ បងយកពណ៌ស ឬខ្មៅដែរ?",
    orders: [
      {
        id: "el-ord-1",
        code: "#TK-4108",
        buyerName: "Vichea Kong",
        phone: "096 442 118",
        district: { en: "Toul Kork · St. 315", kh: "ទួលគោក · ផ្លូវ ៣១៥" },
        qtySummary: {
          en: "1× ANC Pro Earbuds · Matte White",
          kh: "១× កាស ANC Pro · ពណ៌ស",
        },
        totalUsd: "$30.50",
        totalKhr: "~125,050 ៛",
        paymentMethod: "khqr",
        courierNote: {
          en: "Same-day PP rider · Toul Kork",
          kh: "អ្នកដឹកភ្នំពេញក្នុងថ្ងៃ · ទួលគោក",
        },
        initialStage: "pending",
      },
      {
        id: "el-ord-2",
        code: "#TK-4109",
        buyerName: "Visal R.",
        phone: "015 883 210",
        district: { en: "Sen Sok · Aeon 2", kh: "សែនសុខ · អ៊ីអន ២" },
        qtySummary: {
          en: "1× ANC Pro Earbuds · Obsidian Black",
          kh: "១× កាស ANC Pro · ពណ៌ខ្មៅ",
        },
        totalUsd: "$30.50",
        totalKhr: "~125,050 ៛",
        paymentMethod: "cod",
        courierNote: {
          en: "Express Rider · Sen Sok",
          kh: "អ្នកដឹករហ័ស · សែនសុខ",
        },
        initialStage: "packed",
      },
      {
        id: "el-ord-3",
        code: "#TK-4107",
        buyerName: "Borey S.",
        phone: "012 401 779",
        district: { en: "BKK1 · St. 306", kh: "បឹងកេងកង១ · ផ្លូវ ៣០៦" },
        qtySummary: {
          en: "2× ANC Pro Earbuds · White & Black",
          kh: "២× កាស ANC Pro · ពណ៌ស និងខ្មៅ",
        },
        totalUsd: "$59.50",
        totalKhr: "~243,950 ៛",
        paymentMethod: "khqr",
        courierNote: {
          en: "Express Rider · BKK1",
          kh: "អ្នកដឹករហ័ស · បឹងកេងកង១",
        },
        initialStage: "handed_over",
      },
    ],
    leadCustomer: {
      name: "Vichea Kong",
      phone: "096 442 118",
      carrier: "Smart",
      district: { en: "Toul Kork · St. 315", kh: "ទួលគោក · ផ្លូវ ៣១៥" },
      orders: 3,
      totalUsd: "$94.00",
    },
    threads: [
      {
        id: "el-1",
        channel: "tiktok",
        buyerName: "Vichea Kong",
        buyerHandle: "@vichea_tech",
        initials: "VK",
        time: "2:16 PM",
        followUpTime: "2:17 PM",
        unread: true,
        preview: "Bong earbuds ANC mean warranty ot? tlai ponman?",
        buyerMessage: "Bong earbuds ANC mean warranty ot? tlai ponman?",
        buyerIsKhmer: false,
        lookupNote: {
          en: "Matched SKU-ANC-WHT · 9 in stock · 6-mo warranty",
          kh: "ផ្ទៀងផ្ទាត់ SKU-ANC-WHT · នៅសល់ ៩ · ធានា ៦ ខែ",
        },
        aiReply:
          "បាទបង! កាស ANC Pro នៅមានស្តុក ៩ ប្រអប់ តម្លៃ $29.00 មានធានាប្តូរថ្មី ៦ ខែ។ មានពណ៌ស និងខ្មៅ បងចង់យកពណ៌ណាដែរ?",
        buyerFollowUp:
          "Yok 1 Matte White bong, Toul Kork St. 315, 096 442 118.",
        buyerFollowUpIsKhmer: false,
        ownerDraft:
          "បាទបង ខ្ញុំតេស្តសំឡេងរួចហើយ ដាក់ប័ណ្ណធានា ៦ ខែជូនក្នុងប្រអប់ស្រាប់ណា!",
      },
      {
        id: "el-2",
        channel: "messenger",
        buyerName: "Pich V.",
        buyerHandle: "@pich_pp",
        initials: "PV",
        time: "2:01 PM",
        followUpTime: "2:03 PM",
        unread: false,
        preview: "ដឹកទៅសែនសុខថ្ងៃនេះទាន់អត់បង?",
        buyerMessage: "ដឹកទៅសែនសុខថ្ងៃនេះទាន់អត់បង?",
        buyerIsKhmer: true,
        lookupNote: {
          en: "Delivery FAQ matched · Same-day PP $1.50",
          kh: "ទាញពី FAQ · ដឹកភ្នំពេញក្នុងថ្ងៃ $1.50",
        },
        aiReply:
          "ទាន់បង! ដឹកទៅសែនសុខថ្ងៃនេះ $1.50 ហើយបងអាចតេស្តសំឡេងមុនបង់ COD បាន។",
        buyerFollowUp:
          "បាទ យកពណ៌ខ្មៅ ១ ប្រអប់ បង់ COD នៅជិតអ៊ីអន ២ លេខ 015 883 210។",
        buyerFollowUpIsKhmer: true,
        ownerDraft: "បាទបង កត់ទុករួចហើយ អ្នកដឹកចេញម៉ោង ៤ ល្ងាចនេះណា។",
      },
      {
        id: "el-3",
        channel: "telegram",
        buyerName: "Borey S.",
        buyerHandle: "@borey_dev",
        initials: "BS",
        time: "1:45 PM",
        followUpTime: "1:46 PM",
        unread: false,
        preview: "Yok 2 boxes white + black",
        buyerMessage: "Yok 2 boxes white + black",
        buyerIsKhmer: false,
        lookupNote: {
          en: "Stock checked · White & Black available",
          kh: "ពិនិត្យស្តុករួច · មានទាំងពណ៌ស និងខ្មៅ",
        },
        aiReply:
          "បាទបង ២ ប្រអប់ ពណ៌ស ១ និងពណ៌ខ្មៅ ១ ស្មើ $58.00 ដឹកភ្នំពេញ $1.50។ បងចង់បង់ KHQR ឬ COD ដែរ?",
        buyerFollowUp: "Pay KHQR bong, send to BKK1 St. 306, 012 401 779.",
        buyerFollowUpIsKhmer: false,
        ownerDraft: "អរគុណបង! ខ្ញុំរៀបចំប្រអប់ទាំង ២ ទុកជូនហើយ។",
      },
      {
        id: "el-4",
        channel: "instagram",
        buyerName: "Dara N.",
        buyerHandle: "@dara.sound",
        initials: "DN",
        time: "1:20 PM",
        followUpTime: "1:22 PM",
        unread: false,
        preview: "ថ្មកាសស្តាប់តន្ត្រីបានប៉ុន្មានម៉ោងបង?",
        buyerMessage: "ថ្មកាសស្តាប់តន្ត្រីបានប៉ុន្មានម៉ោងបង?",
        buyerIsKhmer: true,
        lookupNote: {
          en: "Spec matched · 6h earbuds · 28h with USB-C case",
          kh: "ផ្ទៀងផ្ទាត់ព័ត៌មាន · ៦ ម៉ោង និង ២៨ ម៉ោងរួមប្រអប់សាក",
        },
        aiReply:
          "បាទបង ស្តាប់ជាប់បាន ៦ ម៉ោង និងរួមប្រអប់សាកបាន ២៨ ម៉ោង មានខ្សែ USB-C ក្នុងប្រអប់ស្រាប់។",
        buyerFollowUp:
          "ល្អណាស់បង យកពណ៌ស ១ ប្រអប់ ដឹកជ្រោយចង្វារ 097 512 908។",
        buyerFollowUpIsKhmer: true,
        ownerDraft: "បាទបង ខ្ញុំរៀបចំប្រអប់ពណ៌សជូនបងឥឡូវនេះហើយ!",
      },
    ],
  },
  {
    id: "cafe",
    label: { en: "Café", kh: "កាហ្វេ និងនំ" },
    shopName: "Sora Matcha & Bake",
    shopInitials: "SM",
    ownerEmail: "sora@soramatcha.kh",
    productImage: "/images/landing/matcha-coffee-box.jpg",
    productImageAlt: {
      en: "Uji Matcha Latte and artisan pastry gift box from Sora Matcha & Bake",
      kh: "ឈុតកាហ្វេ Uji Matcha និងនំដុតថ្មីរបស់ Sora Matcha & Bake",
    },
    productTitle: {
      en: "Uji Matcha & Pastry Box · 4 pcs",
      kh: "ឈុត Uji Matcha និងនំដុត · ៤ ដុំ",
    },
    sku: "SKU-MTC-BOX4",
    priceUsd: "$12.50",
    priceKhr: "~51,250 ៛",
    stockSummary: { en: "8 boxes baked today", kh: "ដុតថ្មីថ្ងៃនេះសល់ ៨ ប្រអប់" },
    options: ["50% Sweet", "Oat Milk +$0.75", "Office Box · 8 pcs"],
    faqRules: [
      {
        en: "Freshly whisked Uji ceremonial matcha · Choose 0%, 50%, or 100% sugar.",
        kh: "ឆុងថ្មីៗពីម្សៅ Uji Matcha · អាចរើសស្ករ 0%, 50% ឬ 100%។",
      },
      {
        en: "Dispatched within 35 mins inside BKK1, Daun Penh & Toul Kork.",
        kh: "ដឹកដល់ក្នុង ៣៥ នាទីសម្រាប់បឹងកេងកង ដូនពេញ និងទួលគោក។",
      },
      {
        en: "Insulated ice pack included for office deliveries · Labelled cup lids.",
        kh: "មានថង់រក្សាត្រជាក់សម្រាប់ដឹកការិយាល័យ · ដាក់ស្លាកកម្រិតស្ករលើកែវនីមួយៗ។",
      },
    ],
    voiceTranscript:
      "បង យកឈុត Matcha នំ ៤ ដុំមួយប្រអប់ ដាក់ស្ករ ៥០% ហើយប្តូរទឹកដោះគោ Oat Milk ណា។",
    voiceAiReply:
      "ចាសបង! ឈុត Uji Matcha & Pastry Box ស្ករ ៥០% និង Oat Milk តម្លៃ $13.25 នៅសល់ ៨ ប្រអប់។ បងផ្ញើទីតាំងការិយាល័យ និងលេខទូរស័ព្ទមក ខ្ញុំរៀបចំឆុងជូនភ្លាម។",
    orders: [
      {
        id: "cf-ord-1",
        code: "#TK-4182",
        buyerName: "Meymey Heng",
        phone: "015 702 334",
        district: { en: "Daun Penh · Norodom", kh: "ដូនពេញ · មហាវិថីនរោត្តម" },
        qtySummary: {
          en: "1× Uji Matcha Box · 50% Sweet, Oat",
          kh: "១× ឈុត Uji Matcha · ស្ករ ៥០%, Oat",
        },
        totalUsd: "$14.75",
        totalKhr: "~60,475 ៛",
        paymentMethod: "khqr",
        courierNote: {
          en: "Shop Rider · 30 min express",
          kh: "អ្នកដឹកហាង · ដឹកដល់ក្នុង ៣០ នាទី",
        },
        initialStage: "packed",
      },
      {
        id: "cf-ord-2",
        code: "#TK-4183",
        buyerName: "Lina Office",
        phone: "012 918 440",
        district: { en: "Daun Penh · Exchange Sq", kh: "ដូនពេញ · អ៊ីកឆេងស្វែរ" },
        qtySummary: {
          en: "2× Uji Matcha Box · 50% Sweet",
          kh: "២× ឈុត Uji Matcha · ស្ករ ៥០%",
        },
        totalUsd: "$26.00",
        totalKhr: "~106,600 ៛",
        paymentMethod: "cod",
        courierNote: {
          en: "Shop Rider · Daun Penh",
          kh: "អ្នកដឹកហាង · ដូនពេញ",
        },
        initialStage: "pending",
      },
      {
        id: "cf-ord-3",
        code: "#TK-4181",
        buyerName: "Kosal Office",
        phone: "012 664 102",
        district: { en: "BKK1 · St. 63", kh: "បឹងកេងកង១ · ផ្លូវ ៦៣" },
        qtySummary: {
          en: "3× Uji Matcha Box · Mixed Sugar",
          kh: "៣× ឈុត Uji Matcha · ចម្រុះកម្រិតស្ករ",
        },
        totalUsd: "$39.00",
        totalKhr: "~159,900 ៛",
        paymentMethod: "khqr",
        courierNote: {
          en: "Shop Rider · Delivered before 3:30 PM",
          kh: "អ្នកដឹកហាង · ដឹកមុនម៉ោង ៣:៣០",
        },
        initialStage: "handed_over",
      },
    ],
    leadCustomer: {
      name: "Meymey Heng",
      phone: "015 702 334",
      carrier: "Smart",
      district: { en: "Daun Penh · Norodom", kh: "ដូនពេញ · មហាវិថីនរោត្តម" },
      orders: 7,
      totalUsd: "$102.25",
    },
    threads: [
      {
        id: "cf-1",
        channel: "instagram",
        buyerName: "Meymey Heng",
        buyerHandle: "@meymey.eats",
        initials: "MH",
        time: "2:12 PM",
        followUpTime: "2:13 PM",
        unread: true,
        preview: "Bong matcha box 4 pcs mean today ot? oat milk ban ot?",
        buyerMessage: "Bong matcha box 4 pcs mean today ot? oat milk ban ot?",
        buyerIsKhmer: false,
        lookupNote: {
          en: "Matched SKU-MTC-BOX4 · 8 boxes left · Oat +$0.75",
          kh: "ផ្ទៀងផ្ទាត់ SKU-MTC-BOX4 · សល់ ៨ ប្រអប់ · Oat +$0.75",
        },
        aiReply:
          "ចាសបង! ឈុត Uji Matcha & Pastry Box ថ្ងៃនេះនៅសល់ ៨ ប្រអប់ តម្លៃ $12.50 និងប្តូរ Oat Milk បន្ថែម $0.75។ បងយកស្ករប៉ុន្មានភាគរយដែរ?",
        buyerFollowUp:
          "50% sugar with Oat Milk bong, Norodom office lobby, 015 702 334.",
        buyerFollowUpIsKhmer: false,
        ownerDraft:
          "ចាសបង ខ្ញុំកំពុងឆុងថ្មីៗជូនបង ២០ នាទីទៀតអ្នកដឹកចេញដំណើរទៅនរោត្តមហើយណា!",
      },
      {
        id: "cf-2",
        channel: "telegram",
        buyerName: "Kosal Office",
        buyerHandle: "@kosal_team",
        initials: "KO",
        time: "1:58 PM",
        followUpTime: "1:59 PM",
        unread: false,
        preview: "កម្ម៉ង់ ៣ ប្រអប់សម្រាប់ប្រជុំម៉ោង ៣:៣០ ទាន់អត់បង?",
        buyerMessage: "កម្ម៉ង់ ៣ ប្រអប់សម្រាប់ប្រជុំម៉ោង ៣:៣០ ទាន់អត់បង?",
        buyerIsKhmer: true,
        lookupNote: {
          en: "3 of 8 boxes available · Prep time 25 mins",
          kh: "មានស្តុកគ្រប់ ៣ ប្រអប់ · រៀបចំ ២៥ នាទី",
        },
        aiReply:
          "ទាន់បង! ៣ ប្រអប់តម្លៃ $37.50 ដឹកដល់មុនម៉ោង ៣:៣០។ បងប្រាប់កម្រិតស្ករសម្រាប់កែវនីមួយៗមកណា។",
        buyerFollowUp:
          "២ ប្រអប់ស្ករ ៥០% និង ១ ប្រអប់ស្ករ ០% ផ្ញើមកផ្លូវ ៦៣ បឹងកេងកង១ 012 664 102។",
        buyerFollowUpIsKhmer: true,
        ownerDraft: "ចាសបង ខ្ញុំដាក់ស្លាកឈ្មោះកម្រិតស្ករលើគម្របកែវនីមួយៗជូនស្រាប់!",
      },
      {
        id: "cf-3",
        channel: "messenger",
        buyerName: "Sothy R.",
        buyerHandle: "@sothy_bkk",
        initials: "SR",
        time: "1:40 PM",
        followUpTime: "1:42 PM",
        unread: false,
        preview: "No sugar ban ot bong?",
        buyerMessage: "No sugar ban ot bong?",
        buyerIsKhmer: false,
        lookupNote: {
          en: "FAQ matched · 0% sugar available",
          kh: "ទាញពី FAQ · មានជម្រើសស្ករ 0%",
        },
        aiReply:
          "បានបង! អាចធ្វើស្ករ 0% រសជាតិ Matcha សុទ្ធឈ្ងុយឆ្ងាញ់តែម្តងបង។",
        buyerFollowUp: "Great, 1 box 0% sugar to St. 271 please, 093 220 845.",
        buyerFollowUpIsKhmer: false,
        ownerDraft: "ចាសបង ខ្ញុំកត់ស្ករ 0% ទុកជូនបងហើយណា។",
      },
      {
        id: "cf-4",
        channel: "tiktok",
        buyerName: "Nita P.",
        buyerHandle: "@nita.sweets",
        initials: "NP",
        time: "1:18 PM",
        followUpTime: "1:20 PM",
        unread: false,
        preview: "នំដុតក្នុងប្រអប់មានរសជាតិអីខ្លះបង?",
        buyerMessage: "នំដុតក្នុងប្រអប់មានរសជាតិអីខ្លះបង?",
        buyerIsKhmer: true,
        lookupNote: {
          en: "Menu matched · 4 freshly baked pastries daily",
          kh: "ទាញពីម៉ឺនុយ · នំដុតថ្មី ៤ រសជាតិប្រចាំថ្ងៃ",
        },
        aiReply:
          "ចាសបង មាន Matcha financier, houjicha cookie, yuzu tart និង butter scone ដុតថ្មីរាល់ព្រឹកបង។",
        buyerFollowUp: "យក ១ ប្រអប់ស្ករ ៥០% ដឹកទួលគោក 017 441 920 ណាបង។",
        buyerFollowUpIsKhmer: true,
        ownerDraft: "ចាសបង កំពុងរៀបចំប្រអប់ថ្មីជូនបងភ្លាម!",
      },
    ],
  },
  {
    id: "fashion",
    label: { en: "Fashion", kh: "សម្លៀកបំពាក់" },
    shopName: "Vibe Streetwear PP",
    shopInitials: "VS",
    ownerEmail: "vibe@vibestreetwear.kh",
    productImage: "/images/landing/streetwear-tee.png",
    productImageAlt: {
      en: "Oversized Heavy Cotton Tee in black from Vibe Streetwear PP",
      kh: "អាវយឺតខ្មៅ Oversized សាច់ក្រាស់របស់ Vibe Streetwear PP",
    },
    productTitle: {
      en: "Oversized Heavy Tee — Black",
      kh: "អាវយឺតខ្មៅ Oversized សាច់ក្រាស់",
    },
    sku: "SKU-TEE-BLK",
    priceUsd: "$19.00",
    priceKhr: "~77,900 ៛",
    stockSummary: {
      en: "14 pieces · M, L, XL",
      kh: "នៅសល់ ១៤ អាវ · M, L, XL",
    },
    options: ["Size M", "Size L", "Size XL"],
    faqRules: [
      {
        en: "260gsm combed cotton · Size exchange within 3 days with tag intact.",
        kh: "សាច់កប្បាសក្រាស់ 260gsm · អាចប្តូរទំហំក្នុង ៣ ថ្ងៃ ឱ្យតែនៅសល់ស្លាក។",
      },
      {
        en: "Phnom Penh same-day delivery $1.50 · COD or Bakong KHQR accepted.",
        kh: "ដឹកភ្នំពេញក្នុងថ្ងៃ $1.50 · ទទួលទាំង COD និង Bakong KHQR។",
      },
      {
        en: "Order 2 or more tees for free Phnom Penh courier delivery.",
        kh: "កម្ម៉ង់ចាប់ពី ២ អាវឡើងទៅ ដឹកជូនឥតគិតថ្លៃក្នុងភ្នំពេញ។",
      },
    ],
    voiceTranscript:
      "បង ខ្ញុំកម្ពស់ ១ម៉ែត្រ៧២ ទម្ងន់ ៦៨ គីឡូ ពាក់ Size L ល្មមអត់? បើល្មមយក ១ អាវណា។",
    voiceAiReply:
      "បាទបង! កម្ពស់ ១.៧២ម ទម្ងន់ ៦៨គីឡូ ពាក់ Size L ស្អាតបែប Oversized ល្មម។ តម្លៃ $19.00 នៅមានស្តុកស្រាប់ បងផ្ញើលេខទូរស័ព្ទ និងទីតាំងមកណា។",
    orders: [
      {
        id: "fs-ord-1",
        code: "#TK-4215",
        buyerName: "Sreyneath Ly",
        phone: "012 519 804",
        district: { en: "Sen Sok · St. 2004", kh: "សែនសុខ · ផ្លូវ ២០០៤" },
        qtySummary: {
          en: "1× Oversized Heavy Tee · Size L",
          kh: "១× អាវយឺតខ្មៅ Oversized · Size L",
        },
        totalUsd: "$20.50",
        totalKhr: "~84,050 ៛",
        paymentMethod: "khqr",
        courierNote: {
          en: "Same-day PP rider · Sen Sok",
          kh: "អ្នកដឹកភ្នំពេញក្នុងថ្ងៃ · សែនសុខ",
        },
        initialStage: "pending",
      },
      {
        id: "fs-ord-2",
        code: "#TK-4216",
        buyerName: "Vichea K.",
        phone: "097 821 550",
        district: { en: "Chroy Changvar", kh: "ជ្រោយចង្វារ" },
        qtySummary: {
          en: "1× Oversized Heavy Tee · Size XL",
          kh: "១× អាវយឺតខ្មៅ Oversized · Size XL",
        },
        totalUsd: "$20.50",
        totalKhr: "~84,050 ៛",
        paymentMethod: "cod",
        courierNote: {
          en: "J&T Express · Chroy Changvar",
          kh: "J&T Express · ជ្រោយចង្វារ",
        },
        initialStage: "packed",
      },
      {
        id: "fs-ord-3",
        code: "#TK-4214",
        buyerName: "Rithy M.",
        phone: "096 774 312",
        district: { en: "Toul Kork · St. 592", kh: "ទួលគោក · ផ្លូវ ៥៩២" },
        qtySummary: {
          en: "2× Oversized Heavy Tee · Size XL",
          kh: "២× អាវយឺតខ្មៅ Oversized · Size XL",
        },
        totalUsd: "$38.00",
        totalKhr: "~155,800 ៛",
        paymentMethod: "khqr",
        courierNote: {
          en: "Free PP courier · 2+ tees",
          kh: "ដឹកភ្នំពេញឥតគិតថ្លៃ · ចាប់ពី ២ អាវ",
        },
        initialStage: "handed_over",
      },
    ],
    leadCustomer: {
      name: "Sreyneath Ly",
      phone: "012 519 804",
      carrier: "Cellcard",
      district: { en: "Sen Sok · St. 2004", kh: "សែនសុខ · ផ្លូវ ២០០៤" },
      orders: 5,
      totalUsd: "$112.00",
    },
    threads: [
      {
        id: "fs-1",
        channel: "tiktok",
        buyerName: "Sreyneath Ly",
        buyerHandle: "@sreyneath_pp",
        initials: "SL",
        time: "2:11 PM",
        followUpTime: "2:12 PM",
        unread: true,
        preview: "បង អាវយឺតខ្មៅ oversized Size L មានស្តុកអត់?",
        buyerMessage: "បង អាវយឺតខ្មៅ oversized Size L មានស្តុកអត់?",
        buyerIsKhmer: true,
        lookupNote: {
          en: "Matched SKU-TEE-BLK · Size L · 6 pieces left",
          kh: "ផ្ទៀងផ្ទាត់ SKU-TEE-BLK · Size L នៅសល់ ៦ អាវ",
        },
        aiReply:
          "ចាសបង! អាវយឺតខ្មៅ Oversized ទំហំ L នៅមានស្តុក តម្លៃ $19.00 ប្រហែល 77,900 ៛ និងដឹកភ្នំពេញ $1.50។ បងចង់យក ១ អាវមែនទេ?",
        buyerFollowUp:
          "ចាស យក Size L ១ អាវ ផ្ញើមកផ្លូវ ២០០៤ សែនសុខ លេខ 012 519 804។",
        buyerFollowUpIsKhmer: true,
        ownerDraft:
          "ចាសបង ខ្ញុំពិនិត្យថ្នេរអាវរួចរាល់ ហើយវេចខ្ចប់ជូនបងឥឡូវនេះណា!",
      },
      {
        id: "fs-2",
        channel: "messenger",
        buyerName: "Rithy M.",
        buyerHandle: "@rithy_kh",
        initials: "RM",
        time: "1:54 PM",
        followUpTime: "1:56 PM",
        unread: false,
        preview: "Bong size XL mean ot? tlai ponman?",
        buyerMessage: "Bong size XL mean ot? tlai ponman?",
        buyerIsKhmer: false,
        lookupNote: {
          en: "Matched SKU-TEE-BLK · Size XL · 4 pieces left",
          kh: "ផ្ទៀងផ្ទាត់ SKU-TEE-BLK · Size XL នៅសល់ ៤ អាវ",
        },
        aiReply:
          "បាទបង Size XL នៅមានស្តុក ៤ អាវ តម្លៃ $19.00 សាច់កប្បាសក្រាស់ 260gsm។",
        buyerFollowUp: "Yok 2 shirts XL bong, Toul Kork St. 592, 096 774 312.",
        buyerFollowUpIsKhmer: false,
        ownerDraft: "បងយក ២ អាវដឹកហ្វ្រីក្នុងភ្នំពេញជូនណាបង!",
      },
      {
        id: "fs-3",
        channel: "instagram",
        buyerName: "Sovann C.",
        buyerHandle: "@sovann.fit",
        initials: "SC",
        time: "1:37 PM",
        followUpTime: "1:39 PM",
        unread: false,
        preview: "បើពាក់ធំពេកប្តូរទំហំបានអត់បង?",
        buyerMessage: "បើពាក់ធំពេកប្តូរទំហំបានអត់បង?",
        buyerIsKhmer: true,
        lookupNote: {
          en: "FAQ matched · 3-day size exchange",
          kh: "ទាញពី FAQ · ប្តូរទំហំក្នុង ៣ ថ្ងៃ",
        },
        aiReply:
          "បានបង! អាចប្តូរទំហំបានក្នុងរយៈពេល ៣ ថ្ងៃ ឱ្យតែនៅសល់ស្លាក និងមិនទាន់បោកគក់បង។",
        buyerFollowUp: "អូខេ យក Size M ១ អាវ ដឹកជ្រោយចង្វារ 097 821 550។",
        buyerFollowUpIsKhmer: true,
        ownerDraft: "បងប្រាប់កម្ពស់ និងទម្ងន់មក ខ្ញុំជួយរើសទំហំឱ្យត្រូវម៉ាច់តែម្តង!",
      },
      {
        id: "fs-4",
        channel: "telegram",
        buyerName: "Pisey K.",
        buyerHandle: "@pisey_style",
        initials: "PK",
        time: "1:15 PM",
        followUpTime: "1:17 PM",
        unread: false,
        preview: "មានពណ៌ផ្សេងក្រៅពីពណ៌ខ្មៅអត់បង?",
        buyerMessage: "មានពណ៌ផ្សេងក្រៅពីពណ៌ខ្មៅអត់បង?",
        buyerIsKhmer: true,
        lookupNote: {
          en: "Catalog checked · Black ready today · Restock Fri",
          kh: "ពិនិត្យស្តុក · ពណ៌ខ្មៅមានស្រាប់ថ្ងៃនេះ",
        },
        aiReply:
          "ចាសបង ថ្ងៃនេះមានពណ៌ខ្មៅស្រាប់ទាំង M, L, XL ហើយពណ៌ស និងប្រផេះចូលស្តុកថ្ងៃសុក្រនេះបង។",
        buyerFollowUp: "យកពណ៌ខ្មៅ Size M ១ អាវសិនបង ផ្ញើមកដូនពេញ 011 558 309។",
        buyerFollowUpIsKhmer: true,
        ownerDraft: "ចាសបង កត់ជូនហើយ ថ្ងៃសុក្រពណ៌ថ្មីមកដល់ខ្ញុំប្រាប់បងភ្លាម!",
      },
    ],
  },
  {
    id: "clinic",
    label: { en: "Clinics", kh: "គ្លីនិក" },
    shopName: "BKK Smile & Derma",
    shopInitials: "BS",
    ownerEmail: "frontdesk@bkksmile.kh",
    productImage: null,
    productImageAlt: {
      en: "BKK Smile & Derma appointment and treatment service card",
      kh: "ប័ណ្ណសេវាកម្ម និងការកក់ណាត់របស់ BKK Smile & Derma",
    },
    productTitle: {
      en: "Hydra Facial + Skin Check · 60 min",
      kh: "សេវា Hydra Facial និងពិនិត្យស្បែក · ៦០ នាទី",
    },
    sku: "SVC-HYD-60",
    priceUsd: "$35.00",
    priceKhr: "~143,500 ៛",
    stockSummary: { en: "3 slots open today", kh: "នៅសល់ ៣ ម៉ោងទំនេរថ្ងៃនេះ" },
    options: ["2:30 PM Slot", "4:00 PM Slot", "5:30 PM Slot"],
    faqRules: [
      {
        en: "Optional $10 KHQR deposit holds weekend appointments; balance paid at clinic.",
        kh: "អាចកក់ទុក $10 តាម KHQR សម្រាប់ចុងសប្តាហ៍ ហើយបង់នៅសល់ពេលមកដល់គ្លីនិក។",
      },
      {
        en: "Doctor consultation included before every treatment · Free parking at St. 306.",
        kh: "រួមបញ្ចូលការពិគ្រោះជាមួយគ្រូពេទ្យមុនធ្វើសេវា · មានកន្លែងចតឡានផ្លូវ ៣០៦។",
      },
      {
        en: "Zero-downtime treatment · Open 9:00 AM to 7:00 PM daily including weekends.",
        kh: "មិនក្រហម មិនបាច់សម្រាក · បើករៀងរាល់ថ្ងៃម៉ោង ៩:០០ ព្រឹកដល់ ៧:០០ ល្ងាច។",
      },
    ],
    voiceTranscript:
      "សួស្តីបង ថ្ងៃនេះម៉ោង ៤ រសៀលមានម៉ោងទំនេរធ្វើ Hydra Facial អត់? ហើយតម្លៃប៉ុន្មានដែរ?",
    voiceAiReply:
      "ជម្រាបសួរបង! ថ្ងៃនេះម៉ោង ៤:០០ រសៀលនៅទំនេរ ១ កៅអី សេវា Hydra Facial និងពិនិត្យស្បែក ៦០ នាទី តម្លៃ $35.00។ បងចង់កក់ឈ្មោះ និងលេខទូរស័ព្ទទុកឥឡូវទេ?",
    orders: [
      {
        id: "cl-ord-1",
        code: "#BK-2094",
        buyerName: "Kalyan Meas",
        phone: "017 390 214",
        district: { en: "BKK1 · St. 306", kh: "បឹងកេងកង១ · ផ្លូវ ៣០៦" },
        qtySummary: {
          en: "Hydra Facial · Today 4:00 PM Deposit",
          kh: "Hydra Facial · ថ្ងៃនេះ ៤:០០ រសៀល កក់ទុក",
        },
        totalUsd: "$10.00",
        totalKhr: "~41,000 ៛",
        paymentMethod: "khqr",
        courierNote: {
          en: "Room 01 · Dr. Sokha assigned",
          kh: "បន្ទប់ ០១ · អ្នកគ្រូពេទ្យសុខា",
        },
        initialStage: "pending",
      },
      {
        id: "cl-ord-2",
        code: "#BK-2095",
        buyerName: "Leakhena S.",
        phone: "093 744 218",
        district: { en: "BKK1 · Front Desk", kh: "បឹងកេងកង១ · តុទទួលភ្ញៀវ" },
        qtySummary: {
          en: "Hydra Facial + Skin Check · 2:30 PM",
          kh: "Hydra Facial និងពិនិត្យស្បែក · ២:៣០ រសៀល",
        },
        totalUsd: "$35.00",
        totalKhr: "~143,500 ៛",
        paymentMethod: "cod",
        courierNote: {
          en: "Pay at Front Desk · Room 02",
          kh: "បង់នៅតុទទួលភ្ញៀវ · បន្ទប់ ០២",
        },
        initialStage: "packed",
      },
      {
        id: "cl-ord-3",
        code: "#BK-2093",
        buyerName: "Sovannary P.",
        phone: "012 315 680",
        district: { en: "BKK1 · St. 306", kh: "បឹងកេងកង១ · ផ្លូវ ៣០៦" },
        qtySummary: {
          en: "Hydra Facial · Today 5:30 PM Deposit",
          kh: "Hydra Facial · ថ្ងៃនេះ ៥:៣០ រសៀល កក់ទុក",
        },
        totalUsd: "$10.00",
        totalKhr: "~41,000 ៛",
        paymentMethod: "khqr",
        courierNote: {
          en: "Confirmed slot · Free skin scan ready",
          kh: "បញ្ជាក់ម៉ោងរួច · រួមស្កេនស្បែកហ្វ្រី",
        },
        initialStage: "handed_over",
      },
    ],
    leadCustomer: {
      name: "Kalyan Meas",
      phone: "017 390 214",
      carrier: "Cellcard",
      district: { en: "BKK1 · St. 306", kh: "បឹងកេងកង១ · ផ្លូវ ៣០៦" },
      orders: 3,
      totalUsd: "$105.00",
    },
    threads: [
      {
        id: "cl-1",
        channel: "messenger",
        buyerName: "Kalyan Meas",
        buyerHandle: "@kalyan.m",
        initials: "KM",
        time: "2:15 PM",
        followUpTime: "2:16 PM",
        unread: true,
        preview: "Bong today 4pm mean slot Hydra Facial ot? tlai ponman?",
        buyerMessage: "Bong today 4pm mean slot Hydra Facial ot? tlai ponman?",
        buyerIsKhmer: false,
        lookupNote: {
          en: "Matched SVC-HYD-60 · 4:00 PM open · $35.00",
          kh: "ផ្ទៀងផ្ទាត់ SVC-HYD-60 · ម៉ោង ៤:០០ ទំនេរ · $35.00",
        },
        aiReply:
          "ជម្រាបសួរបង! ថ្ងៃនេះម៉ោង ៤:០០ រសៀលនៅទំនេរ សេវា Hydra Facial និងពិនិត្យស្បែក ៦០ នាទី តម្លៃ $35.00។ បងផ្ញើឈ្មោះ និងលេខទូរស័ព្ទមក ខ្ញុំកក់ទុកជូនភ្លាម។",
        buyerFollowUp:
          "Book 4:00 PM please, Kalyan Meas 017 390 214, paying $10 KHQR deposit.",
        buyerFollowUpIsKhmer: false,
        ownerDraft:
          "ជម្រាបសួរបង ខ្ញុំបានកក់ម៉ោង ៤:០០ រសៀលជាមួយអ្នកគ្រូពេទ្យសុខាទុកជូនបងរួចហើយណា!",
      },
      {
        id: "cl-2",
        channel: "telegram",
        buyerName: "Sovannary P.",
        buyerHandle: "@nary_pp",
        initials: "SP",
        time: "1:59 PM",
        followUpTime: "2:01 PM",
        unread: false,
        preview: "ធ្វើហើយមុខក្រហមអត់បង?",
        buyerMessage: "ធ្វើហើយមុខក្រហមអត់បង?",
        buyerIsKhmer: true,
        lookupNote: {
          en: "Service FAQ matched · Zero downtime treatment",
          kh: "ទាញពី FAQ គ្លីនិក · មិនក្រហម មិនបាច់សម្រាក",
        },
        aiReply:
          "ជម្រាបសួរបង សេវា Hydra Facial ទន់ភ្លន់ មិនក្រហមមុខ ហើយអាចផាត់មុខដើរលេងបានធម្មតាបង។",
        buyerFollowUp: "ចាស ខ្ញុំកក់ម៉ោង ៥:៣០ រសៀលថ្ងៃនេះ លេខ 012 315 680 ណា។",
        buyerFollowUpIsKhmer: true,
        ownerDraft: "បងមកដល់មុន ១០ នាទីដើម្បីស្កេនស្បែកហ្វ្រីផងណាបង!",
      },
      {
        id: "cl-3",
        channel: "instagram",
        buyerName: "Mony R.",
        buyerHandle: "@mony.daily",
        initials: "MR",
        time: "1:33 PM",
        followUpTime: "1:35 PM",
        unread: false,
        preview: "Weekend open until what time?",
        buyerMessage: "Weekend open until what time?",
        buyerIsKhmer: false,
        lookupNote: {
          en: "Clinic hours matched · 9:00 AM – 7:00 PM daily",
          kh: "ម៉ោងបើកគ្លីនិក · ៩:០០ ព្រឹក – ៧:០០ ល្ងាច",
        },
        aiReply:
          "ជម្រាបសួរបង ថ្ងៃសៅរ៍ និងអាទិត្យបើកពីម៉ោង ៩:០០ ព្រឹកដល់ ៧:០០ ល្ងាច។ បងចង់កក់ម៉ោងណាដែរ?",
        buyerFollowUp: "Saturday 11:00 AM works, Mony R. 096 812 405.",
        buyerFollowUpIsKhmer: false,
        ownerDraft: "ចាសបង ខ្ញុំរក្សាម៉ោង ១១ ព្រឹកថ្ងៃសៅរ៍ទុកជូនបង។",
      },
      {
        id: "cl-4",
        channel: "tiktok",
        buyerName: "Sreypov H.",
        buyerHandle: "@sreypov.kh",
        initials: "SH",
        time: "1:10 PM",
        followUpTime: "1:12 PM",
        unread: false,
        preview: "នៅជិតគ្លីនិកមានកន្លែងចតឡានអត់បង?",
        buyerMessage: "នៅជិតគ្លីនិកមានកន្លែងចតឡានអត់បង?",
        buyerIsKhmer: true,
        lookupNote: {
          en: "Clinic FAQ matched · Free parking on St. 306",
          kh: "ទាញពី FAQ · មានកន្លែងចតឡានផ្លូវ ៣០៦",
        },
        aiReply:
          "មានបង! មានកន្លែងចតឡានហ្វ្រីនៅមុខគ្លីនិកផ្លូវ ៣០៦ និងរួមពិគ្រោះជាមួយគ្រូពេទ្យមុនធ្វើសេវា។",
        buyerFollowUp: "ល្អណាស់បង កក់ម៉ោង ២:៣០ រសៀលថ្ងៃនេះ 093 744 218។",
        buyerFollowUpIsKhmer: true,
        ownerDraft: "ចាសបង កត់ម៉ោង ២:៣០ រសៀលជូនបងរួចរាល់ហើយ!",
      },
    ],
  },
];

const STATIC_CUSTOMERS: readonly StaticCustomerRow[] = [
  {
    id: "cust-2",
    name: "Channary Kim",
    phone: "093 612 409",
    carrier: "Smart",
    district: { en: "Toul Kork · St. 592", kh: "ទួលគោក · ផ្លូវ ៥៩២" },
    orders: 6,
    totalUsd: "$148.00",
  },
  {
    id: "cust-3",
    name: "Sovann Chea",
    phone: "097 821 550",
    carrier: "Metfone",
    district: { en: "Chroy Changvar", kh: "ជ្រោយចង្វារ" },
    orders: 2,
    totalUsd: "$44.50",
  },
  {
    id: "cust-4",
    name: "Raksa Nhem",
    phone: "011 904 287",
    carrier: "Cellcard",
    district: { en: "Sen Sok · Aeon 2", kh: "សែនសុខ · អ៊ីអន ២" },
    orders: 3,
    totalUsd: "$76.00",
  },
  {
    id: "cust-5",
    name: "Borey Sok",
    phone: "015 308 742",
    carrier: "Smart",
    district: { en: "Chamkar Mon · St. 432", kh: "ចំការមន · ផ្លូវ ៤៣២" },
    orders: 5,
    totalUsd: "$124.50",
  },
];

const WEEKLY_ANALYTICS: readonly {
  dayEn: string;
  dayKh: string;
  aiAssisted: number;
  ownerReplied: number;
}[] = [
  { dayEn: "Mon", dayKh: "ចន្ទ", aiAssisted: 34, ownerReplied: 11 },
  { dayEn: "Tue", dayKh: "អង្គារ", aiAssisted: 41, ownerReplied: 9 },
  { dayEn: "Wed", dayKh: "ពុធ", aiAssisted: 38, ownerReplied: 14 },
  { dayEn: "Thu", dayKh: "ព្រហ", aiAssisted: 49, ownerReplied: 12 },
  { dayEn: "Fri", dayKh: "សុក្រ", aiAssisted: 56, ownerReplied: 15 },
  { dayEn: "Sat", dayKh: "សៅរ៍", aiAssisted: 62, ownerReplied: 16 },
  { dayEn: "Sun", dayKh: "អាទិត្យ", aiAssisted: 52, ownerReplied: 13 },
];

const GUARDRAIL_CONFIGS: readonly GuardrailKeyConfig[] = [
  {
    id: "autoPriceStock",
    title: {
      en: "Auto-answer price & stock",
      kh: "ឆ្លើយតម្លៃ និងស្តុកដោយស្វ័យប្រវត្តិ",
    },
    description: {
      en: "Quotes only saved catalog prices, options, and current remaining stock.",
      kh: "ដកស្រង់តែតម្លៃ ជម្រើស និងចំនួនស្តុកពិតពីបញ្ជីទំនិញរបស់ហាងប៉ុណ្ណោះ។",
    },
    tag: { en: "Catalog grounded", kh: "ផ្អែកលើបញ្ជីពិត" },
  },
  {
    id: "pauseVip",
    title: {
      en: "Pause AI for VIP / discounts",
      kh: "ផ្អាក AI សម្រាប់ភ្ញៀវ VIP ឬសុំបញ្ចុះតម្លៃ",
    },
    description: {
      en: "Hands the thread to you or staff whenever a buyer asks for custom pricing.",
      kh: "ផ្ទេរសន្ទនាមកបង ឬបុគ្គលិកភ្លាម ពេលភ្ញៀវសុំតម្លៃពិសេស ឬបញ្ចុះតម្លៃ។",
    },
    tag: { en: "1-tap handover", kh: "ផ្ទេរមកមនុស្ស" },
  },
  {
    id: "ownerOnlyPayment",
    title: {
      en: "Owner-only bank & COD confirmation",
      kh: "មានតែម្ចាស់ហាងបញ្ជាក់លុយធនាគារ និង COD",
    },
    description: {
      en: "Payment slips never auto-settle orders — only the shop owner marks real receipts paid.",
      kh: "រូបវិក្កយបត្រមិនអាចបញ្ជាក់បង់លុយដោយស្វ័យប្រវត្តិទេ — មានតែម្ចាស់ហាងប៉ុណ្ណោះបញ្ជាក់។",
    },
    tag: { en: "Financial lock", kh: "សុវត្ថិភាពហិរញ្ញវត្ថុ" },
  },
  {
    id: "staffInboxPacking",
    title: {
      en: "Invite staff for inbox & packing",
      kh: "អញ្ជើញបុគ្គលិកមើលប្រអប់សារ និងវេចខ្ចប់",
    },
    description: {
      en: "Staff can answer chats, pause AI, and pack orders without touching bank or shop rules.",
      kh: "បុគ្គលិកអាចឆ្លើយឆាត ផ្អាក AI និងវេចខ្ចប់អីវ៉ាន់ ដោយមិនអាចកែច្បាប់ហាង ឬបញ្ជាក់លុយឡើយ។",
    },
    tag: { en: "Role-scoped", kh: "កំណត់សិទ្ធិច្បាស់" },
  },
];

const PERMISSION_MATRIX: readonly PermissionMatrixRow[] = [
  {
    id: "perm-inbox",
    label: {
      en: "Reply across all 4 chat channels",
      kh: "ឆ្លើយឆាតគ្រប់ ៤ កម្មវិធី",
    },
    owner: true,
    staff: true,
  },
  {
    id: "perm-pause",
    label: {
      en: "Pause or resume AI per buyer thread",
      kh: "ផ្អាក ឬបើក AI តាមសន្ទនានីមួយៗ",
    },
    owner: true,
    staff: true,
  },
  {
    id: "perm-pack",
    label: {
      en: "Pack orders & record rider handover",
      kh: "វេចខ្ចប់អីវ៉ាន់ និងកត់ត្រាការប្រគល់អ្នកដឹក",
    },
    owner: true,
    staff: true,
  },
  {
    id: "perm-bank",
    label: {
      en: "Confirm real KHQR & COD cash receipts",
      kh: "បញ្ជាក់លុយចូលធនាគារ KHQR និង COD",
    },
    owner: true,
    staff: false,
  },
  {
    id: "perm-rules",
    label: {
      en: "Edit catalog prices, FAQs & AI rules",
      kh: "កែតម្លៃទំនិញ FAQ និងច្បាប់ AI",
    },
    owner: true,
    staff: false,
  },
  {
    id: "perm-seats",
    label: {
      en: "Invite or suspend staff accounts",
      kh: "អញ្ជើញ ឬផ្អាកគណនីបុគ្គលិក",
    },
    owner: true,
    staff: false,
  },
];

// Deterministic 19x19 miniature QR pattern for the authentic Crimson KHQR card
const MINI_KHQR_MODULES: readonly (readonly [number, number])[] = [
  [8, 1], [10, 1], [8, 3], [9, 3], [11, 3], [8, 5], [10, 5],
  [1, 8], [3, 8], [5, 8], [13, 8], [15, 8], [17, 8],
  [2, 9], [4, 9], [14, 9], [16, 9],
  [1, 10], [5, 10], [13, 10], [17, 10],
  [8, 12], [10, 12], [12, 12], [15, 12], [17, 12],
  [9, 13], [11, 13], [14, 13], [16, 13],
  [8, 14], [10, 14], [13, 14], [15, 14], [17, 14],
  [9, 16], [12, 16], [14, 16], [17, 16],
  [8, 17], [11, 17], [13, 17], [16, 17],
];

const VOICE_BAR_HEIGHTS = [
  28, 54, 82, 46, 94, 68, 38, 86, 62, 96, 52, 74, 42, 88, 58, 32,
] as const;

interface ModuleMeta {
  index: ModuleIndex;
  code: string;
  shortLabel: LocalizedText;
  title: LocalizedText;
  subtitle: LocalizedText;
  takeaway: LocalizedText;
}

const MODULES: readonly [
  ModuleMeta,
  ModuleMeta,
  ModuleMeta,
  ModuleMeta,
  ModuleMeta,
] = [
  {
    index: 0,
    code: "01",
    shortLabel: { en: "Inbox", kh: "ប្រអប់សារ" },
    title: {
      en: "4-channel inbox with 1-tap takeover",
      kh: "ប្រអប់សារ ៤ កម្មវិធី ផ្អាក AI បានភ្លាមៗ",
    },
    subtitle: {
      en: "Every chat from Messenger, TikTok, Instagram, and Telegram lands here. Pause AI on any buyer thread in one tap.",
      kh: "គ្រប់សារពី Messenger, TikTok, Instagram និង Telegram ធ្លាក់ចូលទីនេះ។ ចុចម្តងដើម្បីផ្អាក AI ហើយឆ្លើយផ្ទាល់។",
    },
    takeaway: {
      en: "Every Messenger, TikTok, Instagram, and Telegram chat in one inbox — pause AI in one tap.",
      kh: "គ្រប់ឆាតពី Messenger, TikTok, Instagram និង Telegram ក្នុងប្រអប់សារតែមួយ — ផ្អាក AI បានភ្លាម។",
    },
  },
  {
    index: 1,
    code: "02",
    shortLabel: { en: "Catalog & Voice", kh: "បញ្ជី និងសំឡេង" },
    title: {
      en: "Snap 1 photo & understand Khmer voice notes",
      kh: "ថតរូប ១ សន្លឹក និងយល់សារសំឡេងខ្មែរ",
    },
    subtitle: {
      en: "Upload a product photo to structure catalog details, and let TokoAI transcribe spoken Khmer audio.",
      kh: "បង្ហោះរូបទំនិញដើម្បីរៀបចំបញ្ជីស្វ័យប្រវត្តិ និងអនុញ្ញាតឱ្យ TokoAI ស្តាប់សារសំឡេងខ្មែរបាន។",
    },
    takeaway: {
      en: "Turn one product photo into structured catalog rules and reply cleanly to spoken Khmer voice notes.",
      kh: "ប្រែរូបទំនិញ ១ សន្លឹកជាបញ្ជីទំនិញច្បាស់លាស់ និងឆ្លើយតបសារសំឡេងភាសាខ្មែរបានធម្មជាតិ។",
    },
  },
  {
    index: 2,
    code: "03",
    shortLabel: { en: "Orders & KHQR", kh: "អីវ៉ាន់ និង KHQR" },
    title: {
      en: "Orders, Bakong KHQR & COD ledger",
      kh: "បញ្ជីអីវ៉ាន់ Bakong KHQR និង COD",
    },
    subtitle: {
      en: "Track packing and handover clearly. You confirm every real bank transfer or COD collection yourself.",
      kh: "តាមដានការវេចខ្ចប់ និងការប្រគល់អីវ៉ាន់ច្បាស់លាស់។ ម្ចាស់ហាងបញ្ជាក់លុយធនាគារ និង COD ដោយផ្ទាល់។",
    },
    takeaway: {
      en: "Track every KHQR and COD order from packing to rider handover with owner-only receipt confirmation.",
      kh: "តាមដានអីវ៉ាន់ KHQR និង COD ពីវេចខ្ចប់ដល់ប្រគល់អ្នកដឹក ដោយមានតែម្ចាស់ហាងបញ្ជាក់ការទទួលប្រាក់។",
    },
  },
  {
    index: 3,
    code: "04",
    shortLabel: { en: "Customers & Analytics", kh: "អតិថិជន និងរបាយការណ៍" },
    title: {
      en: "Cambodian customer CRM & 7-day breakdown",
      kh: "បញ្ជីអតិថិជន និងរបាយការណ៍ ៧ ថ្ងៃ",
    },
    subtitle: {
      en: "Search buyers by phone, carrier, or Phnom Penh district alongside AI-assisted vs owner-replied volume.",
      kh: "ស្វែងរកភ្ញៀវតាមលេខទូរស័ព្ទ ប្រព័ន្ធទូរស័ព្ទ ឬខណ្ឌ រួមជាមួយតារាងការឆ្លើយតប ៧ ថ្ងៃ។",
    },
    takeaway: {
      en: "Look up repeat buyers by Smart, Cellcard, or Metfone number alongside clear 7-day chat breakdowns.",
      kh: "ស្វែងរកអតិថិជនតាមលេខ Smart, Cellcard ឬ Metfone រួមជាមួយរបាយការណ៍សន្ទនា ៧ ថ្ងៃច្បាស់លាស់។",
    },
  },
  {
    index: 4,
    code: "05",
    shortLabel: { en: "Guardrails", kh: "ច្បាប់គ្រប់គ្រង" },
    title: {
      en: "Owner guardrails & staff permissions",
      kh: "ច្បាប់ការពារម្ចាស់ហាង និងសិទ្ធិបុគ្គលិក",
    },
    subtitle: {
      en: "Decide what AI answers automatically and keep bank confirmation strictly in the owner’s hands.",
      kh: "កំណត់អ្វីដែល AI អាចឆ្លើយស្វ័យប្រវត្តិ ហើយរក្សាសិទ្ធិបញ្ជាក់ប្រាក់ទុកសម្រាប់ម្ចាស់ហាងតែម្នាក់។",
    },
    takeaway: {
      en: "Control what AI replies automatically and give staff inbox access without exposing bank confirmation.",
      kh: "កំណត់អ្វីដែល AI ឆ្លើយស្វ័យប្រវត្តិ និងផ្តល់សិទ្ធិឆាតជូនបុគ្គលិកដោយរក្សាសិទ្ធិធនាគារទុកសម្រាប់ម្ចាស់ហាង។",
    },
  },
];

const UI_COPY = {
  en: {
    sectionIndex: "02 / The Workspace",
    headlineLine1: "One sales agent.",
    headlineLine2Prefix: "One ",
    headlineLine2Accent: "complete workspace.",
    subtitle:
      "When a buyer chats on Facebook, TikTok, Instagram, or Telegram, every message, product, order, KHQR payment check, and customer record flows into one calm workspace.",
    industryPrompt: "Switch business type",
    sidebarGroupCommerce: "Commerce",
    sidebarGroupAssistant: "Assistant",
    sidebarNavInbox: "Inbox",
    sidebarNavOrders: "Orders & KHQR",
    sidebarNavCustomers: "Customers & Reports",
    sidebarNavProducts: "Catalog & Voice",
    sidebarNavSettings: "Guardrails",
    sidebarFooterNote: "Interactive preview · Real sending off",
    ownerRoleLabel: "Owner",
    staffRoleLabel: "Staff",
    // Footer navigation
    prevStep: "Prev",
    nextStep: "Next",
    skipToSandbox: "Skip to live sandbox",
    // Module 1
    inboxChannelsLabel: "All channels",
    aiActivePill: "AI replying",
    aiPausedPill: "AI paused · You’re replying",
    pauseAiBtn: "Pause AI",
    resumeAiBtn: "Resume AI",
    pausedBannerTitle: "1-tap human takeover active",
    pausedBannerDesc:
      "Automatic replies stopped immediately so you can answer this buyer directly.",
    sendOwnerReply: "Send preview reply",
    ownerReplySentTag: "Shop owner · Sent in preview",
    // Module 2
    snapBadge: "Snap 1 photo → Catalog ready",
    rescanBtn: "Scan photo",
    scannedBtn: "Extracted",
    fieldTitle: "Product / Service",
    fieldPrice: "Price",
    fieldStock: "Stock / Slots",
    fieldOptions: "Options",
    fieldFaq: "Store FAQ rules",
    voiceHeader: "Khmer voice note",
    voiceDuration: "0:07",
    voicePlay: "Play voice note",
    voicePause: "Playing...",
    voiceTranscriptLabel: "Spoken Khmer transcription",
    voiceReplyLabel: "TokoAI grounded reply",
    voiceGroundingNote: "Grounded in saved catalog · Zero invented prices",
    // Module 3
    stagePending: "Pending",
    stagePacked: "Packed",
    stageHandedOver: "Handed Over",
    advanceStageHint: "Click any stage to preview",
    orderQueueLabel: "Active shop orders",
    paymentKhqrTag: "KHQR",
    paymentCodTag: "COD",
    khqrWaiting: "Waiting for owner bank check",
    khqrConfirmed: "Bank receipt confirmed · preview",
    codWaiting: "Collected by rider · Waiting owner cash check",
    codConfirmed: "COD cash receipt confirmed · preview",
    khqrConfirmBtn: "Confirm bank receipt",
    codConfirmBtn: "Confirm COD receipt",
    khqrResetBtn: "Reset preview",
    khqrHonestNote:
      "Honest workflow: payment screenshots and rider handovers never auto-settle an order. Only the owner confirms real receipts.",
    // Module 4
    searchPlaceholder: "Search name, phone, Smart/Cellcard, or district...",
    colCustomer: "Customer",
    colCarrier: "Phone & Carrier",
    colDistrict: "Location",
    colOrders: "Orders",
    colTotal: "Total",
    noCustomerMatch: "No sample customer matches that filter.",
    crmFooterNote: "Auto-saved from Messenger, TikTok, Instagram & Telegram chats",
    chartTitle: "7-day conversations",
    legendAi: "AI-assisted",
    legendOwner: "Owner-replied",
    legendTotal: "Daily total",
    weeklyTotalLabel: "7-day total",
    // Module 5
    guardrailsTitle: "Automation guardrails",
    guardrailsActiveSuffix: "of 4 active",
    rolesTitle: "Owner vs Staff permissions",
    permActionCol: "Workspace action",
    policyFooterNote:
      "Changes apply immediately across all connected messaging channels.",
    roleBoundaryNote:
      "One shop per owner · Account roles verified on every sensitive action.",
    paymentLockWarning:
      "Preview note: keeping owner-only confirmation on protects your ledger from unverified slips.",
  },
  kh: {
    sectionIndex: "០២ / ប្រព័ន្ធគ្រប់គ្រងហាង",
    headlineLine1: "ជំនួយការលក់ AI តែមួយ",
    headlineLine2Prefix: "ប្រព័ន្ធគ្រប់គ្រង",
    headlineLine2Accent: "ពេញលេញ",
    subtitle:
      "ពេលភ្ញៀវឆាតមកតាម Facebook, TikTok, Instagram ឬ Telegram រាល់សារ បញ្ជីទំនិញ ការបញ្ជាទិញ ការពិនិត្យ KHQR និងព័ត៌មានអតិថិជនត្រូវបានរៀបចំក្នុងប្រព័ន្ធ TokoAI តែមួយ។",
    industryPrompt: "ប្តូរប្រភេទអាជីវកម្ម",
    sidebarGroupCommerce: "ការលក់ដូរ",
    sidebarGroupAssistant: "ជំនួយការ AI",
    sidebarNavInbox: "ប្រអប់សារ",
    sidebarNavOrders: "អីវ៉ាន់ និង KHQR",
    sidebarNavCustomers: "អតិថិជន និងរបាយការណ៍",
    sidebarNavProducts: "បញ្ជី និងសំឡេង",
    sidebarNavSettings: "ច្បាប់គ្រប់គ្រង",
    sidebarFooterNote: "គំរូសាកល្បង · មិនទាន់ផ្ញើពិត",
    ownerRoleLabel: "ម្ចាស់ហាង",
    staffRoleLabel: "បុគ្គលិក",
    // Footer navigation
    prevStep: "មុន",
    nextStep: "បន្ទាប់",
    skipToSandbox: "រំលងទៅសាកឆាតផ្ទាល់",
    // Module 1
    inboxChannelsLabel: "គ្រប់កម្មវិធី",
    aiActivePill: "AI កំពុងឆ្លើយ",
    aiPausedPill: "បានផ្អាក AI · បងឆ្លើយផ្ទាល់",
    pauseAiBtn: "ផ្អាក AI",
    resumeAiBtn: "បើក AI វិញ",
    pausedBannerTitle: "បានផ្អាក AI សម្រាប់សន្ទនានេះហើយ",
    pausedBannerDesc:
      "ការឆ្លើយស្វ័យប្រវត្តិឈប់ភ្លាមៗ ដើម្បីឱ្យបង ឬបុគ្គលិកឆ្លើយតបភ្ញៀវដោយផ្ទាល់។",
    sendOwnerReply: "ផ្ញើសារសាកល្បង",
    ownerReplySentTag: "ម្ចាស់ហាង · បានផ្ញើក្នុងគំរូ",
    // Module 2
    snapBadge: "ថតរូប ១ សន្លឹក → បញ្ជីទំនិញរួចរាល់",
    rescanBtn: "ស្កេនរូបទំនិញ",
    scannedBtn: "បានដកស្រង់រួច",
    fieldTitle: "ទំនិញ ឬសេវាកម្ម",
    fieldPrice: "តម្លៃ",
    fieldStock: "ស្តុក / ម៉ោងទំនេរ",
    fieldOptions: "ជម្រើស",
    fieldFaq: "ចម្លើយ FAQ របស់ហាង",
    voiceHeader: "សារសំឡេងភាសាខ្មែរ",
    voiceDuration: "0:07",
    voicePlay: "ចាក់ស្តាប់សំឡេង",
    voicePause: "កំពុងចាក់...",
    voiceTranscriptLabel: "បំប្លែងសារសំឡេងខ្មែរជាអក្សរ",
    voiceReplyLabel: "ចម្លើយខ្មែរធម្មជាតិពី TokoAI",
    voiceGroundingNote: "ផ្អែកលើបញ្ជីទំនិញពិត · មិនប្រឌិតតម្លៃឡើយ",
    // Module 3
    stagePending: "រង់ចាំពិនិត្យ",
    stagePacked: "វេចខ្ចប់រួច",
    stageHandedOver: "ប្រគល់អ្នកដឹក",
    advanceStageHint: "ចុចដំណាក់កាលដើម្បីសាកមើល",
    orderQueueLabel: "បញ្ជីអីវ៉ាន់សកម្មរបស់ហាង",
    paymentKhqrTag: "KHQR",
    paymentCodTag: "COD",
    khqrWaiting: "រង់ចាំម្ចាស់ហាងពិនិត្យធនាគារ",
    khqrConfirmed: "ម្ចាស់ហាងបានបញ្ជាក់លុយចូល · គំរូ",
    codWaiting: "អ្នកដឹកប្រមូលលុយ · រង់ចាំម្ចាស់ហាងបញ្ជាក់",
    codConfirmed: "ម្ចាស់ហាងបានបញ្ជាក់ទទួលប្រាក់ COD · គំរូ",
    khqrConfirmBtn: "បញ្ជាក់លុយចូលធនាគារ",
    codConfirmBtn: "បញ្ជាក់ទទួលប្រាក់ COD",
    khqrResetBtn: "កំណត់គំរូឡើងវិញ",
    khqrHonestNote:
      "ដំណើរការច្បាស់លាស់៖ រូបភាពវិក្កយបត្រ និងការប្រគល់អីវ៉ាន់មិនបញ្ជាក់បង់លុយស្វ័យប្រវត្តិទេ។ មានតែម្ចាស់ហាងបញ្ជាក់លុយពិត។",
    // Module 4
    searchPlaceholder: "ស្វែងរកឈ្មោះ លេខទូរស័ព្ទ Smart/Cellcard ឬខណ្ឌ...",
    colCustomer: "អតិថិជន",
    colCarrier: "លេខ និងប្រព័ន្ធ",
    colDistrict: "ទីតាំង",
    colOrders: "ចំនួនទិញ",
    colTotal: "សរុប",
    noCustomerMatch: "មិនមានអតិថិជនគំរូត្រូវនឹងពាក្យស្វែងរកទេ។",
    crmFooterNote:
      "រក្សាទុកស្វ័យប្រវត្តិពីឆាត Messenger, TikTok, Instagram និង Telegram",
    chartTitle: "សន្ទនា ៧ ថ្ងៃចុងក្រោយ",
    legendAi: "AI-assisted",
    legendOwner: "ម្ចាស់ហាងឆ្លើយផ្ទាល់",
    legendTotal: "សរុបក្នុងថ្ងៃ",
    weeklyTotalLabel: "សរុប ៧ ថ្ងៃ",
    // Module 5
    guardrailsTitle: "ច្បាប់គ្រប់គ្រងការឆ្លើយស្វ័យប្រវត្តិ",
    guardrailsActiveSuffix: "ក្នុង ៤ កំពុងបើក",
    rolesTitle: "សិទ្ធិម្ចាស់ហាង និងបុគ្គលិក",
    permActionCol: "សកម្មភាពក្នុងប្រព័ន្ធ",
    policyFooterNote:
      "ការកែប្រែមានប្រសិទ្ធភាពភ្លាមៗលើគ្រប់បណ្តាញសារដែលបានភ្ជាប់។",
    roleBoundaryNote:
      "ម្ចាស់ហាងម្នាក់ ហាងមួយ · ផ្ទៀងផ្ទាត់សិទ្ធិគ្រប់សកម្មភាពសំខាន់ៗ។",
    paymentLockWarning:
      "កំណត់ចំណាំ៖ ការបើកសិទ្ធិបញ្ជាក់លុយសម្រាប់តែម្ចាស់ហាង ជួយការពារបញ្ជីលុយពីវិក្កយបត្រមិនពិត។",
  },
} as const;

function clamp01(value: number): number {
  return value < 0 ? 0 : value > 1 ? 1 : value;
}

function wsDelay(ms: number): CSSProperties {
  return { "--ws-delay": `${ms}ms` } as CSSProperties;
}

function MiniKhqrCard({
  recipient,
  orderCode,
  amountUsd,
  amountKhr,
  confirmed,
  isCod,
  codLabel,
}: {
  recipient: string;
  orderCode: string;
  amountUsd: string;
  amountKhr: string;
  confirmed: boolean;
  isCod: boolean;
  codLabel: string;
}) {
  return (
    <div className="overflow-hidden rounded-xl border border-black/[0.08] bg-white">
      <div
        className={`flex items-center justify-between px-3.5 py-2 text-white ${
          isCod ? "bg-[#0D0D10]" : "bg-[#C81E3A]"
        }`}
      >
        <div className="flex items-center gap-1.5">
          {isCod ? (
            <Truck className="h-3.5 w-3.5 shrink-0 text-[#5EEAD4]" aria-hidden="true" />
          ) : (
            <QrCode className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
          )}
          <span className="text-[11px] font-bold tracking-[0.1em]">
            {isCod ? codLabel : "KHQR"}
          </span>
        </div>
        <span className="text-[10.5px] font-medium text-white/85 tabular-nums">
          {orderCode}
        </span>
      </div>

      <div className="flex items-center gap-3.5 p-3.5">
        <svg
          viewBox="0 0 19 19"
          role="img"
          aria-label={`Sample Bakong KHQR for ${orderCode}`}
          className="h-20 w-20 shrink-0 rounded-lg border border-black/[0.08] bg-white p-1.5"
        >
          <g shapeRendering="crispEdges">
            <rect x="0" y="0" width="6" height="6" fill="#0D0D10" />
            <rect x="1" y="1" width="4" height="4" fill="#FFFFFF" />
            <rect x="2" y="2" width="2" height="2" fill="#0D0D10" />

            <rect x="13" y="0" width="6" height="6" fill="#0D0D10" />
            <rect x="14" y="1" width="4" height="4" fill="#FFFFFF" />
            <rect x="15" y="2" width="2" height="2" fill="#0D0D10" />

            <rect x="0" y="13" width="6" height="6" fill="#0D0D10" />
            <rect x="1" y="14" width="4" height="4" fill="#FFFFFF" />
            <rect x="2" y="15" width="2" height="2" fill="#0D0D10" />

            {MINI_KHQR_MODULES.map(([x, y]) => (
              <rect
                key={`${x}-${y}`}
                x={x}
                y={y}
                width="1"
                height="1"
                fill="#0D0D10"
              />
            ))}
          </g>
          <rect x="7.4" y="7.4" width="4.2" height="4.2" rx="1" fill="#FFFFFF" />
          <rect x="8" y="8" width="3" height="3" rx="0.7" fill="#C81E3A" />
          <circle cx="9.5" cy="9.5" r="0.75" fill="#FFFFFF" />
        </svg>

        <div className="min-w-0 flex-1 space-y-1">
          <p className="truncate text-xs font-semibold text-[#0D0D10]">
            {recipient}
          </p>
          <div className="flex items-baseline gap-1.5">
            <span className="text-lg font-bold tracking-[-0.02em] text-[#0D0D10] tabular-nums">
              {amountUsd}
            </span>
            <span className="text-[11px] font-medium text-[#6E6E73] tabular-nums">
              {amountKhr}
            </span>
          </div>
          <p
            className={`text-[11px] font-medium ${
              confirmed ? "text-[#00695C]" : "text-[#6E6E73]"
            }`}
          >
            {isCod ? "KHQR fallback · Cash on delivery" : "EMVCo CRC-16"}
          </p>
        </div>
      </div>
    </div>
  );
}

export function KineticGalleryWall({ lang }: { lang: LandingLang }) {
  const reducedMotion = usePrefersReducedMotion();
  const isKh = lang === "kh";
  const copy = UI_COPY[lang];
  const khClass = isKh ? "font-khmer leading-relaxed tracking-normal" : "";
  const khHeadingClass = isKh
    ? "font-khmer leading-[1.35] tracking-normal"
    : "font-display tracking-[-0.035em] leading-[1.03]";

  const [activeIndustryId, setActiveIndustryId] =
    useState<IndustryId>("skincare");
  const [activeModule, setActiveModule] = useState<ModuleIndex>(0);
  const [transitionDir, setTransitionDir] = useState<1 | -1>(1);
  const [photoScanKey, setPhotoScanKey] = useState(0);

  // Module 1 (Inbox) state
  const [selectedThreadIndex, setSelectedThreadIndex] = useState(0);
  const [pausedByThreadId, setPausedByThreadId] = useState<
    Record<string, boolean>
  >({});
  const [sentOwnerReplyIds, setSentOwnerReplyIds] = useState<
    Record<string, boolean>
  >({});

  // Module 2 (Photo & Voice) state
  const [photoScanPulse, setPhotoScanPulse] = useState(false);
  const [isVoicePlaying, setIsVoicePlaying] = useState(false);
  const [voiceProgress, setVoiceProgress] = useState(0); // 0..16 bars
  const [voiceRevealed, setVoiceRevealed] = useState(false);

  // Module 3 (Orders & KHQR) state
  const [selectedOrderIndex, setSelectedOrderIndex] = useState(0);
  const [orderStageById, setOrderStageById] = useState<
    Record<string, OrderStage>
  >({});
  const [confirmedPaymentByOrderId, setConfirmedPaymentByOrderId] = useState<
    Record<string, boolean>
  >({});

  // Module 4 (CRM & Analytics) state
  const [customerQuery, setCustomerQuery] = useState("");
  const [selectedDayIndex, setSelectedDayIndex] = useState(5); // Saturday peak

  // Module 5 (Guardrails) state
  const [guardrails, setGuardrails] = useState({
    autoPriceStock: true,
    pauseVip: true,
    ownerOnlyPayment: true,
    staffInboxPacking: true,
  });

  // Scroll choreography & smooth sliding indicator refs (zero per-frame React re-renders)
  const runwayRef = useRef<HTMLDivElement | null>(null);
  const workspaceFrameRef = useRef<HTMLDivElement | null>(null);
  const progressBarRef = useRef<HTMLDivElement | null>(null);
  const activeModuleRef = useRef<ModuleIndex>(0);
  const manualOverrideScrollYRef = useRef<number | null>(null);

  const moduleTabListRef = useRef<HTMLDivElement | null>(null);
  const moduleTabRefs = useRef<(HTMLButtonElement | null)[]>([]);
  const moduleIndicatorRef = useRef<HTMLSpanElement | null>(null);

  const industryTabListRef = useRef<HTMLDivElement | null>(null);
  const industryTabRefs = useRef<Partial<Record<IndustryId, HTMLButtonElement | null>>>({});
  const industryIndicatorRef = useRef<HTMLSpanElement | null>(null);

  const sidebarNavRef = useRef<HTMLDivElement | null>(null);
  const sidebarItemRefs = useRef<Partial<Record<ModuleIndex, HTMLButtonElement | null>>>({});
  const sidebarPillRef = useRef<HTMLDivElement | null>(null);

  const industry = useMemo(
    () =>
      INDUSTRIES.find((item) => item.id === activeIndustryId) ?? INDUSTRIES[0],
    [activeIndustryId],
  );

  const activeThread =
    industry.threads[selectedThreadIndex] ?? industry.threads[0];
  const isThreadPaused = Boolean(pausedByThreadId[activeThread.id]);
  const hasSentOwnerReply = Boolean(sentOwnerReplyIds[activeThread.id]);

  const activeOrder =
    industry.orders[selectedOrderIndex] ?? industry.orders[0];
  const activeOrderStage =
    orderStageById[activeOrder.id] ?? activeOrder.initialStage;
  const isPaymentConfirmed = Boolean(
    confirmedPaymentByOrderId[activeOrder.id],
  );

  const handleSelectIndustry = useCallback((nextId: IndustryId) => {
    setActiveIndustryId(nextId);
    setSelectedThreadIndex(0);
    setSelectedOrderIndex(0);
    setIsVoicePlaying(false);
    setVoiceProgress(0);
  }, []);

  const handleSelectModule = useCallback((nextIndex: ModuleIndex) => {
    const dir: 1 | -1 = nextIndex >= activeModuleRef.current ? 1 : -1;
    setTransitionDir(dir);
    activeModuleRef.current = nextIndex;
    setActiveModule(nextIndex);
    if (typeof window !== "undefined") {
      manualOverrideScrollYRef.current = window.scrollY;
      if (progressBarRef.current) {
        progressBarRef.current.style.transform = `scaleX(${((nextIndex + 1) / 5).toFixed(4)})`;
      }
    }
  }, []);

  const handleStepModule = useCallback(
    (delta: -1 | 1) => {
      const next = Math.min(4, Math.max(0, activeModule + delta)) as ModuleIndex;
      if (next !== activeModule) {
        handleSelectModule(next);
      }
    },
    [activeModule, handleSelectModule],
  );

  // Measure and smoothly glide the top tab underline, industry underline, and sidebar obsidian pill
  useEffect(() => {
    const syncIndicators = () => {
      const modBtn = moduleTabRefs.current[activeModule];
      const modInd = moduleIndicatorRef.current;
      const modList = moduleTabListRef.current;
      if (modBtn && modInd && modList) {
        modInd.style.transform = `translate3d(${modBtn.offsetLeft}px, 0, 0)`;
        modInd.style.width = `${modBtn.offsetWidth}px`;
        modInd.style.opacity = "1";
        modList.dataset.indicatorReady = "true";
      }

      const indBtn = industryTabRefs.current[activeIndustryId];
      const indBar = industryIndicatorRef.current;
      const indList = industryTabListRef.current;
      if (indBtn && indBar && indList) {
        indBar.style.transform = `translate3d(${indBtn.offsetLeft}px, 0, 0)`;
        indBar.style.width = `${indBtn.offsetWidth}px`;
        indBar.style.opacity = "1";
        indList.dataset.indicatorReady = "true";
      }

      const sideBtn = sidebarItemRefs.current[activeModule];
      const sidePill = sidebarPillRef.current;
      const sideNav = sidebarNavRef.current;
      if (sideBtn && sidePill && sideNav && sideBtn.offsetHeight > 0) {
        const navRect = sideNav.getBoundingClientRect();
        const btnRect = sideBtn.getBoundingClientRect();
        const y = btnRect.top - navRect.top;
        sidePill.style.transform = `translate3d(0, ${y.toFixed(1)}px, 0)`;
        sidePill.style.height = `${btnRect.height.toFixed(1)}px`;
        sidePill.style.opacity = "1";
        sideNav.dataset.pillReady = "true";
      }
    };

    const rafId = window.requestAnimationFrame(syncIndicators);
    window.addEventListener("resize", syncIndicators, { passive: true });
    return () => {
      window.cancelAnimationFrame(rafId);
      window.removeEventListener("resize", syncIndicators);
    };
  }, [activeModule, activeIndustryId, lang]);

  // Desktop sticky scroll runway choreography (passive scroll + RAF, discrete state updates only)
  useEffect(() => {
    let rafId = 0;

    const evaluateRunway = () => {
      rafId = 0;
      const runway = runwayRef.current;
      if (!runway) return;

      // Only drive module transitions from scroll on desktop lg+
      if (window.innerWidth < 1024) {
        if (workspaceFrameRef.current) {
          workspaceFrameRef.current.style.transform = "";
        }
        return;
      }

      const rect = runway.getBoundingClientRect();
      const scrollable = Math.max(1, rect.height - window.innerHeight);
      const progress = clamp01(-rect.top / scrollable);

      // Subtle physical settle as the Workspace enters and exits the sticky runway
      if (workspaceFrameRef.current) {
        if (reducedMotion) {
          workspaceFrameRef.current.style.transform = "";
        } else {
          const enterRatio = clamp01(rect.top / (window.innerHeight * 0.65));
          const exitRatio = clamp01(
            (window.innerHeight - rect.bottom) / (window.innerHeight * 0.65),
          );
          const scale = 1 - enterRatio * 0.016 - exitRatio * 0.014;
          const shiftY = enterRatio * 14 - exitRatio * 10;
          workspaceFrameRef.current.style.transform =
            enterRatio > 0.001 || exitRatio > 0.001
              ? `translate3d(0, ${shiftY.toFixed(2)}px, 0) scale(${scale.toFixed(4)})`
              : "translate3d(0, 0, 0) scale(1)";
        }
      }

      // Honor manual tab/button clicks until the user intentionally scrolls > 65px
      if (manualOverrideScrollYRef.current !== null) {
        if (Math.abs(window.scrollY - manualOverrideScrollYRef.current) < 65) {
          return;
        }
        manualOverrideScrollYRef.current = null;
      }

      if (progressBarRef.current) {
        const fill = 0.12 + progress * 0.88;
        progressBarRef.current.style.transform = `scaleX(${fill.toFixed(4)})`;
      }

      // Only update when the runway is actually engaged in the viewport
      if (
        rect.top <= window.innerHeight * 0.35 &&
        rect.bottom >= window.innerHeight * 0.45
      ) {
        const nextIdx = Math.min(
          4,
          Math.max(0, Math.floor(progress * 5)),
        ) as ModuleIndex;
        if (nextIdx !== activeModuleRef.current) {
          const dir: 1 | -1 = nextIdx >= activeModuleRef.current ? 1 : -1;
          setTransitionDir(dir);
          activeModuleRef.current = nextIdx;
          setActiveModule(nextIdx);
        }
      }
    };

    const schedule = () => {
      if (!rafId) {
        rafId = window.requestAnimationFrame(evaluateRunway);
      }
    };

    evaluateRunway();
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule, { passive: true });

    return () => {
      if (rafId) {
        window.cancelAnimationFrame(rafId);
      }
      window.removeEventListener("scroll", schedule);
      window.removeEventListener("resize", schedule);
    };
  }, [reducedMotion]);

  // Voice note playback animation timer
  useEffect(() => {
    if (!isVoicePlaying) return;

    if (reducedMotion) {
      const doneTimer = window.setTimeout(() => {
        setVoiceProgress(VOICE_BAR_HEIGHTS.length);
        setVoiceRevealed(true);
        setIsVoicePlaying(false);
      }, 160);
      return () => window.clearTimeout(doneTimer);
    }

    const intervalId = window.setInterval(() => {
      setVoiceProgress((prev) => {
        if (prev >= VOICE_BAR_HEIGHTS.length) {
          setIsVoicePlaying(false);
          return VOICE_BAR_HEIGHTS.length;
        }
        return prev + 1;
      });
    }, 145);

    return () => window.clearInterval(intervalId);
  }, [isVoicePlaying, reducedMotion]);

  // Brief visual pulse when clicking "Scan photo"
  useEffect(() => {
    if (!photoScanPulse) return;
    const timer = window.setTimeout(() => setPhotoScanPulse(false), 700);
    return () => window.clearTimeout(timer);
  }, [photoScanPulse]);

  const handleToggleVoice = () => {
    if (isVoicePlaying) {
      setIsVoicePlaying(false);
      return;
    }
    setVoiceRevealed(true);
    setVoiceProgress(1);
    setIsVoicePlaying(true);
  };

  const customerRows = useMemo(() => {
    const allRows: StaticCustomerRow[] = [
      {
        id: `lead-${industry.id}`,
        name: industry.leadCustomer.name,
        phone: industry.leadCustomer.phone,
        carrier: industry.leadCustomer.carrier,
        district: industry.leadCustomer.district,
        orders: industry.leadCustomer.orders,
        totalUsd: industry.leadCustomer.totalUsd,
      },
      ...STATIC_CUSTOMERS,
    ];
    const q = customerQuery.trim().toLowerCase();
    if (!q) return allRows;
    return allRows.filter(
      (row) =>
        row.name.toLowerCase().includes(q) ||
        row.phone.toLowerCase().includes(q) ||
        row.carrier.toLowerCase().includes(q) ||
        row.district.en.toLowerCase().includes(q) ||
        row.district.kh.toLowerCase().includes(q),
    );
  }, [industry, customerQuery]);

  const weeklyTotals = useMemo(
    () =>
      WEEKLY_ANALYTICS.reduce(
        (acc, day) => ({
          ai: acc.ai + day.aiAssisted,
          owner: acc.owner + day.ownerReplied,
        }),
        { ai: 0, owner: 0 },
      ),
    [],
  );

  const activeGuardrailCount = Object.values(guardrails).filter(Boolean).length;
  const activeModuleMeta = MODULES[activeModule];
  const selectedDay = WEEKLY_ANALYTICS[selectedDayIndex] ?? WEEKLY_ANALYTICS[5];
  const maxWeeklyTotal = 80;

  const stageLabels: Record<OrderStage, string> = {
    pending: copy.stagePending,
    packed: copy.stagePacked,
    handed_over: copy.stageHandedOver,
  };

  const headerEnterClass =
    transitionDir >= 0 ? "ws-header-enter-fwd" : "ws-header-enter-bwd";

  const getPanelClass = (idx: ModuleIndex, desktopCols = "md:grid-cols-12 md:divide-y-0 md:divide-x") => {
    const isActive = activeModule === idx;
    const isPast = idx < activeModule;
    const mobileClass = isActive
      ? transitionDir >= 0
        ? "grid ws-mobile-enter-fwd"
        : "grid ws-mobile-enter-bwd"
      : "hidden";
    const desktopState = isActive
      ? "ws-panel-active lg:opacity-100 lg:translate-y-0 lg:scale-100 lg:z-10 lg:pointer-events-auto"
      : isPast
        ? "lg:opacity-0 lg:-translate-y-7 lg:scale-[0.985] lg:z-0 lg:pointer-events-none"
        : "lg:opacity-0 lg:translate-y-7 lg:scale-[0.985] lg:z-0 lg:pointer-events-none";
    return `${mobileClass} lg:grid lg:absolute lg:inset-0 flex-1 min-h-0 grid-cols-1 ${desktopCols} divide-y divide-black/[0.07] ws-panel-glide ${desktopState}`;
  };

  return (
    <section
      id="how-it-works"
      className="relative bg-[#0A0A0C] pt-4 sm:pt-7 lg:pt-10 scroll-mt-24"
    >
      {/* Subtle rim light bridging Obsidian into the rising white sheet */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-x-0 top-0 h-24 bg-[radial-gradient(60%_100%_at_50%_100%,rgba(255,255,255,0.07),transparent_72%)]"
      />

      {/* Rising Architectural Pure-White Sheet (overflow-x-clip preserves lg:sticky) */}
      <div className="relative overflow-x-clip rounded-t-[32px] sm:rounded-t-[44px] lg:rounded-t-[56px] bg-white text-[#0D0D10] shadow-[0_-24px_70px_-24px_rgba(0,0,0,0.48)] ring-1 ring-inset ring-black/[0.05]">
        {/* Editorial Header */}
        <div className="mx-auto max-w-[1440px] px-6 sm:px-10 lg:px-12 pt-20 sm:pt-28 pb-10 sm:pb-12">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-10 items-end">
            <div className="lg:col-span-7">
              <p
                className={`mb-4 text-xs font-medium text-[#6E6E73] ${
                  isKh
                    ? "font-khmer leading-relaxed tracking-normal"
                    : "font-display tracking-[0.04em] tabular-nums"
                }`}
              >
                {copy.sectionIndex}
              </p>

              <h2
                className={`text-[2.25rem] sm:text-[3.35rem] lg:text-[4.25rem] font-semibold text-[#0D0D10] ${khHeadingClass}`}
              >
                <span className="block">{copy.headlineLine1}</span>
                <span className="block">
                  {copy.headlineLine2Prefix}
                  <span className="text-[#00897B]">
                    {copy.headlineLine2Accent}
                  </span>
                </span>
              </h2>
            </div>

            <div className="lg:col-span-5 lg:pb-1.5">
              <p
                className={`text-[15px] sm:text-[16px] text-[#52525B] max-w-xl ${
                  isKh
                    ? "font-khmer leading-[1.85] tracking-normal"
                    : "leading-[1.65]"
                }`}
              >
                {copy.subtitle}
              </p>
            </div>
          </div>
        </div>

        {/* Full-Viewport Architectural Canvas Runway (Zero dead bottom void on 800px, 1080px, and 1440px) */}
        <div
          ref={runwayRef}
          className="relative border-t border-black/[0.06] bg-[#F7F8FA] lg:min-h-[290vh]"
        >
          <div className="max-w-[1440px] 2xl:max-w-[1520px] w-full mx-auto px-6 sm:px-10 lg:px-12 py-10 lg:py-0 lg:sticky lg:top-0 lg:h-screen lg:flex lg:flex-col lg:justify-center lg:gap-4 lg:pt-24 lg:pb-8">
            {/* Single-Row Top Control Strip: 5 Module Tabs (Left) + Quiet Industry Switcher (Right) */}
            <div className="shrink-0 flex flex-col lg:flex-row lg:items-end lg:justify-between gap-3 lg:gap-6 border-b border-black/[0.08]">
              <div
                role="tablist"
                aria-label="TokoAI workspace modules"
                className="overflow-x-auto no-scrollbar min-w-0"
              >
                <div
                  ref={moduleTabListRef}
                  className="relative inline-flex items-center gap-4 sm:gap-6"
                >
                  {MODULES.map((mod) => {
                    const isActive = mod.index === activeModule;
                    return (
                      <button
                        key={mod.code}
                        ref={(el) => {
                          moduleTabRefs.current[mod.index] = el;
                        }}
                        type="button"
                        role="tab"
                        aria-selected={isActive}
                        onClick={() => handleSelectModule(mod.index)}
                        className={`inline-flex shrink-0 items-center gap-1.5 border-b-2 pb-2.5 text-xs sm:text-[13px] transition-colors duration-200 -mb-px focus-visible:outline-none ${
                          isKh ? "font-khmer leading-relaxed tracking-normal" : ""
                        } ${
                          isActive
                            ? "ws-tab-static-active border-[#0D0D10] font-semibold text-[#0D0D10]"
                            : "border-transparent font-medium text-[#6E6E73] hover:text-[#0D0D10]"
                        }`}
                      >
                        <span
                          className={`text-[11px] tabular-nums transition-colors duration-200 ${
                            isActive ? "text-[#00897B]" : "text-[#86868B]"
                          }`}
                        >
                          {mod.code}
                        </span>
                        <span>{mod.shortLabel[lang]}</span>
                      </button>
                    );
                  })}
                  <span
                    ref={moduleIndicatorRef}
                    aria-hidden="true"
                    style={{ opacity: 0, width: 0 }}
                    className="pointer-events-none absolute bottom-0 left-0 h-[2px] bg-[#0D0D10] ws-indicator-glide"
                  />
                </div>
              </div>

              <div
                role="group"
                aria-label={copy.industryPrompt}
                className="overflow-x-auto no-scrollbar shrink-0 border-t border-black/[0.06] pt-2 lg:border-t-0 lg:pt-0"
              >
                <div
                  ref={industryTabListRef}
                  className="relative inline-flex items-center gap-4 sm:gap-5"
                >
                  {INDUSTRIES.map((item) => {
                    const selected = item.id === industry.id;
                    return (
                      <button
                        key={item.id}
                        ref={(el) => {
                          industryTabRefs.current[item.id] = el;
                        }}
                        type="button"
                        aria-pressed={selected}
                        onClick={() => handleSelectIndustry(item.id)}
                        className={`shrink-0 border-b-2 pb-2.5 text-xs transition-colors duration-200 -mb-px focus-visible:outline-none ${
                          isKh ? "font-khmer leading-relaxed tracking-normal" : ""
                        } ${
                          selected
                            ? "ws-tab-static-active border-[#00897B] font-semibold text-[#0D0D10]"
                            : "border-transparent font-medium text-[#71717A] hover:text-[#0D0D10]"
                        }`}
                      >
                        {item.label[lang]}
                      </button>
                    );
                  })}
                  <span
                    ref={industryIndicatorRef}
                    aria-hidden="true"
                    style={{ opacity: 0, width: 0 }}
                    className="pointer-events-none absolute bottom-0 left-0 h-[2px] bg-[#00897B] ws-indicator-glide"
                  />
                </div>
              </div>
            </div>

            {/* Proportional Full-Height 1px Workspace Frame (Zero fake browser chrome) */}
            <div
              ref={workspaceFrameRef}
              className="my-4 lg:my-0 lg:flex-1 lg:min-h-[540px] lg:max-h-[820px] flex flex-col overflow-hidden rounded-2xl border border-black/[0.08] bg-white shadow-[0_24px_64px_-32px_rgba(13,13,16,0.14)] will-change-transform"
            >
              <div className="grid flex-1 min-h-0 grid-cols-1 lg:grid-cols-[240px_minmax(0,1fr)]">
                {/* Left Sidebar — 5 Unique Items (1-to-1 with modules, gliding obsidian active pill) */}
                <aside
                  aria-label="TokoAI preview sidebar"
                  className="hidden lg:flex h-full flex-col justify-between border-r border-black/[0.07] bg-[#FAFAFB] p-4"
                >
                  <div ref={sidebarNavRef} className="relative space-y-6">
                    {/* Gliding Obsidian Active Pill */}
                    <div
                      ref={sidebarPillRef}
                      aria-hidden="true"
                      style={{ opacity: 0, height: 36 }}
                      className="pointer-events-none absolute left-0 right-0 top-0 z-0 rounded-lg bg-[#0D0D10] shadow-xs ws-pill-glide"
                    />

                    {/* Shop Header */}
                    <div className="relative z-10 flex items-center justify-between px-2 pt-0.5">
                      <TokoLogo size="sm" theme="light" />
                      <span className="text-[11px] font-medium text-[#86868B] truncate max-w-[100px]">
                        {industry.shopInitials}
                      </span>
                    </div>

                    {/* Group 1: Commerce */}
                    <div className="relative z-10 space-y-1">
                      <p
                        className={`px-2.5 pb-1.5 text-[11px] font-medium text-[#86868B] ${khClass}`}
                      >
                        {copy.sidebarGroupCommerce}
                      </p>
                      {(
                        [
                          {
                            idx: 0 as ModuleIndex,
                            label: copy.sidebarNavInbox,
                            icon: MessageSquare,
                            badge: String(industry.threads.length),
                          },
                          {
                            idx: 2 as ModuleIndex,
                            label: copy.sidebarNavOrders,
                            icon: ShoppingBag,
                            badge: String(industry.orders.length),
                          },
                          {
                            idx: 3 as ModuleIndex,
                            label: copy.sidebarNavCustomers,
                            icon: Users,
                            badge: null,
                          },
                        ] as const
                      ).map((item) => {
                        const Icon = item.icon;
                        const active = activeModule === item.idx;
                        return (
                          <button
                            key={item.label}
                            ref={(el) => {
                              sidebarItemRefs.current[item.idx] = el;
                            }}
                            type="button"
                            onClick={() => handleSelectModule(item.idx)}
                            className={`relative z-10 flex w-full min-h-9 items-center gap-2.5 rounded-lg px-2.5 text-[13px] transition-colors duration-200 ${khClass} ${
                              active
                                ? "ws-sidebar-static-active bg-[#0D0D10] font-semibold text-white"
                                : "text-[#3F3F46] hover:bg-black/[0.04] hover:text-[#0D0D10]"
                            }`}
                          >
                            <Icon
                              className={`h-4 w-4 shrink-0 transition-colors duration-200 ${
                                active ? "text-[#5EEAD4]" : "text-[#71717A]"
                              }`}
                              aria-hidden="true"
                            />
                            <span className="truncate">{item.label}</span>
                            {item.badge && (
                              <span
                                className={`ml-auto text-[11px] font-medium tabular-nums transition-colors duration-200 ${
                                  active ? "text-white/75" : "text-[#71717A]"
                                }`}
                              >
                                {item.badge}
                              </span>
                            )}
                          </button>
                        );
                      })}
                    </div>

                    {/* Group 2: Assistant */}
                    <div className="relative z-10 space-y-1">
                      <p
                        className={`px-2.5 pb-1.5 text-[11px] font-medium text-[#86868B] ${khClass}`}
                      >
                        {copy.sidebarGroupAssistant}
                      </p>
                      {(
                        [
                          {
                            idx: 1 as ModuleIndex,
                            label: copy.sidebarNavProducts,
                            icon: BookOpen,
                          },
                          {
                            idx: 4 as ModuleIndex,
                            label: copy.sidebarNavSettings,
                            icon: Settings,
                          },
                        ] as const
                      ).map((item) => {
                        const Icon = item.icon;
                        const active = activeModule === item.idx;
                        return (
                          <button
                            key={item.label}
                            ref={(el) => {
                              sidebarItemRefs.current[item.idx] = el;
                            }}
                            type="button"
                            onClick={() => handleSelectModule(item.idx)}
                            className={`relative z-10 flex w-full min-h-9 items-center gap-2.5 rounded-lg px-2.5 text-[13px] transition-colors duration-200 ${khClass} ${
                              active
                                ? "ws-sidebar-static-active bg-[#0D0D10] font-semibold text-white"
                                : "text-[#3F3F46] hover:bg-black/[0.04] hover:text-[#0D0D10]"
                            }`}
                          >
                            <Icon
                              className={`h-4 w-4 shrink-0 transition-colors duration-200 ${
                                active ? "text-[#5EEAD4]" : "text-[#71717A]"
                              }`}
                              aria-hidden="true"
                            />
                            <span className="truncate">{item.label}</span>
                          </button>
                        );
                      })}
                    </div>
                  </div>

                  {/* Sidebar Footer */}
                  <div className="mt-6 border-t border-black/[0.07] pt-3.5 px-1">
                    <p className={`text-[11px] text-[#86868B] ${khClass}`}>
                      {copy.sidebarFooterNote}
                    </p>
                    <div className="mt-2.5 flex items-center gap-2.5">
                      <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-[#0D0D10] text-[10px] font-semibold text-white">
                        {industry.shopInitials}
                      </span>
                      <div className="min-w-0">
                        <p className="truncate text-xs font-semibold text-[#0D0D10]">
                          {industry.shopName}
                        </p>
                        <p className="truncate text-[11px] text-[#6E6E73]">
                          {industry.ownerEmail}
                        </p>
                      </div>
                    </div>
                  </div>
                </aside>

                {/* Active Interactive SaaS Module Viewport */}
                <div className="flex flex-1 min-h-0 flex-col bg-white">
                  {/* Module Context Header (Directional glide on module switch) */}
                  <div className="shrink-0 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 border-b border-black/[0.07] px-5 sm:px-6 py-3.5 overflow-hidden">
                    <div
                      key={`header-${activeModule}-${lang}`}
                      className={`min-w-0 ${headerEnterClass}`}
                    >
                      <div className="flex items-center gap-2.5">
                        <span className="text-xs font-semibold text-[#00897B] tabular-nums">
                          {activeModuleMeta.code}
                        </span>
                        <h3
                          className={`text-[15px] sm:text-base font-semibold text-[#0D0D10] ${
                            isKh
                              ? "font-khmer leading-[1.35] tracking-normal"
                              : "tracking-[-0.018em]"
                          }`}
                        >
                          {activeModuleMeta.title[lang]}
                        </h3>
                      </div>
                      <p
                        className={`mt-0.5 text-xs sm:text-[13px] text-[#6E6E73] ${khClass}`}
                      >
                        {activeModuleMeta.subtitle[lang]}
                      </p>
                    </div>

                    {/* Contextual quick-action for Module 0: Live 1-Tap Pause AI Switch */}
                    {activeModule === 0 ? (
                      <button
                        type="button"
                        aria-pressed={isThreadPaused}
                        onClick={() =>
                          setPausedByThreadId((prev) => ({
                            ...prev,
                            [activeThread.id]: !prev[activeThread.id],
                          }))
                        }
                        className={`inline-flex shrink-0 min-h-9 items-center justify-center gap-1.5 rounded-lg border px-3.5 text-xs font-semibold transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#00897B] ${khClass} ${
                          isThreadPaused
                            ? "border-[#FCA5A5] bg-[#FEF2F2] text-[#B91C1C] hover:bg-[#FEE2E2]"
                            : "border-black/[0.12] bg-white text-[#0D0D10] hover:bg-[#F4F4F5]"
                        }`}
                      >
                        {isThreadPaused ? (
                          <Play
                            className="h-3.5 w-3.5 shrink-0"
                            aria-hidden="true"
                          />
                        ) : (
                          <Pause
                            className="h-3.5 w-3.5 shrink-0"
                            aria-hidden="true"
                          />
                        )}
                        <span>
                          {isThreadPaused ? copy.resumeAiBtn : copy.pauseAiBtn}
                        </span>
                      </button>
                    ) : (
                      <span
                        key={`shop-${activeModule}-${industry.id}`}
                        className={`hidden sm:inline-block shrink-0 text-xs font-medium text-[#6E6E73] ${headerEnterClass}`}
                      >
                        {industry.shopName}
                      </span>
                    )}
                  </div>

                  {/* Overlapping Directional 5-Module Stage (Smooth cross-glide on scroll & click) */}
                  <div className="relative flex-1 min-h-0 flex flex-col lg:overflow-hidden">
                  {/* MODULE 1: INBOX & 1-TAP TAKEOVER */}
                  <div
                    aria-hidden={activeModule !== 0}
                    inert={activeModule !== 0 ? true : undefined}
                    className={getPanelClass(0)}
                  >
                      {/* Left 5 cols: 4 Clean Unclipped Buyer Threads */}
                      <div className="md:col-span-5 flex flex-col min-h-0 bg-[#FAFAFB]">
                        <div className="shrink-0 flex items-center justify-between border-b border-black/[0.06] px-4 py-2.5">
                          <span
                            className={`text-xs font-medium text-[#52525B] ${khClass}`}
                          >
                            {copy.inboxChannelsLabel}
                          </span>
                          <span className="text-[11px] font-medium text-[#86868B] tabular-nums">
                            {industry.threads.length}
                          </span>
                        </div>

                        <div className="flex-1 min-h-0 flex flex-col divide-y divide-black/[0.06] overflow-y-auto">
                          {industry.threads.map((thread, idx) => {
                            const selected = idx === selectedThreadIndex;
                            const ch = CHANNEL_META[thread.channel];
                            const threadPaused = Boolean(
                              pausedByThreadId[thread.id],
                            );
                            return (
                              <button
                                key={thread.id}
                                type="button"
                                style={wsDelay(40 + idx * 45)}
                                onClick={() => setSelectedThreadIndex(idx)}
                                className={`ws-stagger flex-1 flex flex-col justify-center w-full px-4 py-3 text-left transition-colors ${
                                  selected
                                    ? "bg-white shadow-[inset_2px_0_0_#0D0D10]"
                                    : "bg-transparent hover:bg-white/75"
                                }`}
                              >
                                <div className="flex items-center justify-between gap-2">
                                  <div className="flex items-center gap-2.5 min-w-0">
                                    <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-[#0D0D10] text-[10px] font-semibold text-white">
                                      {thread.initials}
                                    </span>
                                    <div className="min-w-0">
                                      <p className="truncate text-xs font-semibold text-[#0D0D10]">
                                        {thread.buyerName}
                                      </p>
                                      <p className="truncate text-[11px] text-[#6E6E73]">
                                        {thread.buyerHandle}
                                      </p>
                                    </div>
                                  </div>
                                  <div className="flex flex-col items-end gap-0.5 shrink-0">
                                    <span className="text-[10.5px] text-[#86868B] tabular-nums">
                                      {thread.time}
                                    </span>
                                    <span className="text-[10.5px] font-medium text-[#52525B]">
                                      {ch.label}
                                    </span>
                                  </div>
                                </div>
                                <p
                                  className={`mt-1.5 truncate text-xs text-[#52525B] ${
                                    thread.buyerIsKhmer
                                      ? "font-khmer leading-relaxed tracking-normal"
                                      : ""
                                  }`}
                                >
                                  {thread.preview}
                                </p>
                                {threadPaused && (
                                  <span
                                    className={`mt-1 inline-flex items-center gap-1 text-[10.5px] font-semibold text-[#B91C1C] ${khClass}`}
                                  >
                                    <Pause
                                      className="h-3 w-3"
                                      aria-hidden="true"
                                    />
                                    {copy.aiPausedPill}
                                  </span>
                                )}
                              </button>
                            );
                          })}
                        </div>
                      </div>

                      {/* Right 7 cols: Active 3-Turn Buyer Thread + Bottom Composer */}
                      <div className="md:col-span-7 flex flex-col min-h-0 p-5 sm:p-6">
                        {/* Thread Status Strip */}
                        <div className="shrink-0 flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-black/[0.07]">
                          <div className="flex items-center gap-2 min-w-0 text-xs">
                            <span className="font-semibold text-[#0D0D10]">
                              {activeThread.buyerName}
                            </span>
                            <span className="text-[#86868B]">
                              {activeThread.buyerHandle}
                            </span>
                            <span className="text-[#86868B]">·</span>
                            <span className="font-medium text-[#52525B]">
                              {CHANNEL_META[activeThread.channel].label}
                            </span>
                          </div>

                          <span
                            className={`text-xs font-medium ${khClass} ${
                              isThreadPaused
                                ? "text-[#B91C1C]"
                                : "text-[#00695C]"
                            }`}
                          >
                            {isThreadPaused
                              ? copy.aiPausedPill
                              : copy.aiActivePill}
                          </span>
                        </div>

                        {/* 3-Turn Conversation Stream */}
                        <div
                          key={activeThread.id}
                          className="flex-1 min-h-0 overflow-y-auto py-4 space-y-3.5"
                        >
                          {/* Turn 1: Buyer Question */}
                          <div
                            style={wsDelay(40)}
                            className="ws-thread-turn flex flex-col items-end"
                          >
                            <div
                              className={`max-w-[88%] rounded-2xl rounded-br-sm bg-[#F4F4F5] px-4 py-2.5 text-[13.5px] text-[#0D0D10] ${
                                activeThread.buyerIsKhmer
                                  ? "font-khmer leading-relaxed tracking-normal"
                                  : "leading-relaxed"
                              }`}
                            >
                              {activeThread.buyerMessage}
                            </div>
                            <span className="mt-1 text-[10.5px] text-[#86868B] tabular-nums">
                              {activeThread.time}
                            </span>
                          </div>

                          {/* Quiet Inline Catalog Lookup Note */}
                          <div
                            style={wsDelay(110)}
                            className="ws-thread-turn flex items-center gap-2 border-l-2 border-[#00897B] pl-3 py-0.5 text-xs text-[#52525B]"
                          >
                            <Sparkles
                              className="h-3.5 w-3.5 shrink-0 text-[#00897B]"
                              aria-hidden="true"
                            />
                            <span className={khClass}>
                              {activeThread.lookupNote[lang]}
                            </span>
                          </div>

                          {/* Turn 2: TokoAI Khmer Reply */}
                          <div
                            style={wsDelay(180)}
                            className={`ws-thread-turn flex flex-col items-start transition-opacity ${
                              isThreadPaused ? "opacity-55" : "opacity-100"
                            }`}
                          >
                            <span className="mb-1 text-[11px] font-medium text-[#6E6E73]">
                              TokoAI
                            </span>
                            <div className="max-w-[92%] rounded-2xl rounded-bl-sm bg-[#0D0D10] px-4 py-2.5 text-[13.5px] text-white font-khmer leading-relaxed tracking-normal">
                              {activeThread.aiReply}
                            </div>
                          </div>

                          {/* Turn 3: Buyer Follow-Up Confirming Qty & Location */}
                          <div
                            style={wsDelay(250)}
                            className="ws-thread-turn flex flex-col items-end"
                          >
                            <div
                              className={`max-w-[88%] rounded-2xl rounded-br-sm bg-[#F4F4F5] px-4 py-2.5 text-[13.5px] text-[#0D0D10] ${
                                activeThread.buyerFollowUpIsKhmer
                                  ? "font-khmer leading-relaxed tracking-normal"
                                  : "leading-relaxed"
                              }`}
                            >
                              {activeThread.buyerFollowUp}
                            </div>
                            <span className="mt-1 text-[10.5px] text-[#86868B] tabular-nums">
                              {activeThread.followUpTime}
                            </span>
                          </div>

                          {/* 1-Tap Takeover Banner */}
                          {isThreadPaused && (
                            <div
                              role="status"
                              className="border-l-2 border-[#DC2626] bg-[#FEF2F2]/70 px-3.5 py-2.5"
                            >
                              <p
                                className={`text-xs font-semibold text-[#991B1B] ${khClass}`}
                              >
                                {copy.pausedBannerTitle}
                              </p>
                              <p
                                className={`mt-0.5 text-xs text-[#B91C1C]/90 ${khClass}`}
                              >
                                {copy.pausedBannerDesc}
                              </p>
                            </div>
                          )}

                          {hasSentOwnerReply && (
                            <div className="flex flex-col items-start">
                              <span
                                className={`mb-1 text-[11px] font-semibold text-[#00897B] ${khClass}`}
                              >
                                {copy.ownerReplySentTag}
                              </span>
                              <div className="max-w-[92%] rounded-2xl rounded-bl-sm border border-[#00897B]/25 bg-[#F0FDFA] px-4 py-2.5 text-[13.5px] text-[#0D0D10] font-khmer leading-relaxed tracking-normal">
                                {activeThread.ownerDraft}
                              </div>
                            </div>
                          )}
                        </div>

                        {/* Interactive Takeover Composer Pinned Cleanly at Bottom */}
                        <div className="mt-auto shrink-0 pt-3">
                          <div className="flex items-center justify-between gap-2 rounded-xl border border-black/[0.08] bg-[#FAFAFB] p-2">
                            <p className="truncate px-2 text-xs text-[#52525B] font-khmer leading-relaxed tracking-normal">
                              {activeThread.ownerDraft}
                            </p>
                            <button
                              type="button"
                              onClick={() => {
                                setPausedByThreadId((prev) => ({
                                  ...prev,
                                  [activeThread.id]: true,
                                }));
                                setSentOwnerReplyIds((prev) => ({
                                  ...prev,
                                  [activeThread.id]: true,
                                }));
                              }}
                              className={`inline-flex shrink-0 min-h-9 items-center gap-1.5 rounded-lg bg-[#0D0D10] px-3.5 text-xs font-medium text-white hover:bg-[#27272A] transition-colors ${khClass}`}
                            >
                              <SendHorizontal
                                className="h-3.5 w-3.5 shrink-0"
                                aria-hidden="true"
                              />
                              <span>{copy.sendOwnerReply}</span>
                            </button>
                          </div>
                        </div>
                      </div>
                  </div>

                  {/* MODULE 2: CATALOG & KHMER VOICE NOTES */}
                  <div
                    aria-hidden={activeModule !== 1}
                    inert={activeModule !== 1 ? true : undefined}
                    className={getPanelClass(1)}
                  >
                      {/* Left 7 cols: Photo + Extracted Product Fields + Options + Store FAQ Rules */}
                      <div className="md:col-span-7 flex flex-col justify-between p-5 sm:p-6 gap-5 overflow-y-auto">
                        <div className="space-y-5">
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <span
                              className={`inline-flex items-center gap-1.5 text-xs font-semibold text-[#00695C] ${khClass}`}
                            >
                              <ScanLine
                                className="h-3.5 w-3.5 shrink-0"
                                aria-hidden="true"
                              />
                              {copy.snapBadge}
                            </span>
                            <button
                              type="button"
                              onClick={() => {
                                setPhotoScanPulse(true);
                                setPhotoScanKey((k) => k + 1);
                              }}
                              className={`inline-flex min-h-8 items-center gap-1.5 rounded-lg border border-black/[0.10] bg-white px-3 text-xs font-medium text-[#0D0D10] hover:bg-[#F4F4F5] transition-colors ${khClass}`}
                            >
                              <Sparkles
                                className="h-3.5 w-3.5 text-[#00897B]"
                                aria-hidden="true"
                              />
                              <span>
                                {photoScanPulse
                                  ? copy.scannedBtn
                                  : copy.rescanBtn}
                              </span>
                            </button>
                          </div>

                          <div className="grid grid-cols-1 sm:grid-cols-[164px_minmax(0,1fr)] gap-5 items-start">
                            {/* Real Product Photo or Clean Clinic Service Emblem + Live Scan Beam */}
                            <div
                              style={wsDelay(60)}
                              className={`ws-card-lift relative aspect-square w-full sm:w-[164px] overflow-hidden rounded-xl border transition-all duration-300 ${
                                photoScanPulse
                                  ? "border-[#00897B] ring-4 ring-[#5EEAD4]/35"
                                  : "border-black/[0.08]"
                              } bg-[#F4F4F5]`}
                            >
                              {industry.productImage ? (
                                <Image
                                  src={industry.productImage}
                                  alt={industry.productImageAlt[lang]}
                                  fill
                                  sizes="170px"
                                  unoptimized
                                  className="object-cover"
                                />
                              ) : (
                                <div className="flex h-full w-full flex-col items-center justify-center gap-2 bg-[#F4F4F5] p-4 text-center">
                                  <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-[#0D0D10] text-white">
                                    <Stethoscope
                                      className="h-5 w-5"
                                      aria-hidden="true"
                                    />
                                  </span>
                                  <span className="text-[11px] font-semibold text-[#52525B]">
                                    {industry.sku}
                                  </span>
                                </div>
                              )}
                              {/* Subtle Bakong Jade Scan Beam */}
                              <div
                                key={`scan-${photoScanKey}`}
                                aria-hidden="true"
                                className={`pointer-events-none absolute inset-x-0 top-0 h-10 bg-gradient-to-b from-transparent via-[#00897B]/30 to-transparent border-b border-[#00897B]/60 opacity-0 ${
                                  photoScanPulse ? "ws-scan-beam-now" : "ws-scan-beam"
                                }`}
                              />
                              <span className="absolute bottom-2 left-2 rounded-md bg-[#0D0D10]/85 px-1.5 py-0.5 text-[10px] font-medium text-white backdrop-blur-sm">
                                {industry.sku}
                              </span>
                            </div>

                            {/* Flat Hairline Structured Catalog Fields */}
                            <dl className="divide-y divide-black/[0.06] border-y border-black/[0.06]">
                              <div style={wsDelay(90)} className="ws-stagger py-2.5">
                                <dt
                                  className={`text-[11px] font-medium text-[#86868B] ${khClass}`}
                                >
                                  {copy.fieldTitle}
                                </dt>
                                <dd
                                  className={`mt-0.5 text-sm font-semibold text-[#0D0D10] ${khClass}`}
                                >
                                  {industry.productTitle[lang]}
                                </dd>
                              </div>

                              <div
                                style={wsDelay(145)}
                                className="ws-stagger grid grid-cols-2 gap-4 py-2.5"
                              >
                                <div>
                                  <dt
                                    className={`text-[11px] font-medium text-[#86868B] ${khClass}`}
                                  >
                                    {copy.fieldPrice}
                                  </dt>
                                  <dd className="mt-0.5 text-sm font-bold text-[#0D0D10] tabular-nums">
                                    {industry.priceUsd}{" "}
                                    <span className="text-[11px] font-normal text-[#6E6E73]">
                                      {industry.priceKhr}
                                    </span>
                                  </dd>
                                </div>
                                <div>
                                  <dt
                                    className={`text-[11px] font-medium text-[#86868B] ${khClass}`}
                                  >
                                    {copy.fieldStock}
                                  </dt>
                                  <dd
                                    className={`mt-0.5 text-xs font-semibold text-[#00695C] ${khClass}`}
                                  >
                                    {industry.stockSummary[lang]}
                                  </dd>
                                </div>
                              </div>

                              <div style={wsDelay(200)} className="ws-stagger py-2.5">
                                <dt
                                  className={`text-[11px] font-medium text-[#86868B] ${khClass}`}
                                >
                                  {copy.fieldOptions}
                                </dt>
                                <dd className="mt-1 text-xs font-medium text-[#27272A]">
                                  {industry.options.join(" · ")}
                                </dd>
                              </div>
                            </dl>
                          </div>
                        </div>

                        {/* Store FAQ Rules */}
                        <div className="border-t border-black/[0.07] pt-4 space-y-2.5">
                          <p
                            className={`text-xs font-semibold text-[#0D0D10] ${khClass}`}
                          >
                            {copy.fieldFaq}
                          </p>
                          <ul className="space-y-2">
                            {industry.faqRules.map((rule, rIdx) => (
                              <li
                                key={rule.en}
                                style={wsDelay(220 + rIdx * 45)}
                                className={`ws-stagger flex items-start gap-2 text-xs text-[#52525B] ${khClass}`}
                              >
                                <Check
                                  className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#00897B]"
                                  aria-hidden="true"
                                />
                                <span>{rule[lang]}</span>
                              </li>
                            ))}
                          </ul>
                        </div>
                      </div>

                      {/* Right 5 cols: Interactive Khmer Voice Note Player + Transcription + Grounded Reply */}
                      <div className="md:col-span-5 bg-[#FAFAFB] p-5 sm:p-6 flex flex-col justify-between gap-4 overflow-y-auto">
                        <div className="space-y-4">
                          <div className="flex items-center justify-between">
                            <span
                              className={`inline-flex items-center gap-1.5 text-xs font-semibold text-[#0D0D10] ${khClass}`}
                            >
                              <Mic
                                className="h-3.5 w-3.5 text-[#00897B]"
                                aria-hidden="true"
                              />
                              {copy.voiceHeader}
                            </span>
                            <span className="text-[11px] font-medium text-[#6E6E73] tabular-nums">
                              {copy.voiceDuration}
                            </span>
                          </div>

                          {/* Waveform Player */}
                          <div
                            style={wsDelay(90)}
                            className="ws-card-lift rounded-xl border border-black/[0.08] bg-white p-3.5"
                          >
                            <div className="flex items-center gap-3">
                              <button
                                type="button"
                                onClick={handleToggleVoice}
                                aria-label={
                                  isVoicePlaying
                                    ? copy.voicePause
                                    : copy.voicePlay
                                }
                                className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-[#0D0D10] text-white hover:bg-[#27272A] transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#00897B]"
                              >
                                {isVoicePlaying ? (
                                  <Pause
                                    className="h-4 w-4"
                                    aria-hidden="true"
                                  />
                                ) : (
                                  <Play
                                    className="h-4 w-4 translate-x-0.5"
                                    aria-hidden="true"
                                  />
                                )}
                              </button>

                              <div
                                aria-hidden="true"
                                className="flex h-9 flex-1 items-center gap-[3px]"
                              >
                                {VOICE_BAR_HEIGHTS.map((heightPct, idx) => {
                                  const lit = idx < voiceProgress;
                                  const activePulse =
                                    isVoicePlaying &&
                                    !reducedMotion &&
                                    idx === voiceProgress - 1;
                                  return (
                                    <span
                                      key={idx}
                                      style={{
                                        height: `${activePulse ? Math.min(100, heightPct + 14) : heightPct}%`,
                                      }}
                                      className={`flex-1 rounded-full transition-all duration-150 ${
                                        lit
                                          ? "bg-[#00897B]"
                                          : "bg-black/[0.12]"
                                      }`}
                                    />
                                  );
                                })}
                              </div>
                            </div>

                            <button
                              type="button"
                              onClick={handleToggleVoice}
                              className={`mt-3 flex w-full items-center justify-between border-t border-black/[0.06] pt-2.5 text-xs font-medium text-[#0D0D10] hover:text-[#00897B] transition-colors ${khClass}`}
                            >
                              <span className="inline-flex items-center gap-1.5">
                                <Volume2
                                  className="h-3.5 w-3.5 text-[#00897B]"
                                  aria-hidden="true"
                                />
                                {isVoicePlaying
                                  ? copy.voicePause
                                  : copy.voicePlay}
                              </span>
                              <span className="text-[11px] text-[#6E6E73] tabular-nums">
                                {copy.voiceDuration}
                              </span>
                            </button>
                          </div>

                          {/* Spoken Khmer Transcription & AI Reply */}
                          <div
                            className={`space-y-3.5 transition-opacity duration-300 ${
                              voiceRevealed ? "opacity-100" : "opacity-85"
                            }`}
                          >
                            <div
                              style={wsDelay(170)}
                              className="ws-stagger border-l-2 border-black/15 pl-3"
                            >
                              <p
                                className={`text-[11px] font-medium text-[#6E6E73] ${khClass}`}
                              >
                                {copy.voiceTranscriptLabel}
                              </p>
                              <p className="mt-1 text-[13px] text-[#0D0D10] font-khmer leading-relaxed tracking-normal">
                                “{industry.voiceTranscript}”
                              </p>
                            </div>

                            <div
                              style={wsDelay(240)}
                              className="ws-stagger rounded-xl bg-[#0D0D10] p-4 text-white"
                            >
                              <p
                                className={`text-[11px] font-medium text-[#5EEAD4] ${khClass}`}
                              >
                                {copy.voiceReplyLabel}
                              </p>
                              <p className="mt-1.5 text-[13px] text-white/95 font-khmer leading-relaxed tracking-normal">
                                {industry.voiceAiReply}
                              </p>
                            </div>
                          </div>
                        </div>

                        <p
                          className={`border-t border-black/[0.07] pt-3 text-[11.5px] text-[#6E6E73] ${khClass}`}
                        >
                          {industry.sku} · {copy.voiceGroundingNote}
                        </p>
                      </div>
                  </div>

                  {/* MODULE 3: ORDERS & KHQR / COD LEDGER */}
                  <div
                    aria-hidden={activeModule !== 2}
                    inert={activeModule !== 2 ? true : undefined}
                    className={getPanelClass(2)}
                  >
                      {/* Left 7 cols: Live Pipeline + Selected Order Detail + 3-Order List */}
                      <div className="md:col-span-7 flex flex-col justify-between p-5 sm:p-6 gap-4 overflow-y-auto">
                        <div className="space-y-4">
                          <div
                            style={wsDelay(40)}
                            className="ws-stagger flex flex-wrap items-center justify-between gap-2"
                          >
                            <div className="flex items-center gap-2 text-sm">
                              <span className="font-bold text-[#0D0D10] tabular-nums">
                                {activeOrder.code}
                              </span>
                              <span className="text-[#86868B]">·</span>
                              <span className="text-xs font-medium text-[#52525B]">
                                {activeOrder.buyerName}
                              </span>
                            </div>
                            <span
                              className={`text-[11.5px] text-[#86868B] ${khClass}`}
                            >
                              {copy.advanceStageHint}
                            </span>
                          </div>

                          {/* Interactive 3-Stage Flat Segmented Bar */}
                          <div
                            role="group"
                            aria-label="Order fulfillment pipeline"
                            style={wsDelay(85)}
                            className="ws-stagger grid grid-cols-3 overflow-hidden rounded-xl border border-black/[0.08] divide-x divide-black/[0.08]"
                          >
                            {(
                              [
                                {
                                  id: "pending" as OrderStage,
                                  label: copy.stagePending,
                                  icon: CreditCard,
                                },
                                {
                                  id: "packed" as OrderStage,
                                  label: copy.stagePacked,
                                  icon: Package,
                                },
                                {
                                  id: "handed_over" as OrderStage,
                                  label: copy.stageHandedOver,
                                  icon: Truck,
                                },
                              ] as const
                            ).map((stage, sIdx) => {
                              const stageOrder: OrderStage[] = [
                                "pending",
                                "packed",
                                "handed_over",
                              ];
                              const currentIdx = stageOrder.indexOf(
                                activeOrderStage,
                              );
                              const completed = sIdx <= currentIdx;
                              const isCurrent = stage.id === activeOrderStage;
                              const StageIcon = stage.icon;
                              return (
                                <button
                                  key={stage.id}
                                  type="button"
                                  aria-pressed={isCurrent}
                                  onClick={() =>
                                    setOrderStageById((prev) => ({
                                      ...prev,
                                      [activeOrder.id]: stage.id,
                                    }))
                                  }
                                  className={`flex flex-col items-start gap-1.5 p-3 text-left transition-colors ${
                                    isCurrent
                                      ? "bg-[#0D0D10] text-white"
                                      : completed
                                        ? "bg-[#00897B]/[0.06] text-[#00695C]"
                                        : "bg-white text-[#52525B] hover:bg-[#FAFAFB]"
                                  }`}
                                >
                                  <StageIcon
                                    className={`h-4 w-4 ${
                                      isCurrent
                                        ? "text-[#5EEAD4]"
                                        : completed
                                          ? "text-[#00897B]"
                                          : "text-[#86868B]"
                                    }`}
                                    aria-hidden="true"
                                  />
                                  <span
                                    className={`text-xs font-semibold ${khClass}`}
                                  >
                                    {stage.label}
                                  </span>
                                </button>
                              );
                            })}
                          </div>

                          {/* Selected Order Detail Strip */}
                          <div className="flex items-start justify-between gap-3 border-y border-black/[0.07] py-3.5">
                            <div className="min-w-0">
                              <p
                                className={`text-sm font-semibold text-[#0D0D10] ${khClass}`}
                              >
                                {activeOrder.qtySummary[lang]}
                              </p>
                              <p
                                className={`mt-1 flex items-center gap-1.5 text-xs text-[#6E6E73] ${khClass}`}
                              >
                                <MapPin
                                  className="h-3.5 w-3.5 shrink-0 text-[#00897B]"
                                  aria-hidden="true"
                                />
                                <span>
                                  {activeOrder.phone} ·{" "}
                                  {activeOrder.district[lang]}
                                </span>
                              </p>
                              <p
                                className={`mt-1 text-[11.5px] text-[#52525B] ${khClass}`}
                              >
                                {activeOrder.courierNote[lang]}
                              </p>
                            </div>
                            <div className="text-right shrink-0">
                              <p className="text-base font-bold text-[#0D0D10] tabular-nums">
                                {activeOrder.totalUsd}
                              </p>
                              <p className="text-[11px] text-[#6E6E73] tabular-nums">
                                {activeOrder.totalKhr}
                              </p>
                            </div>
                          </div>
                        </div>

                        {/* 3 Realistic Orders for Active Business */}
                        <div className="space-y-2">
                          <div className="flex items-center justify-between">
                            <p
                              className={`text-xs font-semibold text-[#52525B] ${khClass}`}
                            >
                              {copy.orderQueueLabel}
                            </p>
                            <span className="text-[11px] font-medium text-[#86868B] tabular-nums">
                              {industry.orders.length}
                            </span>
                          </div>

                          <div className="divide-y divide-black/[0.06] overflow-hidden rounded-xl border border-black/[0.08]">
                            {industry.orders.map((ord, idx) => {
                              const isSel = idx === selectedOrderIndex;
                              const ordStage =
                                orderStageById[ord.id] ?? ord.initialStage;
                              const ordConfirmed = Boolean(
                                confirmedPaymentByOrderId[ord.id],
                              );
                              return (
                                <button
                                  key={ord.id}
                                  type="button"
                                  style={wsDelay(150 + idx * 50)}
                                  onClick={() => setSelectedOrderIndex(idx)}
                                  className={`ws-stagger flex w-full items-center justify-between gap-3 px-3.5 py-2.5 text-left transition-colors ${
                                    isSel
                                      ? "bg-[#FAFAFB] shadow-[inset_2px_0_0_#0D0D10]"
                                      : "bg-white hover:bg-[#FAFAFB]"
                                  }`}
                                >
                                  <div className="min-w-0">
                                    <div className="flex items-center gap-2 text-xs">
                                      <span className="font-semibold text-[#0D0D10] tabular-nums">
                                        {ord.code}
                                      </span>
                                      <span className="text-[#52525B] truncate">
                                        {ord.buyerName}
                                      </span>
                                      <span className="text-[11px] font-medium text-[#86868B]">
                                        {ord.paymentMethod === "cod"
                                          ? copy.paymentCodTag
                                          : copy.paymentKhqrTag}
                                      </span>
                                    </div>
                                    <p
                                      className={`mt-0.5 truncate text-[11.5px] text-[#6E6E73] ${khClass}`}
                                    >
                                      {ord.qtySummary[lang]}
                                    </p>
                                  </div>
                                  <div className="shrink-0 text-right">
                                    <p className="text-xs font-bold text-[#0D0D10] tabular-nums">
                                      {ord.totalUsd}
                                    </p>
                                    <p
                                      className={`text-[11px] font-medium ${khClass} ${
                                        ordConfirmed
                                          ? "text-[#00695C]"
                                          : "text-[#6E6E73]"
                                      }`}
                                    >
                                      {stageLabels[ordStage]}
                                    </p>
                                  </div>
                                </button>
                              );
                            })}
                          </div>
                        </div>
                      </div>

                      {/* Right 5 cols: Authentic Crimson KHQR Slip & Owner Receipt Check */}
                      <div className="md:col-span-5 bg-[#FAFAFB] p-5 sm:p-6 flex flex-col justify-between gap-4 overflow-y-auto">
                        <div className="space-y-4">
                          <div style={wsDelay(90)} className="ws-card-lift">
                            <MiniKhqrCard
                              recipient={industry.shopName}
                              orderCode={activeOrder.code}
                              amountUsd={activeOrder.totalUsd}
                              amountKhr={activeOrder.totalKhr}
                              confirmed={isPaymentConfirmed}
                              isCod={activeOrder.paymentMethod === "cod"}
                              codLabel={copy.paymentCodTag}
                            />
                          </div>

                          <div
                            role="status"
                            className={`flex items-center gap-2 text-xs font-semibold ${khClass} ${
                              isPaymentConfirmed
                                ? "text-[#065F46]"
                                : "text-[#92400E]"
                            }`}
                          >
                            <CheckCircle2
                              className="h-4 w-4 shrink-0"
                              aria-hidden="true"
                            />
                            <span>
                              {activeOrder.paymentMethod === "cod"
                                ? isPaymentConfirmed
                                  ? copy.codConfirmed
                                  : copy.codWaiting
                                : isPaymentConfirmed
                                  ? copy.khqrConfirmed
                                  : copy.khqrWaiting}
                            </span>
                          </div>

                          <button
                            type="button"
                            onClick={() =>
                              setConfirmedPaymentByOrderId((prev) => ({
                                ...prev,
                                [activeOrder.id]: !prev[activeOrder.id],
                              }))
                            }
                            className={`inline-flex w-full min-h-10 items-center justify-center gap-2 rounded-lg px-4 text-xs font-semibold transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#00897B] ${khClass} ${
                              isPaymentConfirmed
                                ? "border border-black/15 bg-white text-[#0D0D10] hover:bg-[#F4F4F5]"
                                : "bg-[#0D0D10] text-white hover:bg-[#27272A]"
                            }`}
                          >
                            <ShieldCheck
                              className="h-4 w-4 shrink-0 text-[#5EEAD4]"
                              aria-hidden="true"
                            />
                            <span>
                              {isPaymentConfirmed
                                ? copy.khqrResetBtn
                                : activeOrder.paymentMethod === "cod"
                                  ? copy.codConfirmBtn
                                  : copy.khqrConfirmBtn}
                            </span>
                          </button>

                          <div className="border-t border-black/[0.07] pt-3 space-y-1">
                            <div className="flex items-center justify-between text-xs">
                              <span className="font-medium text-[#52525B]">
                                {activeOrder.buyerName}
                              </span>
                              <span className="text-[#6E6E73] tabular-nums">
                                {activeOrder.phone}
                              </span>
                            </div>
                            <p className={`text-[11.5px] text-[#6E6E73] ${khClass}`}>
                              {activeOrder.courierNote[lang]}
                            </p>
                          </div>
                        </div>

                        <p
                          className={`border-t border-black/[0.07] pt-3 text-[11.5px] text-[#6E6E73] ${khClass}`}
                        >
                          {copy.khqrHonestNote}
                        </p>
                      </div>
                  </div>

                  {/* MODULE 4: CUSTOMERS CRM & 7-DAY ANALYTICS */}
                  <div
                    aria-hidden={activeModule !== 3}
                    inert={activeModule !== 3 ? true : undefined}
                    className={getPanelClass(3, "lg:grid-cols-12 lg:divide-y-0 lg:divide-x")}
                  >
                      {/* Left 7 cols: Searchable 5-Row Cambodian Customer Directory */}
                      <div className="lg:col-span-7 flex flex-col justify-between p-5 sm:p-6 gap-4 overflow-y-auto">
                        <div className="space-y-4">
                          <div className="relative">
                            <Search
                              className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[#86868B]"
                              aria-hidden="true"
                            />
                            <input
                              type="search"
                              value={customerQuery}
                              onChange={(e) => setCustomerQuery(e.target.value)}
                              placeholder={copy.searchPlaceholder}
                              aria-label={copy.searchPlaceholder}
                              className={`h-9 w-full rounded-lg border border-black/[0.10] bg-[#FAFAFB] pl-9 pr-3 text-xs text-[#0D0D10] placeholder:text-[#86868B] focus:border-[#0D0D10] focus:bg-white focus:outline-none ${khClass}`}
                            />
                          </div>

                          <div className="overflow-x-auto rounded-xl border border-black/[0.08]">
                            <table className="w-full text-left border-collapse">
                              <thead>
                                <tr className="border-b border-black/[0.07] bg-[#FAFAFB] text-[11px] font-medium text-[#6E6E73]">
                                  <th className={`px-3.5 py-2.5 ${khClass}`}>
                                    {copy.colCustomer}
                                  </th>
                                  <th className={`px-3.5 py-2.5 ${khClass}`}>
                                    {copy.colCarrier}
                                  </th>
                                  <th className={`px-3.5 py-2.5 ${khClass}`}>
                                    {copy.colDistrict}
                                  </th>
                                  <th
                                    className={`px-3.5 py-2.5 text-right ${khClass}`}
                                  >
                                    {copy.colOrders}
                                  </th>
                                  <th
                                    className={`px-3.5 py-2.5 text-right ${khClass}`}
                                  >
                                    {copy.colTotal}
                                  </th>
                                </tr>
                              </thead>
                              <tbody className="divide-y divide-black/[0.06] text-xs">
                                {customerRows.length === 0 ? (
                                  <tr>
                                    <td
                                      colSpan={5}
                                      className={`px-4 py-8 text-center text-[#6E6E73] ${khClass}`}
                                    >
                                      {copy.noCustomerMatch}
                                    </td>
                                  </tr>
                                ) : (
                                  customerRows.map((row, idx) => (
                                    <tr
                                      key={row.id}
                                      style={wsDelay(60 + idx * 45)}
                                      className={`ws-stagger ${
                                        idx === 0
                                          ? "bg-[#00897B]/[0.03]"
                                          : "bg-white hover:bg-[#FAFAFB]"
                                      }`}
                                    >
                                      <td className="px-3.5 py-3.5 font-semibold text-[#0D0D10] whitespace-nowrap">
                                        {row.name}
                                      </td>
                                      <td className="px-3.5 py-3.5 whitespace-nowrap">
                                        <span className="font-medium text-[#27272A] tabular-nums">
                                          {row.phone}
                                        </span>
                                        <span className="ml-1.5 text-[11px] text-[#6E6E73]">
                                          · {row.carrier}
                                        </span>
                                      </td>
                                      <td
                                        className={`px-3.5 py-3.5 text-[#52525B] ${khClass}`}
                                      >
                                        {row.district[lang]}
                                      </td>
                                      <td className="px-3.5 py-3.5 text-right font-medium text-[#52525B] whitespace-nowrap tabular-nums">
                                        {row.orders}
                                      </td>
                                      <td className="px-3.5 py-3.5 text-right font-semibold text-[#0D0D10] whitespace-nowrap tabular-nums">
                                        {row.totalUsd}
                                      </td>
                                    </tr>
                                  ))
                                )}
                              </tbody>
                            </table>
                          </div>
                        </div>

                        <p
                          className={`border-t border-black/[0.07] pt-3 text-[11.5px] text-[#6E6E73] ${khClass}`}
                        >
                          {copy.crmFooterNote}
                        </p>
                      </div>

                      {/* Right 5 cols: Tall Full-Height 7-Day Chart (0 / 40 / 80) + Daily Summary */}
                      <div className="lg:col-span-5 bg-[#FAFAFB] p-5 sm:p-6 flex flex-col justify-between gap-4 overflow-y-auto">
                        <div className="flex items-center justify-between gap-2">
                          <p
                            className={`text-xs font-semibold text-[#0D0D10] ${khClass}`}
                          >
                            {copy.chartTitle}
                          </p>
                          <span className="text-[11px] font-medium text-[#6E6E73]">
                            {isKh ? selectedDay.dayKh : selectedDay.dayEn}
                          </span>
                        </div>

                        {/* Daily Summary Metrics Strip */}
                        <div
                          style={wsDelay(70)}
                          className="ws-stagger grid grid-cols-3 divide-x divide-black/[0.08] border-y border-black/[0.07] py-3"
                        >
                          <div className="pr-3">
                            <p className="inline-flex items-center gap-1.5 text-[11px] font-medium text-[#6E6E73]">
                              <span
                                aria-hidden="true"
                                className="h-2 w-2 rounded-[2px] bg-[#00897B]"
                              />
                              {copy.legendAi}
                            </p>
                            <p className="mt-1 text-2xl font-bold text-[#0D0D10] tabular-nums">
                              {selectedDay.aiAssisted}
                            </p>
                          </div>
                          <div className="px-3">
                            <p
                              className={`inline-flex items-center gap-1.5 text-[11px] font-medium text-[#6E6E73] ${khClass}`}
                            >
                              <span
                                aria-hidden="true"
                                className="h-2 w-2 rounded-[2px] bg-[#0D0D10]"
                              />
                              {copy.legendOwner}
                            </p>
                            <p className="mt-1 text-2xl font-bold text-[#0D0D10] tabular-nums">
                              {selectedDay.ownerReplied}
                            </p>
                          </div>
                          <div className="pl-3">
                            <p
                              className={`text-[11px] font-medium text-[#6E6E73] ${khClass}`}
                            >
                              {copy.legendTotal}
                            </p>
                            <p className="mt-1 text-2xl font-bold text-[#00897B] tabular-nums">
                              {selectedDay.aiAssisted + selectedDay.ownerReplied}
                            </p>
                          </div>
                        </div>

                        {/* Full-Height 7-Day Stacked Bar Chart with Y-Axis Ticks (80, 40, 0) */}
                        <div className="flex-1 min-h-[190px] flex flex-col justify-end pt-2">
                          <div className="flex-1 min-h-[168px] grid grid-cols-[24px_minmax(0,1fr)] gap-2.5">
                            {/* Y-Axis Scale Ticks */}
                            <div
                              aria-hidden="true"
                              className="flex h-full flex-col justify-between text-right text-[10px] font-medium text-[#86868B] tabular-nums leading-none"
                            >
                              <span>80</span>
                              <span>40</span>
                              <span>0</span>
                            </div>

                            {/* Plot Area + Gridlines + Bars */}
                            <div className="relative h-full">
                              <div
                                aria-hidden="true"
                                className="pointer-events-none absolute inset-0 flex flex-col justify-between"
                              >
                                <div className="border-t border-dashed border-black/[0.08]" />
                                <div className="border-t border-dashed border-black/[0.08]" />
                                <div className="border-t border-black/[0.12]" />
                              </div>

                              <div className="relative z-10 grid h-full grid-cols-7 items-end gap-2">
                                {WEEKLY_ANALYTICS.map((day, idx) => {
                                  const isSel = idx === selectedDayIndex;
                                  const aiHeightPct = Math.round(
                                    (day.aiAssisted / maxWeeklyTotal) * 100,
                                  );
                                  const ownerHeightPct = Math.round(
                                    (day.ownerReplied / maxWeeklyTotal) * 100,
                                  );
                                  return (
                                    <button
                                      key={day.dayEn}
                                      type="button"
                                      onClick={() => setSelectedDayIndex(idx)}
                                      aria-pressed={isSel}
                                      aria-label={`${day.dayEn}: ${day.aiAssisted} AI-assisted, ${day.ownerReplied} owner-replied`}
                                      className="group flex h-full w-full flex-col justify-end gap-[2px] px-0.5 focus-visible:outline-none"
                                    >
                                      <span
                                        style={{
                                          height: `${ownerHeightPct}%`,
                                          ...wsDelay(140 + idx * 45),
                                        }}
                                        className={`ws-bar-grow w-full rounded-t-[3px] transition-colors ${
                                          isSel
                                            ? "bg-[#0D0D10]"
                                            : "bg-[#0D0D10]/55 group-hover:bg-[#0D0D10]"
                                        }`}
                                      />
                                      <span
                                        style={{
                                          height: `${aiHeightPct}%`,
                                          ...wsDelay(100 + idx * 45),
                                        }}
                                        className={`ws-bar-grow w-full transition-colors ${
                                          isSel
                                            ? "bg-[#00897B]"
                                            : "bg-[#00897B]/45 group-hover:bg-[#00897B]"
                                        }`}
                                      />
                                    </button>
                                  );
                                })}
                              </div>
                            </div>
                          </div>

                          {/* X-Axis Labels (Mon–Sun) */}
                          <div className="mt-2.5 grid grid-cols-[24px_minmax(0,1fr)] gap-2.5">
                            <span aria-hidden="true" />
                            <div className="grid grid-cols-7 gap-2 text-center">
                              {WEEKLY_ANALYTICS.map((day, idx) => {
                                const isSel = idx === selectedDayIndex;
                                return (
                                  <button
                                    key={day.dayEn}
                                    type="button"
                                    onClick={() => setSelectedDayIndex(idx)}
                                    className={`text-[10.5px] transition-colors focus-visible:outline-none ${
                                      isKh
                                        ? "font-khmer leading-normal tracking-normal"
                                        : ""
                                    } ${
                                      isSel
                                        ? "font-semibold text-[#0D0D10]"
                                        : "font-medium text-[#86868B] hover:text-[#0D0D10]"
                                    }`}
                                  >
                                    {isKh ? day.dayKh : day.dayEn}
                                  </button>
                                );
                              })}
                            </div>
                          </div>
                        </div>

                        <div className="flex items-center justify-between border-t border-black/[0.07] pt-3 text-[11.5px] text-[#6E6E73]">
                          <span className={khClass}>
                            {copy.weeklyTotalLabel}
                          </span>
                          <span className="font-medium text-[#0D0D10] tabular-nums">
                            {weeklyTotals.ai} {copy.legendAi} ·{" "}
                            {weeklyTotals.owner} {copy.legendOwner}
                          </span>
                        </div>
                      </div>
                  </div>

                  {/* MODULE 5: OWNER GUARDRAILS & STAFF PERMISSIONS TABLE */}
                  <div
                    aria-hidden={activeModule !== 4}
                    inert={activeModule !== 4 ? true : undefined}
                    className={getPanelClass(4, "lg:grid-cols-12 lg:divide-y-0 lg:divide-x")}
                  >
                      {/* Left 7 cols: Full-Height 4 Interactive Guardrail Switches */}
                      <div className="lg:col-span-7 flex flex-col justify-between p-5 sm:p-6 gap-4 overflow-y-auto">
                        <div className="flex items-center justify-between">
                          <p
                            className={`text-xs font-semibold text-[#52525B] ${khClass}`}
                          >
                            {copy.guardrailsTitle}
                          </p>
                          <span className="text-[11px] font-medium text-[#00897B] tabular-nums">
                            {activeGuardrailCount} {copy.guardrailsActiveSuffix}
                          </span>
                        </div>

                        <div className="flex-1 flex flex-col justify-between divide-y divide-black/[0.07] border-y border-black/[0.07]">
                          {GUARDRAIL_CONFIGS.map((rule, rIdx) => {
                            const enabled = guardrails[rule.id];
                            return (
                              <div
                                key={rule.id}
                                style={wsDelay(55 + rIdx * 55)}
                                className="ws-stagger flex-1 flex items-center justify-between gap-4 py-3.5"
                              >
                                <div className="min-w-0">
                                  <div className="flex flex-wrap items-baseline gap-2">
                                    <p
                                      className={`text-xs sm:text-[13.5px] font-semibold text-[#0D0D10] ${khClass}`}
                                    >
                                      {rule.title[lang]}
                                    </p>
                                    <span
                                      className={`text-[11px] font-medium text-[#00897B] ${khClass}`}
                                    >
                                      {rule.tag[lang]}
                                    </span>
                                  </div>
                                  <p
                                    className={`mt-1 text-xs text-[#6E6E73] ${khClass}`}
                                  >
                                    {rule.description[lang]}
                                  </p>
                                </div>

                                <button
                                  type="button"
                                  role="switch"
                                  aria-checked={enabled}
                                  aria-label={rule.title[lang]}
                                  onClick={() =>
                                    setGuardrails((prev) => ({
                                      ...prev,
                                      [rule.id]: !prev[rule.id],
                                    }))
                                  }
                                  className={`relative inline-flex h-6 w-11 shrink-0 items-center rounded-full transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#00897B] focus-visible:ring-offset-2 ${
                                    enabled ? "bg-[#00897B]" : "bg-black/20"
                                  }`}
                                >
                                  <span
                                    aria-hidden="true"
                                    className={`inline-block h-[18px] w-[18px] rounded-full bg-white shadow-xs transition-transform duration-300 toko-ease ${
                                      enabled
                                        ? "translate-x-[22px]"
                                        : "translate-x-[3px]"
                                    }`}
                                  />
                                </button>
                              </div>
                            );
                          })}
                        </div>

                        {!guardrails.ownerOnlyPayment ? (
                          <p
                            role="status"
                            className={`border-l-2 border-[#D97706] bg-[#FFFBEB] px-3 py-2 text-xs font-medium text-[#92400E] ${khClass}`}
                          >
                            {copy.paymentLockWarning}
                          </p>
                        ) : (
                          <p className={`text-[11.5px] text-[#6E6E73] ${khClass}`}>
                            {copy.policyFooterNote}
                          </p>
                        )}
                      </div>

                      {/* Right 5 cols: Clean Owner vs Staff Permissions Table */}
                      <div className="lg:col-span-5 bg-[#FAFAFB] flex flex-col justify-between p-5 sm:p-6 gap-4 overflow-y-auto">
                        <div className="space-y-4">
                          <div className="flex items-center justify-between gap-2">
                            <p
                              className={`text-xs font-semibold text-[#52525B] ${khClass}`}
                            >
                              {copy.rolesTitle}
                            </p>
                            <ShieldCheck
                              className="h-4 w-4 text-[#00897B]"
                              aria-hidden="true"
                            />
                          </div>

                          <div className="overflow-hidden rounded-xl border border-black/[0.08] bg-white">
                            <table className="w-full text-left border-collapse">
                              <thead>
                                <tr className="border-b border-black/[0.08] bg-[#FAFAFB] text-[11px] font-semibold text-[#52525B]">
                                  <th className={`px-3.5 py-2.5 ${khClass}`}>
                                    {copy.permActionCol}
                                  </th>
                                  <th
                                    className={`px-3 py-2.5 text-center text-[#0D0D10] ${khClass}`}
                                  >
                                    {copy.ownerRoleLabel}
                                  </th>
                                  <th
                                    className={`px-3 py-2.5 text-center text-[#6E6E73] ${khClass}`}
                                  >
                                    {copy.staffRoleLabel}
                                  </th>
                                </tr>
                              </thead>
                              <tbody className="divide-y divide-black/[0.06] text-xs">
                                {PERMISSION_MATRIX.map((row, pIdx) => (
                                  <tr
                                    key={row.id}
                                    style={wsDelay(80 + pIdx * 40)}
                                    className="ws-stagger"
                                  >
                                    <td
                                      className={`px-3.5 py-3 text-[#27272A] ${khClass}`}
                                    >
                                      {row.label[lang]}
                                    </td>
                                    <td className="px-3 py-3 text-center">
                                      {row.owner ? (
                                        <span className="inline-flex h-5 w-5 items-center justify-center rounded-full bg-[#00897B]/10 text-[#00695C]">
                                          <Check
                                            className="h-3.5 w-3.5"
                                            aria-label="Allowed"
                                          />
                                        </span>
                                      ) : (
                                        <Minus
                                          className="mx-auto h-3.5 w-3.5 text-[#A1A1AA]"
                                          aria-label="Restricted"
                                        />
                                      )}
                                    </td>
                                    <td className="px-3 py-3 text-center">
                                      {row.staff ? (
                                        <span className="inline-flex h-5 w-5 items-center justify-center rounded-full bg-black/[0.06] text-[#0D0D10]">
                                          <Check
                                            className="h-3.5 w-3.5"
                                            aria-label="Allowed"
                                          />
                                        </span>
                                      ) : (
                                        <Minus
                                          className="mx-auto h-3.5 w-3.5 text-[#A1A1AA]"
                                          aria-label="Restricted"
                                        />
                                      )}
                                    </td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          </div>
                        </div>

                        <p
                          className={`border-t border-black/[0.07] pt-3 text-[11.5px] text-[#6E6E73] ${khClass}`}
                        >
                          {copy.roleBoundaryNote}
                        </p>
                      </div>
                  </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Architectural Bottom Footer Bar Anchoring the Viewport */}
            <div className="shrink-0 pt-4 border-t border-black/[0.06] flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
              {/* Left: Active Module Number + 1-Line Merchant Takeaway */}
              <div
                key={`takeaway-${activeModule}-${lang}`}
                className={`flex items-baseline gap-3 min-w-0 ${headerEnterClass}`}
              >
                <span className="shrink-0 text-xs font-semibold text-[#00897B] tabular-nums">
                  {activeModuleMeta.code} / 05
                </span>
                <p
                  className={`text-xs sm:text-[13px] text-[#52525B] truncate ${khClass}`}
                >
                  {activeModuleMeta.takeaway[lang]}
                </p>
              </div>

              {/* Right: Prev / Next Controls + Thin Progress Bar + Skip to Live Sandbox */}
              <div className="flex flex-wrap items-center gap-3 sm:gap-4 shrink-0">
                <div className="inline-flex items-center gap-1.5">
                  <button
                    type="button"
                    disabled={activeModule === 0}
                    onClick={() => handleStepModule(-1)}
                    className={`inline-flex min-h-8 items-center gap-1 rounded-lg border border-black/[0.10] bg-white px-2.5 text-xs font-medium text-[#0D0D10] transition-colors hover:bg-[#F4F4F5] disabled:cursor-not-allowed disabled:opacity-40 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#00897B] ${khClass}`}
                  >
                    <ChevronLeft className="h-3.5 w-3.5" aria-hidden="true" />
                    <span>{copy.prevStep}</span>
                  </button>
                  <button
                    type="button"
                    disabled={activeModule === 4}
                    onClick={() => handleStepModule(1)}
                    className={`inline-flex min-h-8 items-center gap-1 rounded-lg border border-black/[0.10] bg-white px-2.5 text-xs font-medium text-[#0D0D10] transition-colors hover:bg-[#F4F4F5] disabled:cursor-not-allowed disabled:opacity-40 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#00897B] ${khClass}`}
                  >
                    <span>{copy.nextStep}</span>
                    <ChevronRight className="h-3.5 w-3.5" aria-hidden="true" />
                  </button>
                </div>

                <div
                  aria-hidden="true"
                  className="hidden md:block h-[2px] w-24 overflow-hidden bg-black/[0.08]"
                >
                  <div
                    ref={progressBarRef}
                    style={{ transform: "scaleX(0.2)" }}
                    className="h-full w-full origin-left bg-[#0D0D10] transition-transform duration-150"
                  />
                </div>

                <a
                  href="#live-trace"
                  className={`inline-flex items-center gap-1 text-xs font-medium text-[#52525B] hover:text-[#0D0D10] transition-colors focus-visible:outline-none focus-visible:underline ${khClass}`}
                >
                  <span>{copy.skipToSandbox}</span>
                  <ArrowDown className="h-3.5 w-3.5" aria-hidden="true" />
                </a>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
