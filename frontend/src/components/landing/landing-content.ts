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
        format: "Bakong KHQR",
        note: "You confirm real bank receipt",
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
        format: "Bakong KHQR",
        note: "បងពិនិត្យប្រាក់ចូលធនាគារផ្ទាល់",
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
      headingLine1: "Clear answers",
      headingLine2Prefix: "before you ",
      headingAccent: "(start)",
      headingSuffix: "",
      subtitle:
        "Simple, honest answers about how TokoAI helps any Cambodian business sell on Facebook, TikTok, Instagram & Telegram — and what is open right now during Early Access.",
      ctaLabel: "Open TokoAI",
      items: [
        {
          id: "business-types",
          question: "What kinds of businesses can use TokoAI?",
          answer:
            "Any business that sells products or takes bookings by chat — skincare & beauty, phones & electronics, cafés & bakeries, fashion, baby & home goods, clinics, salons, or wholesale. Just add your own items, prices, stock, or service list once and TokoAI sells what you sell.",
        },
        {
          id: "social-apps",
          question: "Which social apps does TokoAI work with?",
          answer:
            "TokoAI is built for Facebook Messenger, TikTok, Instagram, and Telegram in one calm inbox. During Early Access, you can add your catalog and test Khmer replies right away, while live channel webhooks open step-by-step for approved Early Access businesses.",
        },
        {
          id: "khmer-chat",
          question:
            "Does it really understand Khmer & Khmeringlish like “tlai ponman?”",
          answer:
            "Yes. Buyers can message in Khmer script, Khmeringlish like “tlai ponman?” or “mean stock ot?”, or mix in English product names. TokoAI checks your real prices, options, and delivery fees, then replies in polite, everyday Phnom Penh Khmer — never stiff or robotic.",
        },
        {
          id: "fake-screenshots",
          question: "Can fake transfer screenshots trick TokoAI?",
          answer:
            "Never. TokoAI prepares the exact order total and Bakong KHQR details for your customer, and it never marks an order paid just because someone sent a screenshot. You confirm real money in your own bank app before packing or serving.",
        },
        {
          id: "human-takeover",
          question: "Can I jump into a chat myself anytime?",
          answer:
            "Yes — anytime. Tap once to pause AI on any chat whenever you want to help a VIP buyer, confirm delivery or booking details, or handle COD personally. The full chat stays in one place, and you can resume AI whenever you like.",
        },
        {
          id: "cod-couriers",
          question:
            "What about Cash on Delivery (COD) and Phnom Penh delivery?",
          answer:
            "TokoAI collects the buyer’s phone number and delivery location cleanly inside the chat so your team can pack and hand parcels to your rider without scrolling back through messages. Handing over or delivering a parcel never marks cash as paid — you confirm cash received yourself.",
        },
      ],
    },
    finale: {
      tickerItems: [
        "Skincare & Beauty",
        "Electronics & Gadgets",
        "Cafés & Food",
        "Fashion & Retail",
        "Home Goods & Services",
        "Facebook Messenger",
        "TikTok DM",
        "Instagram DM",
        "Telegram",
        "Khmer & Khmeringlish",
        "Bakong KHQR",
        "1-Tap Takeover",
      ],
      headingLine1: "Stop losing sales",
      headingLine2Prefix: "while you ",
      headingAccent: "(sleep)",
      headingSuffix: "",
      subtitle:
        "Whatever your business sells — add your products or services once, test your 24/7 Khmer sales helper across Facebook, TikTok, Instagram & Telegram, and stay in full control of every payment.",
      primaryCta: "Join Early Access",
      secondaryCta: "Sign in",
    },
    footer: {
      navLabel: "Footer",
      links: {
        walkthrough: "How it works",
        howItWorks: "Your day",
        liveTrace: "Try it live",
        faqs: "FAQs",
        signIn: "Sign in",
        openApp: "Open TokoAI",
      },
      previewNote:
        "Early Access — live channel messaging across Facebook, TikTok, Instagram & Telegram, automatic bank updates, and courier bookings open step-by-step for approved shops.",
      modelCredit:
        "3D iPhone 15 Pro model by Polyman Studio (CC BY 4.0), adapted.",
      copyright: "© 2026 TokoAI",
    },
  },
  kh: {
    faqs: {
      indexLabel: "០៧ / សំណួរញឹកញាប់",
      headingLine1: "ចម្លើយងាយយល់",
      headingLine2Prefix: "មុនពេលបង ",
      headingAccent: "(ចាប់ផ្តើម)",
      headingSuffix: "",
      subtitle:
        "ចម្លើយត្រង់ៗអំពីរបៀបដែល TokoAI ជួយលក់ឱ្យគ្រប់អាជីវកម្មនៅកម្ពុជាលើ Facebook, TikTok, Instagram និង Telegram ព្រមទាំងអ្វីដែលបងអាចសាកល្បងបានក្នុងដំណាក់កាល Early Access។",
      ctaLabel: "បើក TokoAI",
      items: [
        {
          id: "business-types",
          question: "តើអាជីវកម្មប្រភេទណាខ្លះអាចប្រើ TokoAI បាន?",
          answer:
            "ប្រើបានសម្រាប់គ្រប់អាជីវកម្មដែលលក់ ឬទទួលការកក់តាមឆាត — គ្រឿងសម្អាង និងថែរក្សាស្បែក ទូរស័ព្ទ និងគ្រឿងអេឡិចត្រូនិក ហាងកាហ្វេ និងនំ សម្លៀកបំពាក់ របស់ប្រើប្រាស់ក្នុងផ្ទះ គ្លីនិក ហាងកាត់សក់ ឬលក់ដុំ។ គ្រាន់តែបញ្ចូលទំនិញ ឬសេវាកម្ម និងតម្លៃរបស់បងម្តង TokoAI នឹងជួយលក់តាមអ្វីដែលហាងបងមាន។",
        },
        {
          id: "social-apps",
          question: "តើ TokoAI ប្រើជាមួយកម្មវិធីសង្គមណាខ្លះ?",
          answer:
            "TokoAI បង្កើតឡើងសម្រាប់ Facebook Messenger, TikTok, Instagram និង Telegram ក្នុងប្រអប់សារតែមួយ។ ក្នុងដំណាក់កាល Early Access បងអាចបញ្ចូលទំនិញ និងសាកល្បងការឆ្លើយសារជាភាសាខ្មែរភ្លាមៗ ហើយការភ្ជាប់សារផ្ទាល់នឹងបើកជូនជាជំហានៗសម្រាប់អាជីវកម្មដែលបានអនុម័ត។",
        },
        {
          id: "khmer-chat",
          question:
            "តើវាពិតជាយល់ភាសាខ្មែរ និងខ្មែរឡាតាំងដូចជា «tlai ponman?» មែនទេ?",
          answer:
            "ពិតជាយល់ច្បាស់ណាស់បង! ភ្ញៀវឆាតជាអក្សរខ្មែរ ខ្មែរឡាតាំងដូច «tlai ponman?» ឬ «mean stock ot?» ឬលាយឈ្មោះទំនិញអង់គ្លេសក៏យល់ដែរ។ TokoAI មើលតម្លៃ ជម្រើស ស្តុក និងថ្លៃដឹកពិតរបស់អាជីវកម្មបង ហើយឆ្លើយតបយ៉ាងរួសរាយជាភាសាខ្មែរធម្មតា មិនរឹងដូចម៉ាស៊ីនឡើយ។",
        },
        {
          id: "fake-screenshots",
          question: "តើរូបភាពផ្ទេរប្រាក់ក្លែងក្លាយអាចបន្លំ TokoAI បានទេ?",
          answer:
            "មិនអាចឡើយបង។ TokoAI ជួយគិតលុយ និងរៀបចំព័ត៌មាន Bakong KHQR ឱ្យត្រឹមត្រូវ ហើយមិនដែលដាក់ថាភ្ញៀវបង់រួចដោយគ្រាន់តែមើលរូបភាពផ្ទេរប្រាក់ទេ។ បងជាអ្នកពិនិត្យលុយចូលពិតក្នុងកម្មវិធីធនាគាររបស់បងផ្ទាល់មុនពេលវេចខ្ចប់ ឬផ្តល់សេវា។",
        },
        {
          id: "human-takeover",
          question: "តើខ្ញុំអាចចូលឆ្លើយឆាតភ្ញៀវដោយផ្ទាល់បានគ្រប់ពេលទេ?",
          answer:
            "បានគ្រប់ពេលបង! ចុចតែម្តងដើម្បីផ្អាក AI លើឆាតណាមួយ ពេលបងចង់ជជែកជាមួយភ្ញៀវ VIP បញ្ជាក់ទីតាំងដឹក ឬការកក់ ឬរៀបចំ COD ដោយផ្ទាល់។ ប្រវត្តិឆាតនៅពេញលេញទាំងអស់ ហើយបងអាចបើកឱ្យ AI ជួយឆ្លើយវិញពេលណាក៏បាន។",
        },
        {
          id: "cod-couriers",
          question:
            "ចុះការទូទាត់ពេលទទួល (COD) និងការដឹកជញ្ជូននៅភ្នំពេញវិញ?",
          answer:
            "TokoAI ជួយសួរលេខទូរស័ព្ទ និងទីតាំងដឹកពីភ្ញៀវឱ្យស្អាតបាត ដើម្បីឱ្យក្រុមការងារបងងាយស្រួលវេចខ្ចប់ និងប្រគល់អីវ៉ាន់ឱ្យអ្នកដឹកដោយមិនបាច់រាវរកសារ។ ការប្រគល់ ឬដឹកអីវ៉ាន់មិនដាក់ថាបានលុយស្វ័យប្រវត្តិទេ — បងជាអ្នកបញ្ជាក់ការទទួលលុយផ្ទាល់។",
        },
      ],
    },
    finale: {
      tickerItems: [
        "គ្រឿងសម្អាង និងថែស្បែក",
        "ទូរស័ព្ទ និងអេឡិចត្រូនិក",
        "កាហ្វេ និងអាហារ",
        "សម្លៀកបំពាក់",
        "របស់ប្រើផ្ទះ និងសេវាកម្ម",
        "Facebook Messenger",
        "TikTok DM",
        "Instagram DM",
        "Telegram",
        "ខ្មែរ និងខ្មែរឡាតាំង",
        "Bakong KHQR",
        "ផ្អាក AI ដោយចុចម្តង",
      ],
      headingLine1: "ឈប់បាត់ភ្ញៀវ",
      headingLine2Prefix: "ពេលបង ",
      headingAccent: "(សម្រាក)",
      headingSuffix: "",
      subtitle:
        "មិនថាបងលក់អ្វី ឬផ្តល់សេវាអ្វីទេ — បញ្ចូលបញ្ជីមុខទំនិញម្តង សាកល្បងអ្នកជួយលក់ ២៤ ម៉ោងលើ Facebook, TikTok, Instagram និង Telegram ហើយបងនៅតែជាអ្នកពិនិត្យលុយផ្ទាល់ជានិច្ច។",
      primaryCta: "ចុះឈ្មោះប្រើសាកល្បង",
      secondaryCta: "ចូលគណនី",
    },
    footer: {
      navLabel: "តំណភ្ជាប់ខាងក្រោម",
      links: {
        walkthrough: "របៀបដំណើរការ",
        howItWorks: "ជីវិតលក់ដូរ",
        liveTrace: "សាកល្បងផ្ទាល់",
        faqs: "សំណួរញឹកញាប់",
        signIn: "ចូលគណនី",
        openApp: "បើក TokoAI",
      },
      previewNote:
        "ដំណាក់កាល Early Access — ការផ្ញើសារផ្ទាល់លើ Facebook, TikTok, Instagram និង Telegram ការភ្ជាប់ធនាគារស្វ័យប្រវត្តិ និងការកក់អ្នកដឹក នឹងបើកជូនជាជំហានៗសម្រាប់ហាងដែលបានអនុម័ត។",
      modelCredit:
        "ម៉ូដែល 3D iPhone 15 Pro ដោយ Polyman Studio (CC BY 4.0)។",
      copyright: "© 2026 TokoAI",
    },
  },
};
