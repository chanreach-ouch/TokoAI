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
    primaryCta: "Join Early Access",
    secondaryCta: "See how it works",
    scrollHint: "Scroll to follow one real buyer chat",
    previewFootnote:
      "Sample shop preview · You always confirm real payments yourself.",
    replayFlipLabel: "See KHQR order",
    chapters: [
      {
        id: "hero",
        index: 0,
        stepTag: "01 · All 4 Social Apps",
        navLabel: "All Chats",
        headlineLines: ["Reply to every buyer.", "Across"],
        parenAccent: "(Facebook)",
        body: "Your 24/7 Khmer sales helper for Facebook, TikTok, Instagram & Telegram. Answers “tlai ponman?” in seconds, checks real stock, and takes orders.",
        footnote: "One calm inbox for Facebook, TikTok, Instagram & Telegram",
        align: "left",
        surfaceLabel: "White",
      },
      {
        id: "stock",
        index: 1,
        stepTag: "02 · Instant Khmer Reply",
        navLabel: "Khmer Reply",
        headlineLines: ["Answers like", "your best"],
        parenAccent: "(staff)",
        body: "Understands everyday Khmer and Khmeringlish like “tlai ponman?”, checks your real prices and remaining sizes, and replies warmly in seconds.",
        footnote: "Always quotes your real shelf price and stock",
        align: "left",
        surfaceLabel: "White",
      },
      {
        id: "khqr",
        index: 2,
        stepTag: "03 · Order & Bakong KHQR",
        navLabel: "KHQR Order",
        headlineLines: ["Logs the order", "& sends exact"],
        parenAccent: "(KHQR)",
        body: "No wrong totals, no messy math. Once a buyer confirms what they want, TokoAI prepares a clean order and sends the exact Bakong KHQR for you to verify.",
        footnote: "Clean totals ready for your real bank check",
        align: "right",
        surfaceLabel: "Silver",
      },
      {
        id: "takeover",
        index: 3,
        stepTag: "04 · You Stay the Boss",
        navLabel: "You're Boss",
        headlineLines: ["Tap once to", "reply"],
        parenAccent: "(yourself)",
        body: "Want to talk to a VIP buyer, confirm Phnom Penh delivery, or take COD personally? Pause AI on any chat in one tap without losing a single message.",
        footnote: "Switch between AI and your team anytime",
        align: "left",
        surfaceLabel: "Obsidian",
      },
    ],
    screen: {
      buyerHandle: "@sokha_pp",
      buyerActive: "Active now",
      channelBadge: "All 4 Apps",
      timestamp: "Today · 2:14 PM",
      repliedToLabel: "Asked about item",
      productName: "Oversized Heavy Tee",
      productSku: "Matte Black · Size L",
      productPrice: "$18.00",
      stockCount: "7 left in L",
      buyerMessage: "Bong aov ni mean size L ot? tlai ponman?",
      readingStatus: "Checking your real stock & price...",
      catalogMatchedLabel: "In your shop stock",
      sizeLabel: "Size",
      aiReplyBadge: "TokoAI · Spoken Khmer",
      aiReplyKhmer:
        "ចាសបង! អាវ Oversized Heavy Tee ទំហំ L មានស្តុក ៧ អាវ តម្លៃ $18.00។ បងចង់កម្ម៉ង់ប៉ុន្មានអាវដែរ?",
      khqrHeader: "BAKONG KHQR",
      khqrOrderRef: "Order #TK-4029 · 1× Size L",
      khqrAmountLabel: "Order total",
      khqrRecipient: "Streetwear Phnom Penh",
      khqrPendingPill: "Waiting for your check",
      khqrVerifiedPill: "Payment checked (preview)",
      khqrCheckAction: "Try checking payment",
      khqrResetAction: "Reset preview",
      khqrHonestyNote: "Sample preview · You always confirm real payments",
      inboxTitle: "Shop Inbox",
      aiPausedLabel: "AI paused · You're replying",
      aiActiveLabel: "AI active · Replying for you",
      pauseToggleHint: "Tap to switch control",
      codChip: "Cash on delivery · Ready to pack",
      ownerReplyTag: "You (Owner) · Just now",
      ownerReplyText:
        "បានបង! ខ្ញុំកត់លេខ 012 884 921 និងទីតាំងបឹងកេងកងរួចហើយ រៀបចំដឹកជូនបងថ្ងៃនេះម៉ោង ៣ រសៀលណា។",
      ownerInputPlaceholder: "Reply directly to @sokha_pp...",
    },
  },
  kh: {
    primaryCta: "ចុះឈ្មោះប្រើសាកល្បង",
    secondaryCta: "មើលរបៀបដំណើរការ",
    scrollHint: "អូសចុះក្រោមដើម្បីតាមដានការលក់ពិត",
    previewFootnote:
      "ការបង្ហាញគំរូហាង · បងជាអ្នកពិនិត្យប្រាក់ចូលពិតដោយផ្ទាល់ជានិច្ច។",
    replayFlipLabel: "មើលសន្លឹក KHQR",
    chapters: [
      {
        id: "hero",
        index: 0,
        stepTag: "០១ · គ្រប់កម្មវិធីសង្គម",
        navLabel: "សារទាំងអស់",
        headlineLines: ["ឆ្លើយសារភ្ញៀវគ្រប់គ្នា", "លើគ្រប់"],
        parenAccent: "(Facebook)",
        body: "អ្នកជួយលក់ ២៤ ម៉ោង សម្រាប់ Facebook, TikTok, Instagram និង Telegram។ ឆ្លើយសារខ្មែរភ្លាមៗ ពិនិត្យស្តុកពិត និងកត់អីវ៉ាន់ឱ្យហាងបង។",
        footnote: "ប្រអប់សារតែមួយសម្រាប់ Facebook, TikTok, Instagram និង Telegram",
        align: "left",
        surfaceLabel: "White",
      },
      {
        id: "stock",
        index: 1,
        stepTag: "០២ · ឆ្លើយភាសាខ្មែរភ្លាមៗ",
        navLabel: "ឆ្លើយខ្មែរ",
        headlineLines: ["ឆ្លើយដូច", "បុគ្គលិក"],
        parenAccent: "(ពូកែ)",
        body: "យល់ទាំងអក្សរខ្មែរ និងខ្មែរឡាតាំងដូចជា «tlai ponman?» ពិនិត្យតម្លៃ និងស្តុកពិតរបស់ហាង ហើយឆ្លើយតបយ៉ាងរួសរាយក្នុងពេលប៉ុន្មានវិនាទី។",
        footnote: "ឆ្លើយត្រូវតាមតម្លៃ និងចំនួនស្តុកពិតជានិច្ច",
        align: "left",
        surfaceLabel: "White",
      },
      {
        id: "khqr",
        index: 2,
        stepTag: "០៣ · កត់អីវ៉ាន់ និង KHQR",
        navLabel: "សន្លឹក KHQR",
        headlineLines: ["កត់អីវ៉ាន់", "និងផ្ញើលេខ"],
        parenAccent: "(KHQR)",
        body: "មិនច្រឡំលុយ មិនភ្លេចកត់។ ពេលភ្ញៀវព្រមទិញ TokoAI រៀបចំវិក្កយបត្រ និងផ្ញើលេខ Bakong KHQR ត្រឹមត្រូវ រួចរាល់សម្រាប់បងពិនិត្យ។",
        footnote: "ចំនួនលុយច្បាស់លាស់ រួចរាល់សម្រាប់បងពិនិត្យប្រាក់ចូល",
        align: "right",
        surfaceLabel: "Silver",
      },
      {
        id: "takeover",
        index: 3,
        stepTag: "០៤ · បងជាអ្នកគ្រប់គ្រង",
        navLabel: "ឆ្លើយផ្ទាល់",
        headlineLines: ["ចុចម្តង", "ចូលឆ្លើយ"],
        parenAccent: "(ផ្ទាល់)",
        body: "ចង់ឆ្លើយភ្ញៀវ VIP ផ្ទាល់ សួរទីតាំងដឹកនៅភ្នំពេញ ឬកត់ COD? ផ្អាក AI លើសន្ទនាណាមួយភ្លាមៗដោយមិនបាត់ប្រវត្តិឆាតឡើយ។",
        footnote: "ប្តូររវាង AI និងបុគ្គលិកហាងបានគ្រប់ពេល",
        align: "left",
        surfaceLabel: "Obsidian",
      },
    ],
    screen: {
      buyerHandle: "@sokha_pp",
      buyerActive: "កំពុងសកម្ម",
      channelBadge: "គ្រប់ ៤ កម្មវិធី",
      timestamp: "ថ្ងៃនេះ · 2:14 PM",
      repliedToLabel: "សួរអំពីទំនិញ",
      productName: "Oversized Heavy Tee",
      productSku: "ពណ៌ខ្មៅ · ទំហំ L",
      productPrice: "$18.00",
      stockCount: "សល់ ៧ អាវ (L)",
      buyerMessage: "Bong aov ni mean size L ot? tlai ponman?",
      readingStatus: "កំពុងពិនិត្យស្តុក និងតម្លៃពិត...",
      catalogMatchedLabel: "មានក្នុងស្តុកហាង",
      sizeLabel: "ទំហំ",
      aiReplyBadge: "TokoAI · ភាសាខ្មែរធម្មជាតិ",
      aiReplyKhmer:
        "ចាសបង! អាវ Oversized Heavy Tee ទំហំ L មានស្តុក ៧ អាវ តម្លៃ $18.00។ បងចង់កម្ម៉ង់ប៉ុន្មានអាវដែរ?",
      khqrHeader: "BAKONG KHQR",
      khqrOrderRef: "ការបញ្ជាទិញ #TK-4029 · ១× ទំហំ L",
      khqrAmountLabel: "សរុបទឹកប្រាក់",
      khqrRecipient: "Streetwear Phnom Penh",
      khqrPendingPill: "រង់ចាំបងពិនិត្យ",
      khqrVerifiedPill: "បានសាកពិនិត្យប្រាក់",
      khqrCheckAction: "សាកចុចពិនិត្យការទូទាត់",
      khqrResetAction: "ត្រឡប់ទៅរង់ចាំ",
      khqrHonestyNote: "គំរូសាកល្បង · បងជាអ្នកពិនិត្យប្រាក់ចូលពិត",
      inboxTitle: "ប្រអប់សារហាង",
      aiPausedLabel: "បានផ្អាក AI · បងកំពុងឆ្លើយ",
      aiActiveLabel: "AI កំពុងជួយឆ្លើយ",
      pauseToggleHint: "ចុចដើម្បីប្តូរការគ្រប់គ្រង",
      codChip: "ទូទាត់ពេលទទួល (COD) · រួចរាល់វេចខ្ចប់",
      ownerReplyTag: "បង (ម្ចាស់ហាង) · មិញនេះ",
      ownerReplyText:
        "បានបង! ខ្ញុំកត់លេខ 012 884 921 និងទីតាំងបឹងកេងកងរួចហើយ រៀបចំដឹកជូនបងថ្ងៃនេះម៉ោង ៣ រសៀលណា។",
      ownerInputPlaceholder: "ឆ្លើយផ្ទាល់ទៅកាន់ @sokha_pp...",
    },
  },
};
