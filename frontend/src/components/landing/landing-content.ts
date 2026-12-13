import type { LandingLang } from "./types";

export interface HeadingToken {
  text: string;
  accent?: boolean;
}

export interface KineticStep {
  number: string;
  title: string;
  detail: string;
}

export interface WallProductCard {
  kind: "product";
  id: string;
  image: string;
  alt: string;
  name: string;
  variant: string;
  price: string;
  stock: string;
}

export interface WallChatCard {
  kind: "chat";
  id: string;
  handle: string;
  message: string;
  isKhmer: boolean;
  meta: string;
}

export interface WallKhqrCard {
  kind: "khqr";
  id: string;
  orderCode: string;
  amount: string;
  format: string;
  note: string;
}

export type WallCardItem = WallProductCard | WallChatCard | WallKhqrCard;

export interface KineticWallCopy {
  chapterTag: string;
  headingTokens: readonly HeadingToken[];
  subtitle: string;
  hoverHint: string;
  stepsLabel: string;
  steps: readonly KineticStep[];
  columnA: readonly WallCardItem[];
  columnB: readonly WallCardItem[];
}

export interface DeckCardTab {
  id: "khmeringlish" | "khqr" | "takeover";
  label: string;
}

export interface FaqItem {
  id: string;
  question: string;
  answer: string;
}

export interface LandingSectionsCopy {
  capabilities: {
    headingPrefix: string;
    headingAccent: string;
    headingSuffix: string;
    subtitle: string;
    tabs: readonly DeckCardTab[];
    khmeringlishCard: {
      eyebrow: string;
      buyerHandle: string;
      buyerMessage: string;
      catalogBadge: string;
      productImage: string;
      productName: string;
      productVariant: string;
      price: string;
      stock: string;
      replyLabel: string;
      replyMessage: string;
    };
    khqrCard: {
      orderNumber: string;
      headerTag: string;
      productImage: string;
      productName: string;
      qtyLabel: string;
      amount: string;
      currency: string;
      formatLabel: string;
      formatValue: string;
      checkLabel: string;
      checkValue: string;
      footnote: string;
    };
    takeoverCard: {
      buyerHandle: string;
      buyerInitials: string;
      statusPill: string;
      productImage: string;
      productName: string;
      productMeta: string;
      staffTag: string;
      staffMessage: string;
      ownerRole: string;
      ownerScope: string;
      staffRole: string;
      staffScope: string;
    };
  };
  faqs: {
    heading: string;
    subtitle: string;
    items: readonly FaqItem[];
  };
  finale: {
    tickerItems: readonly string[];
    headingPrefix: string;
    headingAccent: string;
    headingSuffix: string;
    subtitle: string;
    primaryCta: string;
    secondaryCta: string;
  };
  footer: {
    navLabel: string;
    links: {
      walkthrough: string;
      howItWorks: string;
      capabilities: string;
      faqs: string;
      signIn: string;
      openApp: string;
    };
    previewNote: string;
    modelCredit: string;
    copyright: string;
  };
}

export const KINETIC_WALL_COPY: Record<LandingLang, KineticWallCopy> = {
  en: {
    chapterTag: "05 · Your Real Catalog",
    headingTokens: [
      { text: "Start" },
      { text: "with" },
      { text: "your" },
      { text: "real" },
      { text: "(catalog)", accent: true },
    ],
    subtitle:
      "Keep your photos, prices, sizes, and store rules in one calm place so every buyer reply matches what is actually on your shelf.",
    hoverHint: "Hover to pause",
    stepsLabel: "How TokoAI works",
    steps: [
      {
        number: "01",
        title: "Add your products & store rules",
        detail:
          "Save your real photos, prices, sizes, stock counts, and Phnom Penh delivery fees once so replies stay accurate.",
      },
      {
        number: "02",
        title: "Reply in natural Khmer & Khmeringlish",
        detail:
          "Buyers ask however they normally text in chat, and TokoAI answers in polite, everyday spoken Khmer.",
      },
      {
        number: "03",
        title: "Prepare Bakong KHQR & pause anytime",
        detail:
          "Draft clean order slips with KHQR details ready to verify, and switch any thread to manual staff replies in one tap.",
      },
    ],
    columnA: [
      {
        kind: "product",
        id: "tote",
        image: "/images/landing/canvas-tote.png",
        alt: "Heavy Canvas Tote in Natural Ecru",
        name: "Heavy Canvas Tote",
        variant: "Natural Ecru",
        price: "$14",
        stock: "9 in stock",
      },
      {
        kind: "chat",
        id: "dm-en-1",
        handle: "@dara_khm",
        message: "Bong denim indigo mean size 32 ot? tlai ponman?",
        isKhmer: false,
        meta: "Catalog match · $28",
      },
      {
        kind: "product",
        id: "jacket",
        image: "/images/landing/work-jacket.png",
        alt: "Minimalist Work Jacket in Olive Twill",
        name: "Minimalist Work Jacket",
        variant: "Olive Twill",
        price: "$42",
        stock: "4 left",
      },
      {
        kind: "product",
        id: "tee",
        image: "/images/landing/streetwear-tee.png",
        alt: "Oversized Heavy Tee in Black",
        name: "Oversized Heavy Tee",
        variant: "Black · Size L",
        price: "$18",
        stock: "7 left",
      },
    ],
    columnB: [
      {
        kind: "product",
        id: "denim",
        image: "/images/landing/relaxed-denim.png",
        alt: "Relaxed Indigo Denim straight cut jeans",
        name: "Relaxed Indigo Denim",
        variant: "Indigo · Size 32",
        price: "$28",
        stock: "6 left",
      },
      {
        kind: "khqr",
        id: "khqr-1",
        orderCode: "Order #TK-4108",
        amount: "$28.00 USD",
        format: "KHQR · EMVCo",
        note: "Owner confirms bank receipt",
      },
      {
        kind: "product",
        id: "sneaker",
        image: "/images/landing/minimal-sneaker.png",
        alt: "Court Low Sneaker in Chalk",
        name: "Court Low Sneaker",
        variant: "Chalk",
        price: "$48",
        stock: "5 left",
      },
      {
        kind: "chat",
        id: "dm-kh-1",
        handle: "@nita_pp",
        message: "យកកាបូប Ecru ១ ផ្ញើមកផ្លូវ ២០០៤",
        isKhmer: true,
        meta: "Order slip drafted",
      },
    ],
  },
  kh: {
    chapterTag: "០៥ · បញ្ជីទំនិញពិតរបស់ហាង",
    headingTokens: [
      { text: "ចាប់ផ្តើមពី" },
      { text: "បញ្ជីទំនិញពិត" },
      { text: "(របស់ហាង)", accent: true },
    ],
    subtitle:
      "រក្សាទុករូបភាព តម្លៃ ទំហំ និងលក្ខខណ្ឌហាងនៅកន្លែងតែមួយ ដើម្បីឱ្យរាល់ការឆ្លើយសារត្រូវតាមទំនិញពិតដែលមានក្នុងហាង។",
    hoverHint: "ដាក់ម៉ៅលើដើម្បីផ្អាក",
    stepsLabel: "របៀបដំណើរការ TokoAI",
    steps: [
      {
        number: "01",
        title: "បញ្ចូលទំនិញ និងលក្ខខណ្ឌហាង",
        detail:
          "ដាក់រូបភាព តម្លៃពិត ទំហំ ចំនួនស្តុក និងថ្លៃដឹកក្នុងភ្នំពេញម្តង ដើម្បីឱ្យការឆ្លើយសារត្រឹមត្រូវជានិច្ច។",
      },
      {
        number: "02",
        title: "ឆ្លើយជាខ្មែរធម្មជាតិ និងខ្មែរឡាតាំង",
        detail:
          "ភ្ញៀវសរសេរសួររបៀបណាក៏យល់ ហើយ TokoAI ឆ្លើយតបវិញជាភាសាខ្មែរនិយាយធម្មតា រួសរាយដូចអ្នកលក់ផ្ទាល់។",
      },
      {
        number: "03",
        title: "រៀបចំ Bakong KHQR និងផ្អាកបានគ្រប់ពេល",
        detail:
          "រៀបចំបង្កាន់ដៃកម្ម៉ង់ជាមួយព័ត៌មាន KHQR រួចរាល់ ហើយផ្អាក AI ដើម្បីឱ្យបុគ្គលិកឆ្លើយផ្ទាល់ដោយចុចតែម្តង។",
      },
    ],
    columnA: [
      {
        kind: "product",
        id: "tote",
        image: "/images/landing/canvas-tote.png",
        alt: "កាបូបក្រណាត់ Heavy Canvas Tote",
        name: "Heavy Canvas Tote",
        variant: "ពណ៌ Ecru",
        price: "$14",
        stock: "នៅសល់ ៩",
      },
      {
        kind: "chat",
        id: "dm-en-1",
        handle: "@dara_khm",
        message: "Bong denim indigo mean size 32 ot? tlai ponman?",
        isKhmer: false,
        meta: "ផ្ទៀងផ្ទាត់ស្តុក · $28",
      },
      {
        kind: "product",
        id: "jacket",
        image: "/images/landing/work-jacket.png",
        alt: "អាវក្រៅ Minimalist Work Jacket ពណ៌អូលីវ",
        name: "Minimalist Work Jacket",
        variant: "ពណ៌អូលីវ",
        price: "$42",
        stock: "នៅសល់ ៤",
      },
      {
        kind: "product",
        id: "tee",
        image: "/images/landing/streetwear-tee.png",
        alt: "អាវយឺតខ្មៅ Oversized Heavy Tee",
        name: "Oversized Heavy Tee",
        variant: "ពណ៌ខ្មៅ · L",
        price: "$18",
        stock: "នៅសល់ ៧",
      },
    ],
    columnB: [
      {
        kind: "product",
        id: "denim",
        image: "/images/landing/relaxed-denim.png",
        alt: "ខោខូវប៊យ Relaxed Indigo Denim",
        name: "Relaxed Indigo Denim",
        variant: "ពណ៌ Indigo · 32",
        price: "$28",
        stock: "នៅសល់ ៦",
      },
      {
        kind: "khqr",
        id: "khqr-1",
        orderCode: "កម្ម៉ង់ #TK-4108",
        amount: "$28.00 USD",
        format: "KHQR · EMVCo",
        note: "ម្ចាស់ហាងផ្ទៀងផ្ទាត់ធនាគារ",
      },
      {
        kind: "product",
        id: "sneaker",
        image: "/images/landing/minimal-sneaker.png",
        alt: "ស្បែកជើង Court Low Sneaker ពណ៌ Chalk",
        name: "Court Low Sneaker",
        variant: "ពណ៌ Chalk",
        price: "$48",
        stock: "នៅសល់ ៥",
      },
      {
        kind: "chat",
        id: "dm-kh-1",
        handle: "@nita_pp",
        message: "យកកាបូប Ecru ១ ផ្ញើមកផ្លូវ ២០០៤",
        isKhmer: true,
        meta: "បានកត់ត្រាបង្កាន់ដៃ",
      },
    ],
  },
};

export const LANDING_SECTIONS_COPY: Record<LandingLang, LandingSectionsCopy> = {
  en: {
    capabilities: {
      headingPrefix: "Built for how Phnom Penh actually ",
      headingAccent: "(buys)",
      headingSuffix: "",
      subtitle:
        "From mixed Khmer chat questions to Bakong KHQR prep slips and instant staff handoff, every step stays legible.",
      tabs: [
        { id: "khmeringlish", label: "Khmeringlish & Stock" },
        { id: "khqr", label: "Bakong KHQR Slip" },
        { id: "takeover", label: "One-Tap Human Takeover" },
      ],
      khmeringlishCard: {
        eyebrow: "Khmeringlish & Stock",
        buyerHandle: "@nita_pp",
        buyerMessage: "Bong tote bag ecru ni mean stock ot? tlai ponman?",
        catalogBadge: "Saved catalog",
        productImage: "/images/landing/canvas-tote.png",
        productName: "Heavy Canvas Tote — Natural Ecru",
        productVariant: "$14.00 · 9 in stock",
        price: "$14.00",
        stock: "9 in stock",
        replyLabel: "TokoAI reply",
        replyMessage:
          "ចាសបង កាបូបក្រណាត់ Ecru នៅមានស្តុក ៩ តម្លៃ $14.00 ណាបង។ បងចង់ដាក់កម្ម៉ង់មួយទេ?",
      },
      khqrCard: {
        orderNumber: "Order #TK-4108",
        headerTag: "KHQR Prep Slip",
        productImage: "/images/landing/relaxed-denim.png",
        productName: "Relaxed Indigo Denim",
        qtyLabel: "Qty 1 · Size 32 · Phnom Penh delivery",
        amount: "$28.00",
        currency: "USD",
        formatLabel: "QR payload",
        formatValue: "EMVCo CRC-16",
        checkLabel: "Payment check",
        checkValue: "Owner confirms before marking paid",
        footnote:
          "Transfer screenshots never mark an order paid automatically.",
      },
      takeoverCard: {
        buyerHandle: "@dara_khm",
        buyerInitials: "DK",
        statusPill: "AI paused — staff replying",
        productImage: "/images/landing/work-jacket.png",
        productName: "Minimalist Work Jacket",
        productMeta: "Olive Twill · Size M · $42.00",
        staffTag: "Manual staff reply",
        staffMessage:
          "សួស្តីបង ខ្ញុំជាបុគ្គលិកហាងផ្ទាល់ណាបង។ អាវ Work Jacket ពណ៌អូលីវ size M អាចដឹកជូនថ្ងៃនេះម៉ោង ៣ រសៀលបានបង។",
        ownerRole: "Owner",
        ownerScope: "Catalog, payment check, settings",
        staffRole: "Staff",
        staffScope: "Inbox replies, takeover, packing",
      },
    },
    faqs: {
      heading: "Questions shop owners ask",
      subtitle:
        "Clear, honest answers about what TokoAI does during Early Access Preview.",
      items: [
        {
          id: "khmer-chat",
          question: "Does TokoAI understand Khmeringlish and spoken Khmer?",
          answer:
            "Yes. Shoppers can write in Khmer script, Romanized Khmeringlish, or a mix with English product names. TokoAI reads your saved catalog and store rules, then replies in natural, friendly spoken Khmer.",
        },
        {
          id: "khqr-confirm",
          question: "Does TokoAI mark orders paid from a transfer screenshot?",
          answer:
            "No. TokoAI prepares the order summary and EMVCo Bakong KHQR details so buyers have the exact amount, while the shop owner verifies the actual bank receipt before marking an order paid.",
        },
        {
          id: "human-takeover",
          question: "Can my staff take over a conversation at any time?",
          answer:
            "Yes. One tap pauses AI on that specific thread right away so your team can answer directly. Staff can handle chats, pause AI, and pack orders while the owner keeps control of pricing, payment checks, and shop settings.",
        },
        {
          id: "early-access",
          question: "What is ready to try in Early Access Preview today?",
          answer:
            "You can create your shop workspace, upload products and store answers, invite staff, and preview the inbox and order flow. Live TikTok message delivery, bank webhook automation, and courier booking stay paused until provider approvals are completed.",
        },
      ],
    },
    finale: {
      tickerItems: [
        "Spoken Khmer",
        "Khmeringlish",
        "Bakong KHQR",
        "Saved Catalog Stock",
        "One-Tap Human Takeover",
        "Owner & Staff Roles",
      ],
      headingPrefix: "Ready to see your shop ",
      headingAccent: "(move)",
      headingSuffix: "?",
      subtitle:
        "Set up your catalog, try the workspace with your own items, and keep full control over every reply and payment check.",
      primaryCta: "Try TokoAI free",
      secondaryCta: "Sign in",
    },
    footer: {
      navLabel: "Footer",
      links: {
        walkthrough: "3D tour",
        howItWorks: "How it works",
        capabilities: "Capabilities",
        faqs: "FAQs",
        signIn: "Sign in",
        openApp: "Open TokoAI",
      },
      previewNote:
        "Early Access Preview — live TikTok delivery, bank webhooks, and courier bookings stay paused until provider verification finishes.",
      modelCredit:
        "3D iPhone 15 Pro model by Polyman Studio (CC BY 4.0), adapted.",
      copyright: "© 2026 TokoAI",
    },
  },
  kh: {
    capabilities: {
      headingPrefix: "បង្កើតឡើងសម្រាប់របៀបទិញលក់ពិតនៅ ",
      headingAccent: "(កម្ពុជា)",
      headingSuffix: "",
      subtitle:
        "ចាប់ពីសារខ្មែរឡាតាំង រហូតដល់បង្កាន់ដៃ Bakong KHQR និងការផ្អាក AI ឱ្យបុគ្គលិកឆ្លើយផ្ទាល់ គ្រប់ជំហានច្បាស់លាស់។",
      tabs: [
        { id: "khmeringlish", label: "ខ្មែរឡាតាំង និងស្តុក" },
        { id: "khqr", label: "បង្កាន់ដៃ Bakong KHQR" },
        { id: "takeover", label: "ផ្អាក AI ដោយចុចតែម្តង" },
      ],
      khmeringlishCard: {
        eyebrow: "ខ្មែរឡាតាំង និងស្តុក",
        buyerHandle: "@nita_pp",
        buyerMessage: "Bong tote bag ecru ni mean stock ot? tlai ponman?",
        catalogBadge: "បញ្ជីទំនិញក្នុងហាង",
        productImage: "/images/landing/canvas-tote.png",
        productName: "Heavy Canvas Tote — Natural Ecru",
        productVariant: "$14.00 · នៅសល់ ៩",
        price: "$14.00",
        stock: "នៅសល់ ៩",
        replyLabel: "ការឆ្លើយរបស់ TokoAI",
        replyMessage:
          "ចាសបង កាបូបក្រណាត់ Ecru នៅមានស្តុក ៩ តម្លៃ $14.00 ណាបង។ បងចង់ដាក់កម្ម៉ង់មួយទេ?",
      },
      khqrCard: {
        orderNumber: "ការកម្ម៉ង់ #TK-4108",
        headerTag: "បង្កាន់ដៃរៀបចំ KHQR",
        productImage: "/images/landing/relaxed-denim.png",
        productName: "Relaxed Indigo Denim",
        qtyLabel: "ចំនួន ១ · ទំហំ ៣២ · ដឹកក្នុងភ្នំពេញ",
        amount: "$28.00",
        currency: "USD",
        formatLabel: "ទម្រង់ QR",
        formatValue: "EMVCo CRC-16",
        checkLabel: "ការផ្ទៀងផ្ទាត់ប្រាក់",
        checkValue: "ម្ចាស់ហាងផ្ទៀងផ្ទាត់មុនដាក់ថាបានបង់",
        footnote:
          "រូបភាពផ្ទេរប្រាក់មិនអាចដាក់ការកម្ម៉ង់ថាបានបង់ដោយស្វ័យប្រវត្តិទេ។",
      },
      takeoverCard: {
        buyerHandle: "@dara_khm",
        buyerInitials: "DK",
        statusPill: "បានផ្អាក AI — បុគ្គលិកកំពុងឆ្លើយ",
        productImage: "/images/landing/work-jacket.png",
        productName: "Minimalist Work Jacket",
        productMeta: "ពណ៌អូលីវ · ទំហំ M · $42.00",
        staffTag: "ការឆ្លើយផ្ទាល់ពីបុគ្គលិក",
        staffMessage:
          "សួស្តីបង ខ្ញុំជាបុគ្គលិកហាងផ្ទាល់ណាបង។ អាវ Work Jacket ពណ៌អូលីវ size M អាចដឹកជូនថ្ងៃនេះម៉ោង ៣ រសៀលបានបង។",
        ownerRole: "ម្ចាស់ហាង",
        ownerScope: "ទំនិញ, ផ្ទៀងផ្ទាត់ការបង់ប្រាក់, ការកំណត់",
        staffRole: "បុគ្គលិក",
        staffScope: "ឆ្លើយសារ, ផ្អាក AI, វេចខ្ចប់ទំនិញ",
      },
    },
    faqs: {
      heading: "សំណួរដែលម្ចាស់ហាងតែងសួរ",
      subtitle:
        "ចម្លើយត្រង់ៗអំពីអ្វីដែល TokoAI ធ្វើបានក្នុងដំណាក់កាលសាកល្បងដំបូង។",
      items: [
        {
          id: "khmer-chat",
          question: "តើ TokoAI យល់ភាសាខ្មែរឡាតាំង និងខ្មែរនិយាយធម្មតាទេ?",
          answer:
            "យល់បានល្អ។ ភ្ញៀវអាចសរសេរជាអក្សរខ្មែរ ខ្មែរឡាតាំង ឬលាយឈ្មោះទំនិញជាភាសាអង់គ្លេស។ TokoAI អានតាមបញ្ជីទំនិញ និងលក្ខខណ្ឌហាងរបស់អ្នក ហើយឆ្លើយត្រឡប់ជាភាសាខ្មែរនិយាយធម្មតា និងគួរសម។",
        },
        {
          id: "khqr-confirm",
          question:
            "តើ TokoAI ដាក់ថាបានបង់ប្រាក់ស្វ័យប្រវត្តិពេលភ្ញៀវផ្ញើរូបភាពផ្ទេរប្រាក់ទេ?",
          answer:
            "ទេ។ TokoAI រៀបចំសេចក្តីសង្ខេបការកម្ម៉ង់ និងព័ត៌មាន Bakong KHQR ឱ្យត្រឹមត្រូវតាមចំនួនទឹកប្រាក់ ប៉ុន្តែម្ចាស់ហាងជាអ្នកពិនិត្យសមតុល្យធនាគារពិតមុនចុចបញ្ជាក់ថាបានបង់។",
        },
        {
          id: "human-takeover",
          question: "តើបុគ្គលិកអាចចូលឆ្លើយសារជំនួស AI បានគ្រប់ពេលទេ?",
          answer:
            "បានភ្លាមៗ។ ចុចតែម្តងដើម្បីផ្អាក AI លើសារភ្ញៀវនោះ រួចបុគ្គលិកអាចឆ្លើយផ្ទាល់បានភ្លាម។ បុគ្គលិកគ្រប់គ្រងសារ ការផ្អាក AI និងការវេចខ្ចប់ ចំណែកម្ចាស់ហាងរក្សាសិទ្ធិលើតម្លៃ ការផ្ទៀងផ្ទាត់ប្រាក់ និងការកំណត់ហាង។",
        },
        {
          id: "early-access",
          question:
            "តើអ្វីខ្លះអាចសាកល្បងប្រើបាននៅពេលនេះក្នុងដំណាក់កាលសាកល្បង?",
          answer:
            "អ្នកអាចបង្កើតគណនីហាង បញ្ចូលទំនិញ និងចម្លើយប្រចាំហាង អញ្ជើញបុគ្គលិក និងសាកល្បងប្រអប់សារ និងការគ្រប់គ្រងការកម្ម៉ង់។ ការផ្ញើសារ TikTok ផ្ទាល់ ការភ្ជាប់ធនាគារស្វ័យប្រវត្តិ និងការកក់ដឹកជញ្ជូននៅផ្អាកសិនរង់ចាំការអនុម័តផ្លូវការ។",
        },
      ],
    },
    finale: {
      tickerItems: [
        "ភាសាខ្មែរធម្មជាតិ",
        "ខ្មែរឡាតាំង",
        "Bakong KHQR",
        "ស្តុកទំនិញពិតក្នុងហាង",
        "ផ្អាក AI ដោយចុចតែម្តង",
        "តួនាទីម្ចាស់ហាង និងបុគ្គលិក",
      ],
      headingPrefix: "ត្រៀមមើលហាងរបស់បង ",
      headingAccent: "(ដំណើរការ)",
      headingSuffix: " ហើយឬនៅ?",
      subtitle:
        "បង្កើតបញ្ជីទំនិញ សាកល្បងកន្លែងគ្រប់គ្រងហាងដោយប្រើទំនិញផ្ទាល់ខ្លួន និងគ្រប់គ្រងរាល់ការឆ្លើយសារ និងការផ្ទៀងផ្ទាត់ប្រាក់ដោយផ្ទាល់។",
      primaryCta: "សាកល្បង TokoAI ឥតគិតថ្លៃ",
      secondaryCta: "ចូលគណនី",
    },
    footer: {
      navLabel: "តំណភ្ជាប់ខាងក្រោម",
      links: {
        walkthrough: "ដំណើរការ 3D",
        howItWorks: "របៀបដំណើរការ",
        capabilities: "សមត្ថភាព",
        faqs: "សំណួរញឹកញាប់",
        signIn: "ចូលគណនី",
        openApp: "បើក TokoAI",
      },
      previewNote:
        "ដំណាក់កាលសាកល្បងដំបូង — ការផ្ញើសារ TikTok ផ្ទាល់ ការភ្ជាប់ធនាគារស្វ័យប្រវត្តិ និងការកក់ដឹកជញ្ជូននៅផ្អាកសិនរង់ចាំការផ្ទៀងផ្ទាត់ផ្លូវការ។",
      modelCredit:
        "ម៉ូដែល 3D iPhone 15 Pro ដោយ Polyman Studio (CC BY 4.0)។",
      copyright: "© 2026 TokoAI",
    },
  },
};
