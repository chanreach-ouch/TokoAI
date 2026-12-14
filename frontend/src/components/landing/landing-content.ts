import type { LandingLang } from "./types";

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

export const LANDING_SECTIONS_COPY: Record<LandingLang, LandingSectionsCopy> = {
  en: {
    faqs: {
      indexLabel: "04 / Questions",
      headingLine1: "Clear answers",
      headingLine2Prefix: "before you ",
      headingAccent: "start.",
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
      headingLine1: "Ready for your",
      headingLine2Prefix: "next ",
      headingAccent: "buyer.",
      headingSuffix: "",
      subtitle:
        "Whatever your business sells — add your products or services once, test your 24/7 Khmer sales helper across Facebook, TikTok, Instagram & Telegram, and stay in full control of every payment.",
      primaryCta: "Join Early Access",
      secondaryCta: "Sign in",
    },
    footer: {
      navLabel: "Footer",
      links: {
        walkthrough: "AI agent",
        howItWorks: "SaaS system",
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
      indexLabel: "០៤ / សំណួរញឹកញាប់",
      headingLine1: "ចម្លើយច្បាស់លាស់",
      headingLine2Prefix: "មុនពេលបង",
      headingAccent: "ចាប់ផ្តើម",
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
      headingLine1: "រួចរាល់សម្រាប់",
      headingLine2Prefix: "",
      headingAccent: "ភ្ញៀវបន្ទាប់",
      headingSuffix: "របស់បង។",
      subtitle:
        "មិនថាបងលក់អ្វី ឬផ្តល់សេវាអ្វីទេ — បញ្ចូលបញ្ជីមុខទំនិញម្តង សាកល្បងអ្នកជួយលក់ ២៤ ម៉ោងលើ Facebook, TikTok, Instagram និង Telegram ហើយបងនៅតែជាអ្នកពិនិត្យលុយផ្ទាល់ជានិច្ច។",
      primaryCta: "ចុះឈ្មោះប្រើសាកល្បង",
      secondaryCta: "ចូលគណនី",
    },
    footer: {
      navLabel: "តំណភ្ជាប់ខាងក្រោម",
      links: {
        walkthrough: "ជំនួយការ AI",
        howItWorks: "ប្រព័ន្ធ SaaS",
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
