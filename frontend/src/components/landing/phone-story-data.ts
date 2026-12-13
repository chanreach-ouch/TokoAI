import type { LandingLang, PhoneChapterId, PhoneChapterIndex } from "./types";

export interface StoryChapterCopy {
  id: PhoneChapterId;
  index: PhoneChapterIndex;
  stepTag: string;
  navLabel: string;
  headlineLines: readonly string[];
  parenAccent: string;
  headlineAfter?: string;
  body: string;
  footnote: string;
  align: "left" | "right";
  surfaceLabel: string;
}

export interface PhoneScreenCopy {
  buyerHandle: string;
  buyerActive: string;
  channelBadge: string;
  timestamp: string;
  repliedToLabel: string;
  productName: string;
  productSku: string;
  productPrice: string;
  stockCount: string;
  buyerMessage: string;
  readingStatus: string;
  catalogMatchedLabel: string;
  sizeLabel: string;
  aiReplyBadge: string;
  aiReplyKhmer: string;
  khqrHeader: string;
  khqrOrderRef: string;
  khqrAmountLabel: string;
  khqrRecipient: string;
  khqrPendingPill: string;
  khqrVerifiedPill: string;
  khqrCheckAction: string;
  khqrResetAction: string;
  khqrHonestyNote: string;
  inboxTitle: string;
  aiPausedLabel: string;
  aiActiveLabel: string;
  pauseToggleHint: string;
  codChip: string;
  ownerReplyTag: string;
  ownerReplyText: string;
  ownerInputPlaceholder: string;
}

export interface PhoneStoryLocale {
  primaryCta: string;
  secondaryCta: string;
  scrollHint: string;
  previewFootnote: string;
  replayFlipLabel: string;
  chapters: readonly [
    StoryChapterCopy,
    StoryChapterCopy,
    StoryChapterCopy,
    StoryChapterCopy,
  ];
  screen: PhoneScreenCopy;
}

export const PHONE_STORY_COPY: Record<LandingLang, PhoneStoryLocale> = {
  en: {
    primaryCta: "Try TokoAI free",
    secondaryCta: "Watch the 3D tour",
    scrollHint: "Scroll to follow one live chat",
    previewFootnote:
      "Interactive preview with sample shop catalog. Live messaging, bank verification, and carrier booking remain paused in preview.",
    replayFlipLabel: "Flip to KHQR",
    chapters: [
      {
        id: "hero",
        index: 0,
        stepTag: "01 · Incoming TikTok DM",
        navLabel: "Hero DM",
        headlineLines: ["Chats arrive.", "Turn them into"],
        parenAccent: "(orders)",
        body: "An AI sales assistant built for Cambodian TikTok shops. Replies in natural spoken Khmer from your saved catalog — never invented prices.",
        footnote: "Interactive preview · Sample Phnom Penh shop",
        align: "left",
        surfaceLabel: "Alabaster",
      },
      {
        id: "stock",
        index: 1,
        stepTag: "02 · Spoken Khmer & Stock",
        navLabel: "Khmer & Stock",
        headlineLines: ["Reads real Khmer", "checks live"],
        parenAccent: "(stock)",
        body: "Understands everyday Khmeringlish like “tlai ponman?” and matches the exact saved item, size, and remaining count before answering.",
        footnote: "Grounded in saved shop catalog records",
        align: "left",
        surfaceLabel: "Alabaster",
      },
      {
        id: "khqr",
        index: 2,
        stepTag: "03 · Order & Bakong KHQR",
        navLabel: "3D Flip · KHQR",
        headlineLines: ["Prepares exact", "order"],
        parenAccent: "(Bakong KHQR)",
        body: "Once the buyer confirms size and quantity, TokoAI formats an order-specific KHQR slip with the exact USD total ready for owner confirmation.",
        footnote: "Owner confirms receipt — never fake auto-settlement",
        align: "right",
        surfaceLabel: "Cool Silver",
      },
      {
        id: "takeover",
        index: 3,
        stepTag: "04 · Full Merchant Control",
        navLabel: "Obsidian Takeover",
        headlineLines: ["Pause AI and", "step in with"],
        parenAccent: "(1 tap)",
        body: "Switch any thread to human takeover instantly. Reply personally, hand off parcels manually, and track owner-attested COD without losing history.",
        footnote: "Paused threads spend zero AI tokens",
        align: "left",
        surfaceLabel: "Obsidian",
      },
    ],
    screen: {
      buyerHandle: "@sokha_pp",
      buyerActive: "Active now",
      channelBadge: "TikTok DM",
      timestamp: "Today · 2:14 PM",
      repliedToLabel: "Replied to post",
      productName: "Oversized Heavy Tee",
      productSku: "SKU-TEE-BLK",
      productPrice: "$18.00",
      stockCount: "7 left in L",
      buyerMessage: "Bong aov ni mean size L ot? tlai ponman?",
      readingStatus: "Reading Khmeringlish & checking catalog...",
      catalogMatchedLabel: "Saved catalog match",
      sizeLabel: "Size",
      aiReplyBadge: "TokoAI · Spoken Khmer",
      aiReplyKhmer:
        "ចាសបង! អាវ Oversized Heavy Tee ទំហំ L មានស្តុក ៧ អាវ តម្លៃ $18.00។ បងចង់កម្ម៉ង់ប៉ុន្មានអាវដែរ?",
      khqrHeader: "BAKONG KHQR",
      khqrOrderRef: "Order #TK-4029 · Qty 1 (L)",
      khqrAmountLabel: "Exact USD total",
      khqrRecipient: "Streetwear Phnom Penh",
      khqrPendingPill: "Awaiting owner check",
      khqrVerifiedPill: "Owner check previewed",
      khqrCheckAction: "Preview owner check",
      khqrResetAction: "Reset to pending",
      khqrHonestyNote: "Sample preview slip · Owner verifies bank receipt",
      inboxTitle: "Merchant Inbox",
      aiPausedLabel: "AI paused · Owner",
      aiActiveLabel: "AI active · Auto-reply",
      pauseToggleHint: "Tap to test takeover",
      codChip: "Manual handover · COD pending",
      ownerReplyTag: "You (Owner) · Just now",
      ownerReplyText:
        "បងអរគុណច្រើន! ខ្ញុំរៀបចំទុក size L ឱ្យបងហើយ ផ្ញើលេខទូរស័ព្ទ និងទីតាំងមកបងណា។",
      ownerInputPlaceholder: "Reply directly to @sokha_pp...",
    },
  },
  kh: {
    primaryCta: "សាកល្បង TokoAI ឥតគិតថ្លៃ",
    secondaryCta: "មើលដំណើរការ 3D",
    scrollHint: "អូសចុះក្រោមដើម្បីតាមដានសារលក់ពិត",
    previewFootnote:
      "ការបង្ហាញសាកល្បងជាមួយបញ្ជីទំនិញគំរូ។ ការផ្ញើសារពិត ការបញ្ជាក់ធនាគារ និងការកក់ដឹកជញ្ជូនមិនទាន់បើកទេ។",
    replayFlipLabel: "បង្វិលមើល KHQR",
    chapters: [
      {
        id: "hero",
        index: 0,
        stepTag: "០១ · សារចូលពី TikTok",
        navLabel: "សារចូល",
        headlineLines: ["សារចូលភ្លាម", "បង្វែរទៅជា"],
        parenAccent: "(ការបញ្ជាទិញ)",
        body: "ជំនួយការលក់ AI សម្រាប់ហាង TikTok នៅកម្ពុជា។ ឆ្លើយសារជាភាសាខ្មែរធម្មជាតិ ផ្អែកលើបញ្ជីទំនិញពិតរបស់ហាង មិនទាយតម្លៃខុសទេ។",
        footnote: "ការបង្ហាញសាកល្បង · ហាងគំរូនៅភ្នំពេញ",
        align: "left",
        surfaceLabel: "Alabaster",
      },
      {
        id: "stock",
        index: 1,
        stepTag: "០២ · ភាសាខ្មែរ និងស្តុកពិត",
        navLabel: "ភាសាខ្មែរ និងស្តុក",
        headlineLines: ["យល់ភាសាខ្មែរឡាតាំង", "ពិនិត្យស្តុក"],
        parenAccent: "(ភ្លាមៗ)",
        body: "យល់សារប្រចាំថ្ងៃដូចជា «tlai ponman?» ហើយផ្ទៀងផ្ទាត់មុខទំនិញ ទំហំ និងចំនួនស្តុកដែលនៅសល់ពិតប្រាកដមុនពេលឆ្លើយ។",
        footnote: "ផ្អែកលើទិន្នន័យបញ្ជីទំនិញដែលបានរក្សាទុក",
        align: "left",
        surfaceLabel: "Alabaster",
      },
      {
        id: "khqr",
        index: 2,
        stepTag: "០៣ · ការបញ្ជាទិញ និង Bakong KHQR",
        navLabel: "បង្វិល 3D · KHQR",
        headlineLines: ["រៀបចំការបញ្ជាទិញ", "និង"],
        parenAccent: "(Bakong KHQR)",
        body: "ពេលភ្ញៀវបញ្ជាក់ទំហំ និងចំនួន TokoAI រៀបចំសន្លឹក KHQR តាមចំនួនទឹកប្រាក់ពិត រួចរាល់សម្រាប់ម្ចាស់ហាងពិនិត្យបញ្ជាក់។",
        footnote: "ម្ចាស់ហាងជាអ្នកផ្ទៀងផ្ទាត់ការទូទាត់ពិតប្រាកដ",
        align: "right",
        surfaceLabel: "Cool Silver",
      },
      {
        id: "takeover",
        index: 3,
        stepTag: "០៤ · ការគ្រប់គ្រងពេញដៃ",
        navLabel: "ចូលឆ្លើយផ្ទាល់",
        headlineLines: ["ផ្អាក AI ហើយ", "ចូលឆ្លើយផ្ទាល់"],
        parenAccent: "(១ ចុច)",
        body: "ផ្អាក AI ភ្លាមៗសម្រាប់សន្ទនាណាមួយ ដើម្បីឆ្លើយផ្ទាល់ ប្រគល់អីវ៉ាន់ដោយដៃ និងតាមដាន COD ដោយមិនបាត់ប្រវត្តិឆាត។",
        footnote: "សន្ទនាដែលបានផ្អាកមិនប្រើកូតា AI ឡើយ",
        align: "left",
        surfaceLabel: "Obsidian",
      },
    ],
    screen: {
      buyerHandle: "@sokha_pp",
      buyerActive: "កំពុងសកម្ម",
      channelBadge: "TikTok DM",
      timestamp: "ថ្ងៃនេះ · 2:14 PM",
      repliedToLabel: "ឆ្លើយតបទៅវីដេអូ",
      productName: "Oversized Heavy Tee",
      productSku: "SKU-TEE-BLK",
      productPrice: "$18.00",
      stockCount: "សល់ ៧ អាវ (L)",
      buyerMessage: "Bong aov ni mean size L ot? tlai ponman?",
      readingStatus: "កំពុងអានសារ និងពិនិត្យស្តុក...",
      catalogMatchedLabel: "រកឃើញក្នុងបញ្ជីទំនិញ",
      sizeLabel: "ទំហំ",
      aiReplyBadge: "TokoAI · ភាសាខ្មែរធម្មជាតិ",
      aiReplyKhmer:
        "ចាសបង! អាវ Oversized Heavy Tee ទំហំ L មានស្តុក ៧ អាវ តម្លៃ $18.00។ បងចង់កម្ម៉ង់ប៉ុន្មានអាវដែរ?",
      khqrHeader: "BAKONG KHQR",
      khqrOrderRef: "បញ្ជាទិញ #TK-4029 · ១ អាវ (L)",
      khqrAmountLabel: "សរុបជាដុល្លារ (USD)",
      khqrRecipient: "Streetwear Phnom Penh",
      khqrPendingPill: "រង់ចាំម្ចាស់ហាងពិនិត្យ",
      khqrVerifiedPill: "បានសាកល្បងការពិនិត្យ",
      khqrCheckAction: "សាកចុចបញ្ជាក់ការពិនិត្យ",
      khqrResetAction: "ត្រឡប់ទៅរង់ចាំ",
      khqrHonestyNote: "សន្លឹកគំរូសាកល្បង · ម្ចាស់ហាងពិនិត្យប្រាក់ចូលធនាគារ",
      inboxTitle: "ប្រអប់សារម្ចាស់ហាង",
      aiPausedLabel: "បានផ្អាក AI · ម្ចាស់ហាង",
      aiActiveLabel: "AI កំពុងឆ្លើយស្វ័យប្រវត្តិ",
      pauseToggleHint: "ចុចដើម្បីសាកបិទបើក",
      codChip: "ប្រគល់ដោយដៃ · COD រង់ចាំទទួល",
      ownerReplyTag: "អ្នក (ម្ចាស់ហាង) · មិញនេះ",
      ownerReplyText:
        "បងអរគុណច្រើន! ខ្ញុំរៀបចំទុក size L ឱ្យបងហើយ ផ្ញើលេខទូរស័ព្ទ និងទីតាំងមកបងណា។",
      ownerInputPlaceholder: "ឆ្លើយផ្ទាល់ទៅកាន់ @sokha_pp...",
    },
  },
};
