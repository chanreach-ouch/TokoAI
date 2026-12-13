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

export interface FaqItem {
  id: string;
  question: string;
  answer: string;
}

export interface LandingSectionsCopy {
  faqs: {
    indexLabel: string;
    headingLine1: string;
    headingLine2Prefix: string;
    headingAccent: string;
    headingSuffix: string;
    subtitle: string;
    ctaLabel: string;
    items: readonly FaqItem[];
  };
  finale: {
    tickerItems: readonly string[];
    headingLine1: string;
    headingLine2Prefix: string;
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
      liveTrace: string;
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
    faqs: {
      indexLabel: "07 / Questions",
      headingLine1: "Honest answers",
      headingLine2Prefix: "before you ",
      headingAccent: "(start)",
      headingSuffix: "",
      subtitle:
        "Straight answers on what works in Early Access Preview today, how payment verification stays with the owner, and which live provider connections remain paused until approval.",
      ctaLabel: "Open TokoAI",
      items: [
        {
          id: "khmer-chat",
          question: "Does TokoAI understand Khmeringlish and spoken Khmer?",
          answer:
            "Yes. Shoppers can write in Khmer script, Romanized Khmeringlish, or a mix with English product names. TokoAI reads your saved catalog and store rules, then replies in natural, everyday spoken Khmer.",
        },
        {
          id: "khqr-confirm",
          question: "Does TokoAI mark orders paid from a transfer screenshot?",
          answer:
            "No. TokoAI drafts the order summary and EMVCo Bakong KHQR payload with the exact USD amount, while the shop owner verifies the actual bank receipt before marking an order paid.",
        },
        {
          id: "human-takeover",
          question: "Can my staff pause AI and take over a conversation anytime?",
          answer:
            "Yes. One tap pauses automation on that specific thread right away, halting AI replies and token usage so your team can answer directly. Staff can handle chats, pause AI, and pack orders while the owner controls pricing, payment checks, and shop settings.",
        },
        {
          id: "cod-delivery",
          question: "How do cash-on-delivery (COD) and courier handovers work?",
          answer:
            "Order preparation, manual courier handover, and parcel delivery are tracked separately from payment. Dispatching or delivering a parcel never settles a COD order automatically — the shop owner confirms actual USD cash receipt once collected.",
        },
        {
          id: "catalog-accuracy",
          question: "Where do prices and stock counts in AI replies come from?",
          answer:
            "Every price, size, and stock check comes strictly from your shop's saved catalog and FAQ rules. TokoAI checks your live inventory instead of guessing prices or promising unauthorized discounts.",
        },
        {
          id: "early-access",
          question: "What is ready to try in Early Access Preview today?",
          answer:
            "You can create your shop workspace, upload products and store answers, invite staff, and test the inbox and manual order flow. Live TikTok message delivery, automated bank webhooks, and courier API booking stay paused until official provider approvals are completed.",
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
        "Manual COD & Owner Control",
      ],
      headingLine1: "Ready to see",
      headingLine2Prefix: "your shop ",
      headingAccent: "(move)",
      headingSuffix: "?",
      subtitle:
        "Add your catalog, test the workspace with your own products, and keep full control over every reply, payment check, and handover.",
      primaryCta: "Try TokoAI free",
      secondaryCta: "Sign in",
    },
    footer: {
      navLabel: "Footer",
      links: {
        walkthrough: "3D tour",
        howItWorks: "Story",
        liveTrace: "Live sandbox",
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
    faqs: {
      indexLabel: "០៧ / សំណួរញឹកញាប់",
      headingLine1: "ចម្លើយត្រង់ៗ",
      headingLine2Prefix: "មុនពេលបង ",
      headingAccent: "(ចាប់ផ្តើម)",
      headingSuffix: "",
      subtitle:
        "ចម្លើយច្បាស់លាស់អំពីអ្វីដែលដំណើរការក្នុងដំណាក់កាលសាកល្បងដំបូង របៀបម្ចាស់ហាងផ្ទៀងផ្ទាត់ប្រាក់ និងការភ្ជាប់ផ្ទាល់ដែលនៅផ្អាកសិនរង់ចាំការអនុម័ត។",
      ctaLabel: "បើក TokoAI",
      items: [
        {
          id: "khmer-chat",
          question: "តើ TokoAI យល់ភាសាខ្មែរឡាតាំង និងខ្មែរនិយាយធម្មតាទេ?",
          answer:
            "យល់បានល្អ។ ភ្ញៀវអាចសរសេរជាអក្សរខ្មែរ ខ្មែរឡាតាំង ឬលាយឈ្មោះទំនិញជាភាសាអង់គ្លេស។ TokoAI អានតាមបញ្ជីទំនិញ និងលក្ខខណ្ឌហាងរបស់បង ហើយឆ្លើយត្រឡប់ជាភាសាខ្មែរនិយាយធម្មតា និងគួរសម។",
        },
        {
          id: "khqr-confirm",
          question:
            "តើ TokoAI ដាក់ថាបានបង់ប្រាក់ស្វ័យប្រវត្តិពេលភ្ញៀវផ្ញើរូបភាពផ្ទេរប្រាក់ទេ?",
          answer:
            "ទេ។ TokoAI រៀបចំសេចក្តីសង្ខេបការកម្ម៉ង់ និងទម្រង់ EMVCo Bakong KHQR ឱ្យត្រឹមត្រូវតាមចំនួនទឹកប្រាក់ជាដុល្លារ ប៉ុន្តែម្ចាស់ហាងជាអ្នកពិនិត្យប្រាក់ចូលធនាគារពិតមុនចុចបញ្ជាក់ថាបានបង់។",
        },
        {
          id: "human-takeover",
          question: "តើបុគ្គលិកអាចផ្អាក AI ហើយចូលឆ្លើយសារផ្ទាល់បានគ្រប់ពេលទេ?",
          answer:
            "បានភ្លាមៗ។ ចុចតែម្តងដើម្បីផ្អាក AI លើសន្ទនានោះ ដែលបញ្ឈប់ការឆ្លើយស្វ័យប្រវត្តិ និងមិនប្រើកូតា AI ឡើយ ដើម្បីឱ្យបុគ្គលិកឆ្លើយផ្ទាល់។ បុគ្គលិកគ្រប់គ្រងសារ ការផ្អាក AI និងការវេចខ្ចប់ ចំណែកម្ចាស់ហាងរក្សាសិទ្ធិលើតម្លៃ ការផ្ទៀងផ្ទាត់ប្រាក់ និងការកំណត់ហាង។",
        },
        {
          id: "cod-delivery",
          question:
            "តើការទូទាត់ COD និងការប្រគល់អីវ៉ាន់ដឹកជញ្ជូនដំណើរការយ៉ាងដូចម្តេច?",
          answer:
            "ការរៀបចំអីវ៉ាន់ ការប្រគល់ជូនអ្នកដឹកជញ្ជូនដោយដៃ និងការដឹកដល់ដៃភ្ញៀវ ត្រូវបានកត់ត្រាដាច់ដោយឡែកពីការទូទាត់ប្រាក់។ ការប្រគល់ ឬដឹកអីវ៉ាន់មិនដាក់ថាបានទទួលប្រាក់ COD ស្វ័យប្រវត្តិទេ — ម្ចាស់ហាងជាអ្នកកត់ត្រាការទទួលប្រាក់ដុល្លារពិតដោយផ្ទាល់។",
        },
        {
          id: "catalog-accuracy",
          question: "តើតម្លៃ និងចំនួនស្តុកដែល AI ឆ្លើយប្រាប់ភ្ញៀវយកមកពីណា?",
          answer:
            "រាល់តម្លៃ ទំហំ និងចំនួនស្តុកត្រូវបានផ្ទៀងផ្ទាត់ផ្ទាល់ពីបញ្ជីទំនិញ និងចម្លើយប្រចាំហាងដែលបងបានរក្សាទុក។ TokoAI ពិនិត្យតាមស្តុកពិតជានិច្ច មិនទាយតម្លៃ ឬបញ្ចុះតម្លៃដោយគ្មានការអនុញ្ញាតឡើយ។",
        },
        {
          id: "early-access",
          question:
            "តើអ្វីខ្លះអាចសាកល្បងប្រើបាននៅពេលនេះក្នុងដំណាក់កាលសាកល្បង?",
          answer:
            "បងអាចបង្កើតកន្លែងគ្រប់គ្រងហាង បញ្ចូលទំនិញ និងចម្លើយប្រចាំហាង អញ្ជើញបុគ្គលិក ព្រមទាំងសាកល្បងប្រអប់សារ និងការគ្រប់គ្រងការកម្ម៉ង់។ ការផ្ញើសារ TikTok ផ្ទាល់ ការភ្ជាប់ធនាគារស្វ័យប្រវត្តិ និងការកក់ដឹកជញ្ជូនតាមប្រព័ន្ធនៅផ្អាកសិនរង់ចាំការអនុម័តផ្លូវការ។",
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
        "COD ដោយដៃ និងការគ្រប់គ្រងម្ចាស់ហាង",
      ],
      headingLine1: "ត្រៀមមើលហាងរបស់បង",
      headingLine2Prefix: "",
      headingAccent: "(ដំណើរការ)",
      headingSuffix: " ហើយឬនៅ?",
      subtitle:
        "បង្កើតបញ្ជីទំនិញ សាកល្បងកន្លែងគ្រប់គ្រងហាងដោយប្រើទំនិញផ្ទាល់ខ្លួន និងគ្រប់គ្រងរាល់ការឆ្លើយសារ ការផ្ទៀងផ្ទាត់ប្រាក់ និងការប្រគល់អីវ៉ាន់ដោយផ្ទាល់។",
      primaryCta: "សាកល្បង TokoAI ឥតគិតថ្លៃ",
      secondaryCta: "ចូលគណនី",
    },
    footer: {
      navLabel: "តំណភ្ជាប់ខាងក្រោម",
      links: {
        walkthrough: "ដំណើរការ 3D",
        howItWorks: "ដំណើររឿង",
        liveTrace: "សាកល្បងផ្ទាល់",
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
