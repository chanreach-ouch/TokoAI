import { PHONE_STORY_COPY } from "./phone-story-data";
import type { LandingLang, PhoneChapterIndex } from "./types";

export const SCREEN_LOGICAL_W = 280;
export const SCREEN_LOGICAL_H = 605;
export const SCREEN_RENDER_SCALE = 4;
export const SCREEN_CANVAS_W = SCREEN_LOGICAL_W * SCREEN_RENDER_SCALE; // 1120
export const SCREEN_CANVAS_H = SCREEN_LOGICAL_H * SCREEN_RENDER_SCALE; // 2420
export const SCREEN_CORNER_RADIUS = 38;

export type BusinessPresetId = "beauty" | "tech" | "cafe" | "fashion";

export type ScreenAction =
  | { type: "selectPreset"; presetId: BusinessPresetId }
  | { type: "toggleKhqrCheck" }
  | { type: "toggleAiPaused" };

export interface ScreenHitRect {
  x: number;
  y: number;
  w: number;
  h: number;
  action: ScreenAction;
}

export interface PhoneScreenRenderState {
  activeChapter: PhoneChapterIndex;
  activeChannelIndex: number;
  lang: LandingLang;
  selectedPreset: BusinessPresetId;
  khqrChecked: boolean;
  aiPaused: boolean;
}

interface BusinessPreset {
  id: BusinessPresetId;
  labelEn: string;
  labelKh: string;
  shopName: string;
  image: string;
  productName: string;
  variantEn: string;
  variantKh: string;
  price: string;
  stockEn: string;
  stockKh: string;
  tagEn: string;
  tagKh: string;
  buyerMsg: string;
  buyerConfirmKh: string;
  aiReplyKh: string;
  orderRefEn: string;
  orderRefKh: string;
}

type ChannelId = "messenger" | "tiktok" | "instagram" | "telegram";

interface InboxChannelPill {
  id: ChannelId;
  label: string;
}

const BUSINESS_PRESETS: readonly BusinessPreset[] = [
  {
    id: "beauty",
    labelEn: "Beauty",
    labelKh: "សម្អាង",
    shopName: "MALIS SKINCARE PP",
    image: "/images/landing/skincare-serum.jpg",
    productName: "Glow Vitamin C Serum",
    variantEn: "30ml · All Skin Types",
    variantKh: "30ml · គ្រប់ប្រភេទស្បែក",
    price: "$16.00",
    stockEn: "12 in stock",
    stockKh: "សល់ ១២ ដប",
    tagEn: "Skincare",
    tagKh: "ថែស្បែក",
    buyerMsg: "Bong serum ni mean stock ot? tlai ponman?",
    buyerConfirmKh: "អរគុណបង! យកសេរ៉ូម ១ ដប លេខ 012 884 921 បឹងកេងកង",
    aiReplyKh:
      "ចាសបង! សេរ៉ូម Glow Vitamin C (30ml) នៅមានស្តុក ១២ ដប តម្លៃ $16.00 ប្រើបានគ្រប់ប្រភេទស្បែក។ បងចង់កម្ម៉ង់ប៉ុន្មានដបដែរ?",
    orderRefEn: "Order #TK-4029 · 1× 30ml",
    orderRefKh: "កម្ម៉ង់ #TK-4029 · ១× 30ml",
  },
  {
    id: "tech",
    labelEn: "Tech",
    labelKh: "អេឡិចត្រូនិក",
    shopName: "KHM TECH STUDIO",
    image: "/images/landing/wireless-earbuds.jpg",
    productName: "Wireless Earbuds Pro",
    variantEn: "ANC · 6-Month Warranty",
    variantKh: "ANC · ធានា ៦ ខែ",
    price: "$35.00",
    stockEn: "8 in stock",
    stockKh: "សល់ ៨ ឈុត",
    tagEn: "Gadgets",
    tagKh: "គ្រឿងអេឡិចត្រូនិក",
    buyerMsg: "Earbuds ni mean warranty ot? tlai ponman?",
    buyerConfirmKh: "អរគុណបង! យក Earbuds ១ ឈុត លេខ 012 884 921 បឹងកេងកង",
    aiReplyKh:
      "បាទបង! Wireless Earbuds Pro មានធានា ៦ ខែ នៅសល់ស្តុក ៨ ឈុត តម្លៃ $35.00។ បងចង់ឱ្យខ្ញុំរៀបចំសន្លឹក KHQR ជូនទេ?",
    orderRefEn: "Order #TK-4082 · 1× Set",
    orderRefKh: "កម្ម៉ង់ #TK-4082 · ១× ឈុត",
  },
  {
    id: "cafe",
    labelEn: "Café",
    labelKh: "កាហ្វេ",
    shopName: "SORA CAFE & BAKERY",
    image: "/images/landing/matcha-coffee-box.jpg",
    productName: "Matcha & Pastry Box",
    variantEn: "Fresh Daily · Iced Matcha",
    variantKh: "ធ្វើថ្មីរាល់ថ្ងៃ · ម៉ាត់ឆា",
    price: "$12.00",
    stockEn: "15 boxes left",
    stockKh: "សល់ ១៥ ប្រអប់",
    tagEn: "Food & Drink",
    tagKh: "អាហារ និងភេសជ្ជៈ",
    buyerMsg: "Bong matcha box ni mean deliver BKK ot? tlai ponman?",
    buyerConfirmKh: "អរគុណបង! យក Matcha Box ១ ប្រអប់ លេខ 012 884 921 បឹងកេងកង",
    aiReplyKh:
      "ចាសបង! ឈុត Matcha & Pastry Box តម្លៃ $12.00 ធ្វើថ្មីៗ មានដឹកជូនដល់បឹងកេងកង ៣០ នាទី។ បងចង់យកប៉ុន្មានប្រអប់ដែរ?",
    orderRefEn: "Order #TK-4105 · 1× Box",
    orderRefKh: "កម្ម៉ង់ #TK-4105 · ១× ប្រអប់",
  },
  {
    id: "fashion",
    labelEn: "Fashion",
    labelKh: "សម្លៀកបំពាក់",
    shopName: "BKK FASHION STUDIO",
    image: "/images/landing/streetwear-tee.png",
    productName: "Oversized Heavy Tee",
    variantEn: "Matte Black · Size L",
    variantKh: "ពណ៌ខ្មៅ · ទំហំ L",
    price: "$18.00",
    stockEn: "7 left in L",
    stockKh: "សល់ ៧ អាវ",
    tagEn: "Apparel",
    tagKh: "សម្លៀកបំពាក់",
    buyerMsg: "Bong aov ni mean size L ot? tlai ponman?",
    buyerConfirmKh: "អរគុណបង! យក size L ១ អាវ លេខ 012 884 921 បឹងកេងកង",
    aiReplyKh:
      "ចាសបង! អាវ Oversized Heavy Tee ទំហំ L មានស្តុក ៧ អាវ តម្លៃ $18.00។ បងចង់កម្ម៉ង់ប៉ុន្មានអាវដែរ?",
    orderRefEn: "Order #TK-4029 · 1× Size L",
    orderRefKh: "កម្ម៉ង់ #TK-4029 · ១× ទំហំ L",
  },
] as const;

const UNIFIED_CHANNELS: readonly InboxChannelPill[] = [
  { id: "messenger", label: "FB" },
  { id: "tiktok", label: "TikTok" },
  { id: "instagram", label: "IG" },
  { id: "telegram", label: "TG" },
] as const;

const PRODUCT_IMAGE_URLS: readonly string[] = BUSINESS_PRESETS.map(
  (preset) => preset.image,
);

// Non-payable sample KHQR module coordinates on a 33x33 matrix (matches PhoneAppScreens)
const KHQR_DATA_RECTS: readonly [number, number, number, number][] = [
  [10, 1, 2, 1],
  [13, 1, 2, 2],
  [17, 1, 1, 2],
  [20, 1, 3, 1],
  [9, 3, 2, 2],
  [13, 4, 2, 1],
  [17, 3, 2, 2],
  [21, 3, 2, 2],
  [10, 6, 1, 2],
  [13, 6, 3, 1],
  [18, 6, 2, 2],
  [22, 7, 1, 2],
  [1, 9, 2, 2],
  [5, 9, 3, 1],
  [9, 9, 2, 2],
  [13, 8, 2, 2],
  [18, 9, 2, 1],
  [22, 9, 2, 2],
  [26, 9, 2, 2],
  [30, 9, 2, 1],
  [2, 12, 2, 2],
  [6, 11, 2, 2],
  [10, 12, 1, 2],
  [22, 12, 2, 2],
  [26, 11, 3, 1],
  [30, 12, 2, 2],
  [1, 15, 3, 2],
  [6, 15, 2, 1],
  [9, 15, 2, 2],
  [22, 15, 2, 2],
  [26, 15, 2, 1],
  [29, 15, 3, 2],
  [2, 18, 2, 2],
  [6, 18, 2, 2],
  [10, 17, 1, 2],
  [22, 18, 2, 2],
  [26, 17, 2, 2],
  [30, 18, 2, 2],
  [1, 21, 2, 2],
  [5, 21, 2, 1],
  [9, 21, 2, 2],
  [13, 22, 2, 1],
  [17, 21, 2, 2],
  [21, 21, 1, 2],
  [30, 21, 2, 2],
  [10, 24, 2, 2],
  [14, 24, 2, 1],
  [17, 24, 2, 2],
  [20, 25, 2, 2],
  [29, 24, 2, 2],
  [10, 27, 2, 2],
  [14, 26, 3, 2],
  [19, 27, 2, 2],
  [29, 27, 2, 2],
  [9, 30, 2, 2],
  [13, 30, 2, 2],
  [17, 29, 2, 3],
  [21, 30, 3, 2],
  [26, 30, 2, 2],
  [30, 29, 2, 3],
];

// ============================================================================
// Module-Level Product Image Preloader Cache
// ============================================================================

interface CachedImageEntry {
  img: HTMLImageElement;
  loaded: boolean;
  failed: boolean;
}

const imageCache = new Map<string, CachedImageEntry>();
const imageLoadListeners = new Set<() => void>();

function notifyImageListeners(): void {
  for (const listener of imageLoadListeners) {
    listener();
  }
}

export function preloadProductImages(onImageLoad: () => void): () => void {
  if (typeof window === "undefined") {
    return () => {};
  }

  imageLoadListeners.add(onImageLoad);

  let anyAlreadyLoaded = false;
  for (const url of PRODUCT_IMAGE_URLS) {
    const existing = imageCache.get(url);
    if (existing) {
      if (existing.loaded) {
        anyAlreadyLoaded = true;
      }
      continue;
    }

    const img = new window.Image();
    img.decoding = "async";
    const entry: CachedImageEntry = { img, loaded: false, failed: false };
    imageCache.set(url, entry);

    img.onload = () => {
      entry.loaded = true;
      notifyImageListeners();
    };
    img.onerror = () => {
      entry.failed = true;
    };
    img.src = url;
  }

  if (anyAlreadyLoaded) {
    onImageLoad();
  }

  return () => {
    imageLoadListeners.delete(onImageLoad);
  };
}

function getLoadedProductImage(url: string): HTMLImageElement | null {
  const entry = imageCache.get(url);
  if (entry && entry.loaded && entry.img.naturalWidth > 0) {
    return entry.img;
  }
  return null;
}

// ============================================================================
// Font & Text Helpers (Khmer-Safe Wrapping + Ellipsis Truncation)
// ============================================================================

const KHMER_FONT_FAMILY = '"Kantumruy Pro", "Inter", sans-serif';
let cachedDisplayFontFamily: string | null = null;

function getDisplayFontFamily(): string {
  if (cachedDisplayFontFamily) {
    return cachedDisplayFontFamily;
  }
  if (typeof window !== "undefined" && typeof document !== "undefined") {
    const interTight = window
      .getComputedStyle(document.documentElement)
      .getPropertyValue("--font-inter-tight")
      .trim();
    if (interTight) {
      cachedDisplayFontFamily = `${interTight}, "Inter", "Kantumruy Pro", -apple-system, BlinkMacSystemFont, sans-serif`;
      return cachedDisplayFontFamily;
    }
  }
  return '"Inter", "Kantumruy Pro", -apple-system, BlinkMacSystemFont, sans-serif';
}

function makeFont(weight: number, size: number, useKhmer: boolean): string {
  const family = useKhmer ? KHMER_FONT_FAMILY : getDisplayFontFamily();
  return `${weight} ${size}px ${family}`;
}

function splitGraphemes(text: string): string[] {
  if (typeof Intl !== "undefined" && "Segmenter" in Intl) {
    const segmenter = new Intl.Segmenter("km", { granularity: "grapheme" });
    return Array.from(segmenter.segment(text), (seg) => seg.segment);
  }
  return Array.from(text);
}

function wrapText(
  ctx: CanvasRenderingContext2D,
  text: string,
  maxWidth: number,
): string[] {
  const words = text.split(" ");
  const lines: string[] = [];
  let current = "";

  const pushOversizedToken = (token: string) => {
    const graphemes = splitGraphemes(token);
    let chunk = "";
    for (const g of graphemes) {
      const candidate = chunk + g;
      if (chunk && ctx.measureText(candidate).width > maxWidth) {
        lines.push(chunk);
        chunk = g;
      } else {
        chunk = candidate;
      }
    }
    current = chunk;
  };

  for (const word of words) {
    if (!current) {
      if (ctx.measureText(word).width <= maxWidth) {
        current = word;
      } else {
        pushOversizedToken(word);
      }
      continue;
    }

    const candidate = `${current} ${word}`;
    if (ctx.measureText(candidate).width <= maxWidth) {
      current = candidate;
    } else {
      lines.push(current);
      if (ctx.measureText(word).width <= maxWidth) {
        current = word;
      } else {
        pushOversizedToken(word);
      }
    }
  }

  if (current) {
    lines.push(current);
  }
  return lines;
}

function truncateText(
  ctx: CanvasRenderingContext2D,
  text: string,
  maxWidth: number,
): string {
  if (maxWidth <= 0) return "";
  if (ctx.measureText(text).width <= maxWidth) {
    return text;
  }
  const ellipsis = "…";
  const ellipsisW = ctx.measureText(ellipsis).width;
  const graphemes = splitGraphemes(text);
  let out = "";
  for (const g of graphemes) {
    const next = out + g;
    if (ctx.measureText(next).width + ellipsisW > maxWidth) {
      break;
    }
    out = next;
  }
  return `${out}${ellipsis}`;
}

// ============================================================================
// Crisp Canvas Vector Primitives
// ============================================================================

type CornerRadii = number | readonly [number, number, number, number];

function traceRoundedRect(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  radii: CornerRadii,
): void {
  const [rTL, rTR, rBR, rBL] =
    typeof radii === "number" ? [radii, radii, radii, radii] : radii;
  const maxR = Math.min(w / 2, h / 2);
  const tl = Math.min(rTL, maxR);
  const tr = Math.min(rTR, maxR);
  const br = Math.min(rBR, maxR);
  const bl = Math.min(rBL, maxR);

  ctx.beginPath();
  ctx.moveTo(x + tl, y);
  ctx.lineTo(x + w - tr, y);
  if (tr > 0) ctx.quadraticCurveTo(x + w, y, x + w, y + tr);
  ctx.lineTo(x + w, y + h - br);
  if (br > 0) ctx.quadraticCurveTo(x + w, y + h, x + w - br, y + h);
  ctx.lineTo(x + bl, y + h);
  if (bl > 0) ctx.quadraticCurveTo(x, y + h, x, y + h - bl);
  ctx.lineTo(x, y + tl);
  if (tl > 0) ctx.quadraticCurveTo(x, y, x + tl, y);
  ctx.closePath();
}

function drawRoundedBox(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  radii: CornerRadii,
  options: {
    fill?: string;
    stroke?: string;
    lineWidth?: number;
    shadowColor?: string;
    shadowBlur?: number;
    shadowOffsetY?: number;
  },
): void {
  ctx.save();
  traceRoundedRect(ctx, x, y, w, h, radii);
  if (options.shadowColor) {
    ctx.shadowColor = options.shadowColor;
    ctx.shadowBlur = options.shadowBlur ?? 12;
    ctx.shadowOffsetX = 0;
    ctx.shadowOffsetY = options.shadowOffsetY ?? 4;
  }
  if (options.fill) {
    ctx.fillStyle = options.fill;
    ctx.fill();
  }
  ctx.shadowColor = "transparent";
  ctx.shadowBlur = 0;
  ctx.shadowOffsetY = 0;

  if (options.stroke) {
    ctx.strokeStyle = options.stroke;
    ctx.lineWidth = options.lineWidth ?? 1;
    ctx.stroke();
  }
  ctx.restore();
}

function drawCoverImage(
  ctx: CanvasRenderingContext2D,
  url: string,
  x: number,
  y: number,
  w: number,
  h: number,
  radius: number,
  placeholderBg: string,
  borderColor: string,
): void {
  ctx.save();
  traceRoundedRect(ctx, x, y, w, h, radius);
  ctx.fillStyle = placeholderBg;
  ctx.fill();
  ctx.clip();

  const img = getLoadedProductImage(url);
  if (img) {
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    const iw = img.naturalWidth;
    const ih = img.naturalHeight;
    const scale = Math.max(w / iw, h / ih);
    const dw = iw * scale;
    const dh = ih * scale;
    const dx = x + (w - dw) / 2;
    const dy = y + (h - dh) / 2;
    ctx.drawImage(img, dx, dy, dw, dh);
  }
  ctx.restore();

  ctx.save();
  traceRoundedRect(ctx, x + 0.5, y + 0.5, w - 1, h - 1, Math.max(0, radius - 0.5));
  ctx.strokeStyle = borderColor;
  ctx.lineWidth = 1;
  ctx.stroke();
  ctx.restore();
}

function drawCircle(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  r: number,
  fill: string,
  stroke?: string,
  lineWidth = 1,
): void {
  ctx.save();
  ctx.beginPath();
  ctx.arc(cx, cy, r, 0, Math.PI * 2);
  ctx.fillStyle = fill;
  ctx.fill();
  if (stroke) {
    ctx.strokeStyle = stroke;
    ctx.lineWidth = lineWidth;
    ctx.stroke();
  }
  ctx.restore();
}

function drawHorizontalDivider(
  ctx: CanvasRenderingContext2D,
  x1: number,
  x2: number,
  y: number,
  color: string,
  dashed = false,
): void {
  ctx.save();
  ctx.beginPath();
  if (dashed) {
    ctx.setLineDash([4, 3]);
  }
  ctx.moveTo(x1, y);
  ctx.lineTo(x2, y);
  ctx.strokeStyle = color;
  ctx.lineWidth = 1;
  ctx.stroke();
  ctx.restore();
}

// ============================================================================
// Brand & Hardware Vector Glyphs
// ============================================================================

function drawChannelGlyph(
  ctx: CanvasRenderingContext2D,
  channel: ChannelId,
  x: number,
  y: number,
  size: number,
  inverted: boolean,
): void {
  ctx.save();
  ctx.translate(x, y);
  const s = size / 16;
  ctx.scale(s, s);

  if (channel === "messenger") {
    const bubble = new Path2D(
      "M8 1.5C4.27 1.5 1.35 4.21 1.35 7.66C1.35 9.57 2.26 11.27 3.7 12.4V14.6L5.82 13.44C6.51 13.63 7.24 13.73 8 13.73C11.73 13.73 14.65 11.02 14.65 7.66C14.65 4.21 11.73 1.5 8 1.5Z",
    );
    ctx.fillStyle = inverted ? "#4BA3FF" : "#0084FF";
    ctx.fill(bubble);

    const bolt = new Path2D(
      "M4.6 9.15L6.85 6.75L8.45 7.95L11.4 6.15L9.15 8.55L7.55 7.35L4.6 9.15Z",
    );
    ctx.fillStyle = "#FFFFFF";
    ctx.fill(bolt);
  } else if (channel === "tiktok") {
    const note = new Path2D(
      "M10.45 2.1H8.75V10.05C8.75 11.15 7.88 12.05 6.78 12.05C5.68 12.05 4.8 11.15 4.8 10.05C4.8 8.98 5.65 8.1 6.72 8.05V6.3C4.7 6.36 3.1 8.02 3.1 10.05C3.1 12.12 4.76 13.8 6.8 13.8C8.84 13.8 10.5 12.12 10.5 10.05V5.9C11.24 6.45 12.16 6.78 13.15 6.8V5.08C11.7 5.02 10.52 3.7 10.45 2.1Z",
    );
    ctx.fillStyle = inverted ? "#FFFFFF" : "#111215";
    ctx.fill(note);
  } else if (channel === "instagram") {
    const color = inverted ? "#FF6B9D" : "#E1306C";
    traceRoundedRect(ctx, 2.1, 2.1, 11.8, 11.8, 3.4);
    ctx.strokeStyle = color;
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.beginPath();
    ctx.arc(8, 8, 2.6, 0, Math.PI * 2);
    ctx.lineWidth = 1.45;
    ctx.stroke();

    ctx.beginPath();
    ctx.arc(11.35, 4.65, 0.85, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
  } else {
    const plane = new Path2D(
      "M14.2 2.45L1.85 7.22C1.28 7.45 1.3 8.27 1.88 8.46L4.88 9.42L11.78 5.05L6.52 9.95L6.32 13.12C6.32 13.12 6.76 13.12 7.12 12.78L8.88 11.1L11.82 13.28C12.36 13.62 12.92 13.38 13.08 12.72L14.9 3.22C15.04 2.55 14.68 2.26 14.2 2.45Z",
    );
    ctx.fillStyle = inverted ? "#5BC0F8" : "#229ED9";
    ctx.fill(plane);
  }

  ctx.restore();
}

function drawKhqrWordmark(
  ctx: CanvasRenderingContext2D,
  centerX: number,
  centerY: number,
  targetHeight: number,
): void {
  const scale = targetHeight / 24;
  const totalW = 92 * scale;
  ctx.save();
  ctx.translate(centerX - totalW / 2, centerY - targetHeight / 2);
  ctx.scale(scale, scale);

  // K
  ctx.fillStyle = "#FFFFFF";
  ctx.fill(
    new Path2D(
      "M5 4H8.6V10.8L15.4 4H20L12.4 11.6L20.4 20H15.6L9.8 13.7L8.6 14.9V20H5V4Z",
    ),
  );
  // H
  ctx.fill(
    new Path2D("M24 4H27.6V10.4H35.4V4H39V20H35.4V13.6H27.6V20H24V4Z"),
  );
  // Stylized Q
  traceRoundedRect(ctx, 44, 4.5, 15, 15, 2.6);
  ctx.strokeStyle = "#FFFFFF";
  ctx.lineWidth = 3.2;
  ctx.stroke();

  traceRoundedRect(ctx, 49.2, 9.7, 4.6, 4.6, 0.8);
  ctx.fillStyle = "#FFFFFF";
  ctx.fill();

  ctx.beginPath();
  ctx.moveTo(56.4, 16.8);
  ctx.lineTo(61.2, 21.5);
  ctx.lineWidth = 3.1;
  ctx.lineCap = "round";
  ctx.stroke();

  // Stylized R
  ctx.fill(
    new Path2D(
      "M66.5 20V11.2C66.5 7.2 69.4 4.5 73.6 4.5C77.5 4.5 80.5 6.8 81.2 10.4H77.4C76.9 8.7 75.5 7.7 73.6 7.7C71.3 7.7 70 9.1 70 11.4V20H66.5Z",
    ),
  );
  ctx.beginPath();
  ctx.moveTo(73.5, 13.6);
  ctx.lineTo(81.4, 20);
  ctx.lineWidth = 3.2;
  ctx.lineCap = "round";
  ctx.stroke();

  ctx.restore();
}

function drawKhqrMatrix(
  ctx: CanvasRenderingContext2D,
  originX: number,
  originY: number,
  moduleSize: number,
): void {
  const x0 = Math.round(originX);
  const y0 = Math.round(originY);
  const totalSize = 33 * moduleSize;

  ctx.save();
  // Pure white quiet-zone plate
  ctx.fillStyle = "#FFFFFF";
  ctx.fillRect(x0, y0, totalSize, totalSize);

  const drawFinder = (gx: number, gy: number) => {
    ctx.fillStyle = "#0D0D10";
    ctx.fillRect(
      x0 + gx * moduleSize,
      y0 + gy * moduleSize,
      7 * moduleSize,
      7 * moduleSize,
    );
    ctx.fillStyle = "#FFFFFF";
    ctx.fillRect(
      x0 + (gx + 1) * moduleSize,
      y0 + (gy + 1) * moduleSize,
      5 * moduleSize,
      5 * moduleSize,
    );
    ctx.fillStyle = "#0D0D10";
    ctx.fillRect(
      x0 + (gx + 2) * moduleSize,
      y0 + (gy + 2) * moduleSize,
      3 * moduleSize,
      3 * moduleSize,
    );
  };

  drawFinder(1, 1);
  drawFinder(25, 1);
  drawFinder(1, 25);

  // Bottom-Right Alignment Pattern
  ctx.fillStyle = "#0D0D10";
  ctx.fillRect(
    x0 + 23 * moduleSize,
    y0 + 23 * moduleSize,
    5 * moduleSize,
    5 * moduleSize,
  );
  ctx.fillStyle = "#FFFFFF";
  ctx.fillRect(
    x0 + 24 * moduleSize,
    y0 + 24 * moduleSize,
    3 * moduleSize,
    3 * moduleSize,
  );
  ctx.fillStyle = "#0D0D10";
  ctx.fillRect(
    x0 + 25 * moduleSize,
    y0 + 25 * moduleSize,
    moduleSize,
    moduleSize,
  );

  // Pixel-snapped crisp data modules
  ctx.fillStyle = "#0D0D10";
  for (const [mx, my, mw, mh] of KHQR_DATA_RECTS) {
    ctx.fillRect(
      x0 + mx * moduleSize,
      y0 + my * moduleSize,
      mw * moduleSize,
      mh * moduleSize,
    );
  }

  // Official Red Circular Bakong 8-Point Lotus Center Badge
  const cx = x0 + 16.5 * moduleSize;
  const cy = y0 + 16.5 * moduleSize;

  drawCircle(ctx, cx, cy, 4.6 * moduleSize, "#FFFFFF");
  drawCircle(ctx, cx, cy, 3.8 * moduleSize, "#E1232E");

  ctx.save();
  ctx.translate(x0, y0);
  ctx.scale(moduleSize, moduleSize);

  const lotusPath = new Path2D(
    "M16.5 13.7L17.4 14.9L18.9 14.9L18.6 16.3L19.4 17.5L18.0 18.0L17.5 19.3L16.5 18.6L15.5 19.3L15.0 18.0L13.6 17.5L14.4 16.3L14.1 14.9L15.6 14.9L16.5 13.7Z",
  );
  ctx.strokeStyle = "#FFFFFF";
  ctx.lineWidth = 0.65;
  ctx.lineJoin = "round";
  ctx.stroke(lotusPath);

  ctx.beginPath();
  ctx.arc(16.5, 16.5, 1.05, 0, Math.PI * 2);
  ctx.stroke();

  ctx.restore();
  ctx.restore();
}

function drawCheckCircleIcon(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  radius: number,
): void {
  drawCircle(ctx, cx, cy, radius, "#00897B");
  ctx.save();
  ctx.beginPath();
  ctx.moveTo(cx - radius * 0.42, cy + radius * 0.04);
  ctx.lineTo(cx - radius * 0.12, cy + radius * 0.34);
  ctx.lineTo(cx + radius * 0.44, cy - radius * 0.28);
  ctx.strokeStyle = "#FFFFFF";
  ctx.lineWidth = 1.4;
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  ctx.stroke();
  ctx.restore();
}

function drawStatusBarAndChrome(
  ctx: CanvasRenderingContext2D,
  isDark: boolean,
): void {
  const fg = isDark ? "#F5F5F7" : "#0D0D10";

  // iOS Time ("9:41")
  ctx.save();
  ctx.font = makeFont(600, 11, false);
  ctx.fillStyle = fg;
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText("9:41", 22, 20);

  // Right status icon cluster: Cellular (14px) + 5px + Wi-Fi (13px) + 5px + Battery (21px)
  const rightEdge = SCREEN_LOGICAL_W - 19;

  // Battery
  const batX = rightEdge - 21;
  const batY = 15;
  traceRoundedRect(ctx, batX + 0.8, batY + 0.8, 17.4, 8.8, 2.5);
  ctx.strokeStyle = isDark
    ? "rgba(245, 245, 247, 0.85)"
    : "rgba(13, 13, 16, 0.85)";
  ctx.lineWidth = 1.15;
  ctx.stroke();

  traceRoundedRect(ctx, batX + 2.6, batY + 2.5, 13.8, 5.4, 1.2);
  ctx.fillStyle = fg;
  ctx.fill();

  ctx.beginPath();
  ctx.arc(batX + 19.6, batY + 5.2, 1.5, -Math.PI / 2, Math.PI / 2);
  ctx.fillStyle = isDark
    ? "rgba(245, 245, 247, 0.7)"
    : "rgba(13, 13, 16, 0.7)";
  ctx.fill();

  // Wi-Fi
  const wifiX = batX - 5 - 13;
  const wifiY = 15.2;
  ctx.save();
  ctx.translate(wifiX, wifiY);
  ctx.scale(13 / 14, 10 / 10);
  ctx.strokeStyle = fg;
  ctx.lineWidth = 1.4;
  ctx.lineCap = "round";
  ctx.stroke(new Path2D("M1.2 3.3C4.4 0.5 9.6 0.5 12.8 3.3"));
  ctx.stroke(new Path2D("M3.4 5.7C5.4 3.9 8.6 3.9 10.6 5.7"));
  ctx.fillStyle = fg;
  ctx.beginPath();
  ctx.arc(7, 8.4, 1.2, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  // Cellular 4 bars
  const sigX = wifiX - 5 - 14;
  const sigY = 15.2;
  const bars: readonly [number, number, number, number][] = [
    [0.5, 6.8, 2.2, 3.2],
    [4.0, 4.8, 2.2, 5.2],
    [7.5, 2.6, 2.2, 7.4],
    [11.0, 0.4, 2.2, 9.6],
  ];
  ctx.fillStyle = fg;
  for (const [bx, by, bw, bh] of bars) {
    traceRoundedRect(ctx, sigX + bx, sigY + by, bw, bh, 0.7);
    ctx.fill();
  }

  // Authentic Dynamic Island Pill
  const islandW = 88;
  const islandH = 23;
  const islandX = (SCREEN_LOGICAL_W - islandW) / 2;
  const islandY = 9;
  drawRoundedBox(ctx, islandX, islandY, islandW, islandH, islandH / 2, {
    fill: "#060608",
    stroke: "rgba(255, 255, 255, 0.14)",
    lineWidth: 0.6,
    shadowColor: "rgba(0, 0, 0, 0.28)",
    shadowBlur: 3,
    shadowOffsetY: 1,
  });

  // TrueDepth optical camera lens dot
  const lensCx = islandX + islandW - 11;
  const lensCy = islandY + islandH / 2;
  const lensGrad = ctx.createRadialGradient(
    lensCx - 1,
    lensCy - 1,
    0.5,
    lensCx,
    lensCy,
    4,
  );
  lensGrad.addColorStop(0, "#314B75");
  lensGrad.addColorStop(0.52, "#10182B");
  lensGrad.addColorStop(1, "#050507");
  ctx.beginPath();
  ctx.arc(lensCx, lensCy, 4, 0, Math.PI * 2);
  ctx.fillStyle = lensGrad;
  ctx.fill();
  ctx.strokeStyle = "rgba(255, 255, 255, 0.18)";
  ctx.lineWidth = 0.6;
  ctx.stroke();

  drawCircle(ctx, lensCx - 1.2, lensCy - 1.2, 1.0, "rgba(159, 197, 255, 0.6)");

  // iOS Home Indicator
  const homeW = 106;
  const homeH = 4;
  drawRoundedBox(
    ctx,
    (SCREEN_LOGICAL_W - homeW) / 2,
    SCREEN_LOGICAL_H - 11,
    homeW,
    homeH,
    2,
    {
      fill: isDark ? "rgba(255, 255, 255, 0.35)" : "rgba(13, 13, 16, 0.25)",
    },
  );

  ctx.restore();
}

// ============================================================================
// Chapter 0 — Unified 4-App Inbox
// ============================================================================

function renderChapter0(
  ctx: CanvasRenderingContext2D,
  state: PhoneScreenRenderState,
  preset: BusinessPreset,
): ScreenHitRect[] {
  const s = PHONE_STORY_COPY[state.lang].screen;
  const isKh = state.lang === "kh";
  const syncedIdx =
    ((state.activeChannelIndex % UNIFIED_CHANNELS.length) +
      UNIFIED_CHANNELS.length) %
    UNIFIED_CHANNELS.length;
  const syncedChannel = UNIFIED_CHANNELS[syncedIdx];

  const padX = 14;
  const contentW = SCREEN_LOGICAL_W - padX * 2; // 252

  // Pure OLED White surface
  ctx.fillStyle = "#FFFFFF";
  ctx.fillRect(0, 0, SCREEN_LOGICAL_W, SCREEN_LOGICAL_H);

  // Header Row
  let y = 46;
  drawCircle(ctx, padX + 4, y + 9, 3.5, "#00897B");

  // Right badge first so we know exact available width for inbox title
  ctx.font = makeFont(600, isKh ? 8.2 : 8.5, isKh);
  const badgeText = s.channelBadge;
  const badgeW = Math.min(104, ctx.measureText(badgeText).width + 16);
  const badgeX = padX + contentW - badgeW;
  drawRoundedBox(ctx, badgeX, y + 1, badgeW, 17, 8.5, {
    fill: "rgba(0, 137, 123, 0.10)",
  });
  ctx.fillStyle = "#00695C";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(
    truncateText(ctx, badgeText, badgeW - 10),
    badgeX + badgeW / 2,
    y + 9.5,
  );

  ctx.font = makeFont(600, 11, isKh);
  ctx.fillStyle = "#0D0D10";
  ctx.textAlign = "left";
  ctx.fillText(
    truncateText(ctx, s.inboxTitle, badgeX - (padX + 13) - 6),
    padX + 13,
    y + 9.5,
  );

  // 4-Platform Live Channel Strip
  y = 70;
  const gap = 4;
  const pillW = (contentW - gap * 3) / 4;
  const pillH = 24;

  UNIFIED_CHANNELS.forEach((channel, idx) => {
    const px = padX + idx * (pillW + gap);
    const isActive = idx === syncedIdx;
    drawRoundedBox(ctx, px, y, pillW, pillH, 8, {
      fill: isActive ? "#111215" : "#F6F7F9",
      stroke: isActive ? undefined : "rgba(0, 0, 0, 0.07)",
      shadowColor: isActive ? "rgba(13, 13, 16, 0.16)" : undefined,
      shadowBlur: isActive ? 8 : 0,
      shadowOffsetY: isActive ? 2 : 0,
    });

    ctx.font = makeFont(600, 8.5, false);
    const iconSize = 10.5;
    const textW = ctx.measureText(channel.label).width;
    const innerW = iconSize + 3.5 + textW;
    const startX = px + (pillW - innerW) / 2;

    drawChannelGlyph(
      ctx,
      channel.id,
      startX,
      y + (pillH - iconSize) / 2,
      iconSize,
      isActive,
    );
    ctx.fillStyle = isActive ? "#FFFFFF" : "#3F4450";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(channel.label, startX + iconSize + 3.5, y + pillH / 2 + 0.3);

    if (!isActive) {
      drawCircle(ctx, px + pillW - 1.5, y + 1.5, 2.8, "#00897B", "#FFFFFF", 1);
    }
  });

  y += pillH + 10;
  drawHorizontalDivider(ctx, padX, padX + contentW, y, "rgba(0, 0, 0, 0.07)");

  // Active Buyer Thread Row
  y += 10;
  const avatarR = 14;
  const avatarCx = padX + avatarR;
  const avatarCy = y + avatarR;
  drawCircle(ctx, avatarCx, avatarCy, avatarR, "#111215");

  ctx.font = makeFont(600, 11, false);
  ctx.fillStyle = "#FFFFFF";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("S", avatarCx, avatarCy + 0.5);

  // Active channel mini dot on avatar
  const miniCx = avatarCx + 10;
  const miniCy = avatarCy + 10;
  drawCircle(ctx, miniCx, miniCy, 6.8, "#FFFFFF", "rgba(0, 0, 0, 0.08)", 1);
  drawChannelGlyph(ctx, syncedChannel.id, miniCx - 4.5, miniCy - 4.5, 9, false);

  // Timestamp right-aligned
  ctx.font = makeFont(500, 8.8, isKh);
  const tsW = ctx.measureText(s.timestamp).width;
  ctx.fillStyle = "#8A8F9B";
  ctx.textAlign = "right";
  ctx.textBaseline = "middle";
  ctx.fillText(s.timestamp, padX + contentW, y + 9);

  // Handle + Active dot
  const nameX = padX + 36;
  const nameMaxW = padX + contentW - tsW - nameX - 6;
  ctx.font = makeFont(600, 11.5, false);
  ctx.fillStyle = "#0D0D10";
  ctx.textAlign = "left";
  ctx.fillText(truncateText(ctx, s.buyerHandle, nameMaxW), nameX, y + 8);

  drawCircle(ctx, nameX + 3, y + 22, 2.8, "#00897B");
  ctx.font = makeFont(400, 9, isKh);
  ctx.fillStyle = "#646975";
  ctx.fillText(
    truncateText(ctx, s.buyerActive, nameMaxW + 20),
    nameX + 9,
    y + 22,
  );

  // Asked-about context pill
  y += 38;
  ctx.font = makeFont(500, 8.5, isKh);
  const prefixText = `${s.repliedToLabel} · `;
  const prefixW = ctx.measureText(prefixText).width;
  ctx.font = makeFont(600, 8.5, false);
  const prodTagW = ctx.measureText(preset.productName).width;
  const contextPillW = Math.min(contentW * 0.94, prefixW + prodTagW + 18);

  drawRoundedBox(ctx, padX, y, contextPillW, 19, 9.5, {
    fill: "#F7F8FA",
    stroke: "rgba(0, 0, 0, 0.06)",
  });
  ctx.font = makeFont(500, 8.5, isKh);
  ctx.fillStyle = "#646975";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText(prefixText, padX + 9, y + 9.8);
  ctx.font = makeFont(600, 8.5, false);
  ctx.fillStyle = "#1D1D1F";
  ctx.fillText(
    truncateText(ctx, preset.productName, contextPillW - prefixW - 18),
    padX + 9 + prefixW,
    y + 9.8,
  );

  // Incoming Buyer Chat Bubble
  y += 26;
  ctx.font = makeFont(400, 11.2, false);
  const bubbleMaxTextW = 204;
  const buyerLines = wrapText(ctx, preset.buyerMsg, bubbleMaxTextW);
  const buyerLineH = 16;
  let buyerTextMaxW = 0;
  for (const line of buyerLines) {
    buyerTextMaxW = Math.max(buyerTextMaxW, ctx.measureText(line).width);
  }
  const bubbleW = Math.min(228, buyerTextMaxW + 24);
  const bubbleH = buyerLines.length * buyerLineH + 16;

  drawRoundedBox(ctx, padX, y, bubbleW, bubbleH, [16, 16, 16, 5], {
    fill: "#F1F2F6",
  });
  ctx.fillStyle = "#0D0D10";
  ctx.textAlign = "left";
  ctx.textBaseline = "top";
  buyerLines.forEach((line, idx) => {
    ctx.fillText(line, padX + 12, y + 9 + idx * buyerLineH);
  });

  // Live Matched Product Card
  y += bubbleH + 12;
  const cardH = 114;
  drawRoundedBox(ctx, padX, y, contentW, cardH, 16, {
    fill: "#F8F9FB",
    stroke: "rgba(0, 0, 0, 0.08)",
    shadowColor: "rgba(13, 13, 16, 0.04)",
    shadowBlur: 12,
    shadowOffsetY: 4,
  });

  // Card Top Row
  const cardInnerX = padX + 10;
  const cardInnerW = contentW - 20;
  const stockText = isKh ? preset.stockKh : preset.stockEn;
  ctx.font = makeFont(600, 8.8, isKh);
  const stockPillW = Math.min(104, ctx.measureText(stockText).width + 14);
  const stockPillX = cardInnerX + cardInnerW - stockPillW;

  drawRoundedBox(ctx, stockPillX, y + 9, stockPillW, 17, 8.5, {
    fill: "rgba(0, 137, 123, 0.10)",
  });
  ctx.fillStyle = "#00695C";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(
    truncateText(ctx, stockText, stockPillW - 8),
    stockPillX + stockPillW / 2,
    y + 17.8,
  );

  drawCircle(ctx, cardInnerX + 3, y + 17.5, 2.8, "#00897B");
  ctx.font = makeFont(600, 9, isKh);
  ctx.fillStyle = "#4B505C";
  ctx.textAlign = "left";
  ctx.fillText(
    truncateText(ctx, s.catalogMatchedLabel, stockPillX - (cardInnerX + 10) - 6),
    cardInnerX + 10,
    y + 17.8,
  );

  // Card Product Row (Real Photo + Title + Price + Variant)
  const imgY = y + 34;
  drawCoverImage(
    ctx,
    preset.image,
    cardInnerX,
    imgY,
    40,
    40,
    8,
    "#FFFFFF",
    "rgba(0, 0, 0, 0.06)",
  );

  const infoX = cardInnerX + 49;
  const infoMaxW = cardInnerX + cardInnerW - infoX;
  ctx.font = makeFont(600, 10.5, false);
  ctx.fillStyle = "#0D0D10";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText(
    truncateText(ctx, preset.productName, infoMaxW),
    infoX,
    imgY + 12,
  );

  ctx.font = makeFont(700, 9.8, false);
  const priceW = ctx.measureText(preset.price).width;
  ctx.fillStyle = "#0D0D10";
  ctx.fillText(preset.price, infoX, imgY + 28);

  const variantText = ` · ${isKh ? preset.variantKh : preset.variantEn}`;
  ctx.font = makeFont(400, 9.2, isKh);
  ctx.fillStyle = "#646975";
  ctx.fillText(
    truncateText(ctx, variantText, infoMaxW - priceW - 2),
    infoX + priceW + 2,
    imgY + 28,
  );

  // Card Bottom Tag Chips
  drawHorizontalDivider(
    ctx,
    cardInnerX,
    cardInnerX + cardInnerW,
    y + 82,
    "rgba(0, 0, 0, 0.06)",
  );

  const chip1 = isKh ? preset.tagKh : preset.tagEn;
  const chip2 = isKh ? "សួរតម្លៃ · ខ្មែរឡាតាំង" : "Price · Khmeringlish";
  ctx.font = makeFont(500, 8.2, isKh);
  const chip1W = ctx.measureText(chip1).width + 14;
  const chip2W = Math.min(
    cardInnerW - chip1W - 6,
    ctx.measureText(chip2).width + 14,
  );

  drawRoundedBox(ctx, cardInnerX, y + 89, chip1W, 17, 8.5, {
    fill: "#FFFFFF",
    stroke: "rgba(0, 0, 0, 0.07)",
  });
  ctx.fillStyle = "#4B505C";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(chip1, cardInnerX + chip1W / 2, y + 97.8);

  if (chip2W > 24) {
    drawRoundedBox(ctx, cardInnerX + chip1W + 6, y + 89, chip2W, 17, 8.5, {
      fill: "#FFFFFF",
      stroke: "rgba(0, 0, 0, 0.07)",
    });
    ctx.fillText(
      truncateText(ctx, chip2, chip2W - 10),
      cardInnerX + chip1W + 6 + chip2W / 2,
      y + 97.8,
    );
  }

  // Right-Aligned 3-Dot Dark Typing Bubble
  y += cardH + 16;
  ctx.font = makeFont(600, 8.5, isKh);
  ctx.fillStyle = "#646975";
  ctx.textAlign = "right";
  ctx.textBaseline = "top";
  ctx.fillText(s.aiReplyBadge, padX + contentW, y);

  const typingW = 54;
  const typingH = 28;
  const typingX = padX + contentW - typingW;
  const typingY = y + 14;
  drawRoundedBox(ctx, typingX, typingY, typingW, typingH, [16, 16, 5, 16], {
    fill: "#111215",
  });
  const dotOpacities = [0.95, 0.68, 0.42];
  dotOpacities.forEach((alpha, idx) => {
    drawCircle(
      ctx,
      typingX + 16 + idx * 11,
      typingY + typingH / 2,
      3,
      `rgba(255, 255, 255, ${alpha})`,
    );
  });

  // Bottom Status Bar ("Checking your real stock & price...")
  const barY = SCREEN_LOGICAL_H - 54;
  const barH = 34;
  drawRoundedBox(ctx, padX, barY, contentW, barH, 12, {
    fill: "#F6F7F9",
    stroke: "rgba(0, 0, 0, 0.07)",
  });
  drawCircle(ctx, padX + 16, barY + barH / 2, 5.5, "rgba(0, 137, 123, 0.16)");
  drawCircle(ctx, padX + 16, barY + barH / 2, 3.2, "#00897B");

  ctx.font = makeFont(500, 9.8, isKh);
  ctx.fillStyle = "#4B505C";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText(
    truncateText(ctx, s.readingStatus, contentW - 38),
    padX + 28,
    barY + barH / 2 + 0.3,
  );

  return [];
}

// ============================================================================
// Chapter 1 — Spoken Khmer Reply + Interactive Business Switcher
// ============================================================================

function renderChapter1(
  ctx: CanvasRenderingContext2D,
  state: PhoneScreenRenderState,
  preset: BusinessPreset,
): ScreenHitRect[] {
  const s = PHONE_STORY_COPY[state.lang].screen;
  const isKh = state.lang === "kh";
  const padX = 14;
  const contentW = SCREEN_LOGICAL_W - padX * 2; // 252
  const hitRects: ScreenHitRect[] = [];

  ctx.fillStyle = "#FFFFFF";
  ctx.fillRect(0, 0, SCREEN_LOGICAL_W, SCREEN_LOGICAL_H);

  // Compact Thread Header
  let y = 45;
  drawCircle(ctx, padX + 12, y + 12, 12, "#111215");
  ctx.font = makeFont(600, 10, false);
  ctx.fillStyle = "#FFFFFF";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("S", padX + 12, y + 12.5);

  ctx.font = makeFont(600, 8.6, isKh);
  const badgeW = Math.min(98, ctx.measureText(s.channelBadge).width + 16);
  const badgeX = padX + contentW - badgeW;
  drawRoundedBox(ctx, badgeX, y + 3, badgeW, 18, 9, { fill: "#F2F3F6" });
  ctx.fillStyle = "#1D1D1F";
  ctx.textAlign = "center";
  ctx.fillText(
    truncateText(ctx, s.channelBadge, badgeW - 8),
    badgeX + badgeW / 2,
    y + 12.2,
  );

  const handleX = padX + 31;
  const handleMaxW = badgeX - handleX - 6;
  ctx.font = makeFont(600, 11, false);
  ctx.fillStyle = "#0D0D10";
  ctx.textAlign = "left";
  ctx.fillText(truncateText(ctx, s.buyerHandle, handleMaxW), handleX, y + 7);

  ctx.font = makeFont(400, 8.8, isKh);
  ctx.fillStyle = "#646975";
  ctx.fillText(truncateText(ctx, s.buyerActive, handleMaxW), handleX, y + 19);

  y += 30;
  drawHorizontalDivider(ctx, padX, padX + contentW, y, "rgba(0, 0, 0, 0.07)");

  // Compact Buyer Prompt Bubble
  y += 9;
  ctx.font = makeFont(400, 10.5, false);
  const buyerLines = wrapText(ctx, preset.buyerMsg, 206);
  const buyerLineH = 14.5;
  let maxBuyerW = 0;
  for (const line of buyerLines) {
    maxBuyerW = Math.max(maxBuyerW, ctx.measureText(line).width);
  }
  const buyerW = Math.min(228, maxBuyerW + 20);
  const buyerH = buyerLines.length * buyerLineH + 14;
  drawRoundedBox(ctx, padX, y, buyerW, buyerH, [14, 14, 14, 4], {
    fill: "#F1F2F6",
  });
  ctx.fillStyle = "#1D1D1F";
  ctx.textAlign = "left";
  ctx.textBaseline = "top";
  buyerLines.forEach((line, idx) => {
    ctx.fillText(line, padX + 10, y + 7 + idx * buyerLineH);
  });

  // Crisp Saved Catalog Match Card + Interactive Business Pills
  y += buyerH + 11;
  const cardH = 140;
  drawRoundedBox(ctx, padX, y, contentW, cardH, 16, {
    fill: "#FFFFFF",
    stroke: "rgba(0, 0, 0, 0.09)",
    shadowColor: "rgba(13, 13, 16, 0.06)",
    shadowBlur: 16,
    shadowOffsetY: 5,
  });

  const innerX = padX + 10;
  const innerW = contentW - 20;

  // Card header
  const stockText = isKh ? preset.stockKh : preset.stockEn;
  ctx.font = makeFont(600, 9, isKh);
  const stockW = Math.min(102, ctx.measureText(stockText).width + 14);
  const stockX = innerX + innerW - stockW;
  drawRoundedBox(ctx, stockX, y + 10, stockW, 18, 9, {
    fill: "rgba(0, 137, 123, 0.10)",
  });
  ctx.fillStyle = "#00695C";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(
    truncateText(ctx, stockText, stockW - 8),
    stockX + stockW / 2,
    y + 19.2,
  );

  ctx.font = makeFont(600, 9.2, isKh);
  ctx.fillStyle = "#5C606B";
  ctx.textAlign = "left";
  ctx.fillText(
    truncateText(ctx, s.catalogMatchedLabel, stockX - innerX - 6),
    innerX,
    y + 19.2,
  );

  // Product photo + details
  const thumbY = y + 36;
  drawCoverImage(
    ctx,
    preset.image,
    innerX,
    thumbY,
    48,
    48,
    11,
    "#F3F4F6",
    "rgba(0, 0, 0, 0.06)",
  );

  const detailX = innerX + 58;
  const detailW = innerX + innerW - detailX;
  ctx.font = makeFont(600, 11, false);
  ctx.fillStyle = "#0D0D10";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText(truncateText(ctx, preset.productName, detailW), detailX, thumbY + 9);

  ctx.font = makeFont(500, 9.2, isKh);
  ctx.fillStyle = "#7A7F8C";
  ctx.fillText(
    truncateText(ctx, isKh ? preset.variantKh : preset.variantEn, detailW),
    detailX,
    thumbY + 24,
  );

  ctx.font = makeFont(700, 13.5, false);
  ctx.fillStyle = "#0D0D10";
  ctx.fillText(preset.price, detailX, thumbY + 41);

  // Divider above 4 clickable business pills
  drawHorizontalDivider(
    ctx,
    innerX,
    innerX + innerW,
    y + 94,
    "rgba(0, 0, 0, 0.06)",
  );

  // 4 Interactive Business Switcher Pills (Beauty · Tech · Café · Fashion)
  const pillY = y + 103;
  const pillGap = 4;
  const pillW = (innerW - pillGap * 3) / 4;
  const pillH = 25;

  BUSINESS_PRESETS.forEach((item, idx) => {
    const px = innerX + idx * (pillW + pillGap);
    const isSelected = item.id === state.selectedPreset;

    drawRoundedBox(ctx, px, pillY, pillW, pillH, pillH / 2, {
      fill: isSelected ? "#111215" : "#F6F7F9",
      stroke: isSelected ? undefined : "rgba(0, 0, 0, 0.10)",
    });

    const label = isKh ? item.labelKh : item.labelEn;
    ctx.font = makeFont(600, isKh ? 7.8 : 8.8, isKh);
    ctx.fillStyle = isSelected ? "#FFFFFF" : "#454954";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(
      truncateText(ctx, label, pillW - 6),
      px + pillW / 2,
      pillY + pillH / 2 + 0.4,
    );

    hitRects.push({
      x: px - 1,
      y: pillY - 3,
      w: pillW + 2,
      h: pillH + 6,
      action: { type: "selectPreset", presetId: item.id },
    });
  });

  // Bottom-Aligned TokoAI Spoken Khmer Reply Bubble (generous Kantumruy Pro line-height)
  ctx.font = makeFont(400, 10.4, true);
  const khMaxTextW = 214;
  const khLines = wrapText(ctx, preset.aiReplyKh, khMaxTextW);
  const khLineH = 17.5;
  let khMeasuredW = 0;
  for (const line of khLines) {
    khMeasuredW = Math.max(khMeasuredW, ctx.measureText(line).width);
  }
  const replyW = Math.min(238, khMeasuredW + 24);
  const replyH = khLines.length * khLineH + 20;
  const replyX = padX + contentW - replyW;
  const replyY = SCREEN_LOGICAL_H - 22 - replyH;

  ctx.font = makeFont(600, 9, isKh);
  ctx.fillStyle = "#5C606B";
  ctx.textAlign = "right";
  ctx.textBaseline = "bottom";
  ctx.fillText(s.aiReplyBadge, padX + contentW, replyY - 6);

  drawRoundedBox(ctx, replyX, replyY, replyW, replyH, [16, 16, 5, 16], {
    fill: "#111215",
  });

  ctx.font = makeFont(400, 10.4, true);
  ctx.fillStyle = "#FFFFFF";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  khLines.forEach((line, idx) => {
    ctx.fillText(
      line,
      replyX + 12,
      replyY + 11 + idx * khLineH + khLineH * 0.45,
    );
  });

  return hitRects;
}

// ============================================================================
// Chapter 2 — Official Crimson Bakong KHQR Slip
// ============================================================================

function renderChapter2(
  ctx: CanvasRenderingContext2D,
  state: PhoneScreenRenderState,
  preset: BusinessPreset,
): ScreenHitRect[] {
  const s = PHONE_STORY_COPY[state.lang].screen;
  const isKh = state.lang === "kh";
  const hitRects: ScreenHitRect[] = [];

  // Cool silver card stage backdrop
  ctx.fillStyle = "#ECEFF4";
  ctx.fillRect(0, 0, SCREEN_LOGICAL_W, SCREEN_LOGICAL_H);

  // Official KHQR White Slip Card
  const cardX = 12;
  const cardY = 44;
  const cardW = SCREEN_LOGICAL_W - cardX * 2; // 256
  const cardH = 516;
  const cardR = 20;

  drawRoundedBox(ctx, cardX, cardY, cardW, cardH, cardR, {
    fill: "#FFFFFF",
    stroke: "rgba(0, 0, 0, 0.08)",
    shadowColor: "rgba(13, 13, 16, 0.10)",
    shadowBlur: 24,
    shadowOffsetY: 10,
  });

  // Clipped Crimson Red Banner + Signature Right-Corner Diagonal Fold Notch
  const bannerH = 36;
  ctx.save();
  traceRoundedRect(ctx, cardX, cardY, cardW, cardH, cardR);
  ctx.clip();

  ctx.fillStyle = "#E1232E";
  ctx.fillRect(cardX, cardY, cardW, bannerH);

  // Signature diagonal right-corner fold notch
  ctx.beginPath();
  ctx.moveTo(cardX + cardW - 22, cardY + bannerH);
  ctx.lineTo(cardX + cardW, cardY + bannerH);
  ctx.lineTo(cardX + cardW, cardY + bannerH + 18);
  ctx.closePath();
  ctx.fillStyle = "#E1232E";
  ctx.fill();

  drawKhqrWordmark(ctx, cardX + cardW / 2, cardY + bannerH / 2, 15);
  ctx.restore();

  // Re-stroke subtle outer card border cleanly on top of clipped banner
  ctx.save();
  traceRoundedRect(ctx, cardX, cardY, cardW, cardH, cardR);
  ctx.strokeStyle = "rgba(0, 0, 0, 0.08)";
  ctx.lineWidth = 1;
  ctx.stroke();
  ctx.restore();

  // Uppercase Merchant Name + Amount + Order Ref
  const bodyX = cardX + 14;
  const bodyW = cardW - 28; // 228

  ctx.font = makeFont(600, 10.5, false);
  ctx.fillStyle = "#0D0D10";
  ctx.textAlign = "left";
  ctx.textBaseline = "top";
  ctx.fillText(
    truncateText(ctx, preset.shopName, bodyW - 18),
    bodyX,
    cardY + bannerH + 13,
  );

  const amountBaselineY = cardY + bannerH + 46;
  ctx.font = makeFont(700, 19, false);
  ctx.fillStyle = "#0D0D10";
  ctx.textAlign = "left";
  ctx.textBaseline = "alphabetic";
  ctx.fillText(preset.price, bodyX, amountBaselineY);
  const priceW = ctx.measureText(preset.price).width;

  ctx.font = makeFont(600, 9.5, false);
  ctx.fillStyle = "#5C606B";
  ctx.fillText("USD", bodyX + priceW + 4, amountBaselineY);

  const orderRef = isKh ? preset.orderRefKh : preset.orderRefEn;
  const refMaxW = bodyW - priceW - 34;
  ctx.font = makeFont(500, 8.8, isKh);
  ctx.fillStyle = "#7B808E";
  ctx.textAlign = "right";
  ctx.fillText(
    truncateText(ctx, orderRef, refMaxW),
    bodyX + bodyW,
    amountBaselineY,
  );

  // Official Dashed Perforation Line
  const dashY = cardY + bannerH + 59; // 139
  drawHorizontalDivider(
    ctx,
    bodyX,
    bodyX + bodyW,
    dashY,
    "rgba(0, 0, 0, 0.16)",
    true,
  );

  // Status Pill & Interactive CTA Button anchored cleanly to card bottom
  const btnH = 34;
  const btnY = cardY + cardH - 14 - btnH; // 512
  const pillH = 26;
  const pillY = btnY - 8 - pillH; // 478

  // Pixel-Snapped Razor-Sharp KHQR Matrix centered between dashY and pillY
  // 33 modules × 6 logical px = 198 logical px (24 physical px per module at 4x!)
  const qrModule = 6;
  const qrSize = 33 * qrModule; // 198
  const qrX = Math.round((SCREEN_LOGICAL_W - qrSize) / 2);
  const qrY = Math.round(dashY + (pillY - dashY - qrSize) / 2);
  drawKhqrMatrix(ctx, qrX, qrY, qrModule);

  // Status Pill
  drawRoundedBox(ctx, bodyX, pillY, bodyW, pillH, pillH / 2, {
    fill: state.khqrChecked ? "rgba(0, 137, 123, 0.12)" : "#F5F6F8",
    stroke: state.khqrChecked
      ? "rgba(0, 137, 123, 0.30)"
      : "rgba(0, 0, 0, 0.10)",
  });

  const statusText = state.khqrChecked ? s.khqrVerifiedPill : s.khqrPendingPill;
  ctx.font = makeFont(600, 9.4, isKh);
  const clampedStatus = truncateText(ctx, statusText, bodyW - 34);
  const statusTextW = ctx.measureText(clampedStatus).width;
  const iconGap = state.khqrChecked ? 15 : 11;
  const contentStart = bodyX + (bodyW - (iconGap + statusTextW)) / 2;

  if (state.khqrChecked) {
    drawCheckCircleIcon(ctx, contentStart + 5.5, pillY + pillH / 2, 5.5);
  } else {
    drawCircle(ctx, contentStart + 3, pillY + pillH / 2, 3, "#00897B");
  }

  ctx.fillStyle = state.khqrChecked ? "#00695C" : "#3F4450";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText(clampedStatus, contentStart + iconGap, pillY + pillH / 2 + 0.4);

  // Clickable Owner Check Toggle Button
  drawRoundedBox(ctx, bodyX, btnY, bodyW, btnH, 12, {
    fill: state.khqrChecked ? "#F5F6F8" : "#111215",
    stroke: state.khqrChecked ? "rgba(0, 0, 0, 0.12)" : undefined,
  });

  const ctaLabel = state.khqrChecked ? s.khqrResetAction : s.khqrCheckAction;
  ctx.font = makeFont(600, 10, isKh);
  ctx.fillStyle = state.khqrChecked ? "#1D1D1F" : "#FFFFFF";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(
    truncateText(ctx, ctaLabel, bodyW - 18),
    bodyX + bodyW / 2,
    btnY + btnH / 2 + 0.4,
  );

  hitRects.push({
    x: bodyX - 2,
    y: btnY - 2,
    w: bodyW + 4,
    h: btnH + 4,
    action: { type: "toggleKhqrCheck" },
  });

  // Truthful Preview Note below card
  ctx.font = makeFont(500, isKh ? 7.8 : 8.2, isKh);
  ctx.fillStyle = "#646975";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(
    truncateText(ctx, s.khqrHonestyNote, SCREEN_LOGICAL_W - 24),
    SCREEN_LOGICAL_W / 2,
    cardY + cardH + 15,
  );

  return hitRects;
}

// ============================================================================
// Chapter 3 — Obsidian Dark Merchant Inbox & 1-Tap AI Pause Takeover
// ============================================================================

function renderChapter3(
  ctx: CanvasRenderingContext2D,
  state: PhoneScreenRenderState,
  preset: BusinessPreset,
): ScreenHitRect[] {
  const s = PHONE_STORY_COPY[state.lang].screen;
  const isKh = state.lang === "kh";
  const padX = 14;
  const contentW = SCREEN_LOGICAL_W - padX * 2; // 252
  const hitRects: ScreenHitRect[] = [];

  // Deep OLED Obsidian surface
  ctx.fillStyle = "#111215";
  ctx.fillRect(0, 0, SCREEN_LOGICAL_W, SCREEN_LOGICAL_H);

  // Dark Inbox Header
  let y = 45;
  drawCircle(
    ctx,
    padX + 14,
    y + 14,
    14,
    "#23252D",
    "rgba(255, 255, 255, 0.14)",
    1,
  );
  ctx.font = makeFont(600, 11, false);
  ctx.fillStyle = "#F5F5F7";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("S", padX + 14, y + 14.5);

  ctx.font = makeFont(600, 8.6, isKh);
  const badgeW = Math.min(98, ctx.measureText(s.channelBadge).width + 16);
  const badgeX = padX + contentW - badgeW;
  drawRoundedBox(ctx, badgeX, y + 5, badgeW, 18, 9, {
    fill: "#1C1E24",
    stroke: "rgba(255, 255, 255, 0.10)",
  });
  ctx.fillStyle = "#D6D9E2";
  ctx.textAlign = "center";
  ctx.fillText(
    truncateText(ctx, s.channelBadge, badgeW - 8),
    badgeX + badgeW / 2,
    y + 14.2,
  );

  const titleX = padX + 36;
  const titleMaxW = badgeX - titleX - 6;
  ctx.font = makeFont(600, 11, isKh);
  ctx.fillStyle = "#F5F5F7";
  ctx.textAlign = "left";
  ctx.fillText(truncateText(ctx, s.inboxTitle, titleMaxW), titleX, y + 8);

  ctx.font = makeFont(400, 9.5, false);
  ctx.fillStyle = "#9499A8";
  ctx.fillText(truncateText(ctx, s.buyerHandle, titleMaxW), titleX, y + 22);

  y += 35;
  drawHorizontalDivider(
    ctx,
    padX,
    padX + contentW,
    y,
    "rgba(255, 255, 255, 0.09)",
  );

  // Interactive AI Paused / AI Active Toggle Card
  y += 10;
  const toggleH = 48;
  drawRoundedBox(ctx, padX, y, contentW, toggleH, 16, {
    fill: state.aiPaused
      ? "rgba(239, 68, 68, 0.12)"
      : "rgba(0, 137, 123, 0.14)",
    stroke: state.aiPaused
      ? "rgba(252, 165, 165, 0.30)"
      : "rgba(20, 184, 166, 0.35)",
  });

  // Switch Track (Left = AI Paused / Red, Right = AI Active / Jade)
  const trackW = 36;
  const trackH = 20;
  const trackX = padX + contentW - 12 - trackW;
  const trackY = y + (toggleH - trackH) / 2;
  drawRoundedBox(ctx, trackX, trackY, trackW, trackH, trackH / 2, {
    fill: state.aiPaused ? "rgba(255, 255, 255, 0.20)" : "#00897B",
  });
  const knobCx = state.aiPaused ? trackX + 10 : trackX + trackW - 10;
  drawCircle(ctx, knobCx, trackY + trackH / 2, 8, "#FFFFFF");

  // Status dot + label + hint
  const toggleTextMaxW = trackX - (padX + 12) - 10;
  drawCircle(
    ctx,
    padX + 16,
    y + 16,
    3.5,
    state.aiPaused ? "#F87171" : "#5EEAD4",
  );
  ctx.font = makeFont(600, 10.2, isKh);
  ctx.fillStyle = state.aiPaused ? "#FEE2E2" : "#ECFDF5";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText(
    truncateText(
      ctx,
      state.aiPaused ? s.aiPausedLabel : s.aiActiveLabel,
      toggleTextMaxW - 12,
    ),
    padX + 24,
    y + 16.5,
  );

  ctx.font = makeFont(400, 8.8, isKh);
  ctx.fillStyle = "#9EA4B4";
  ctx.fillText(
    truncateText(ctx, s.pauseToggleHint, toggleTextMaxW),
    padX + 12,
    y + 34,
  );

  hitRects.push({
    x: padX - 2,
    y: y - 2,
    w: contentW + 4,
    h: toggleH + 4,
    action: { type: "toggleAiPaused" },
  });

  // COD Product Chip with Real Product Photo
  y += toggleH + 10;
  const chipH = 52;
  drawRoundedBox(ctx, padX, y, contentW, chipH, 12, {
    fill: "#1A1C22",
    stroke: "rgba(255, 255, 255, 0.08)",
  });

  drawCoverImage(
    ctx,
    preset.image,
    padX + 8,
    y + 8,
    36,
    36,
    8,
    "#252832",
    "rgba(255, 255, 255, 0.08)",
  );

  const chipInfoX = padX + 52;
  const chipInfoRight = padX + contentW - 10;

  ctx.font = makeFont(600, 10, false);
  const priceW = ctx.measureText(preset.price).width;
  ctx.fillStyle = "#D5D8E2";
  ctx.textAlign = "right";
  ctx.textBaseline = "middle";
  ctx.fillText(preset.price, chipInfoRight, y + 18);

  ctx.fillStyle = "#F5F5F7";
  ctx.textAlign = "left";
  ctx.fillText(
    truncateText(ctx, preset.productName, chipInfoRight - chipInfoX - priceW - 6),
    chipInfoX,
    y + 18,
  );

  ctx.font = makeFont(500, 8.6, isKh);
  ctx.fillStyle = "#9EA4B4";
  ctx.fillText(
    truncateText(ctx, s.codChip, chipInfoRight - chipInfoX),
    chipInfoX,
    y + 35,
  );

  // Buyer's Boeung Keng Kang Khmer Confirmation Bubble
  y += chipH + 13;
  ctx.font = makeFont(500, 9, false);
  ctx.fillStyle = "#8E93A2";
  ctx.textAlign = "left";
  ctx.textBaseline = "top";
  ctx.fillText(`${s.buyerHandle} · 2:16 PM`, padX, y);

  y += 14;
  ctx.font = makeFont(400, 10.2, true);
  const confirmLines = wrapText(ctx, preset.buyerConfirmKh, 206);
  const khLineH = 17;
  let confirmMaxW = 0;
  for (const line of confirmLines) {
    confirmMaxW = Math.max(confirmMaxW, ctx.measureText(line).width);
  }
  const confirmW = Math.min(232, confirmMaxW + 24);
  const confirmH = confirmLines.length * khLineH + 18;

  drawRoundedBox(ctx, padX, y, confirmW, confirmH, [16, 16, 16, 5], {
    fill: "#1C1E26",
    stroke: "rgba(255, 255, 255, 0.08)",
  });
  ctx.fillStyle = "#E9ECF4";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  confirmLines.forEach((line, idx) => {
    ctx.fillText(
      line,
      padX + 12,
      y + 10 + idx * khLineH + khLineH * 0.45,
    );
  });

  // Owner's Confirmation Khmer Reply Bubble
  y += confirmH + 12;
  ctx.font = makeFont(500, 9, isKh);
  ctx.fillStyle = "#9499A8";
  ctx.textAlign = "right";
  ctx.textBaseline = "top";
  ctx.fillText(s.ownerReplyTag, padX + contentW, y);

  y += 14;
  ctx.font = makeFont(400, 10.2, true);
  const ownerLines = wrapText(ctx, s.ownerReplyText, 212);
  let ownerMaxW = 0;
  for (const line of ownerLines) {
    ownerMaxW = Math.max(ownerMaxW, ctx.measureText(line).width);
  }
  const ownerW = Math.min(238, ownerMaxW + 24);
  const ownerH = ownerLines.length * khLineH + 18;
  const ownerX = padX + contentW - ownerW;

  drawRoundedBox(ctx, ownerX, y, ownerW, ownerH, [16, 16, 5, 16], {
    fill: "#F5F5F7",
  });
  ctx.fillStyle = "#0D0D10";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ownerLines.forEach((line, idx) => {
    ctx.fillText(
      line,
      ownerX + 12,
      y + 10 + idx * khLineH + khLineH * 0.45,
    );
  });

  // Bottom Dark Reply Composer Bar
  const composerY = SCREEN_LOGICAL_H - 54;
  const composerH = 34;
  drawRoundedBox(ctx, padX, composerY, contentW, composerH, composerH / 2, {
    fill: "#1A1C22",
    stroke: "rgba(255, 255, 255, 0.11)",
  });

  // Send button circle
  const sendR = 12;
  const sendCx = padX + contentW - 5 - sendR;
  const sendCy = composerY + composerH / 2;
  drawCircle(ctx, sendCx, sendCy, sendR, "#F5F5F7");

  ctx.save();
  ctx.strokeStyle = "#0D0D10";
  ctx.lineWidth = 1.65;
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  ctx.beginPath();
  ctx.moveTo(sendCx, sendCy + 4);
  ctx.lineTo(sendCx, sendCy - 4);
  ctx.moveTo(sendCx - 3.3, sendCy - 0.8);
  ctx.lineTo(sendCx, sendCy - 4.1);
  ctx.lineTo(sendCx + 3.3, sendCy - 0.8);
  ctx.stroke();
  ctx.restore();

  ctx.font = makeFont(400, 9.8, isKh);
  ctx.fillStyle = "#8E93A2";
  ctx.textAlign = "left";
  ctx.textBaseline = "middle";
  ctx.fillText(
    truncateText(ctx, s.ownerInputPlaceholder, sendCx - sendR - (padX + 14) - 8),
    padX + 14,
    composerY + composerH / 2 + 0.4,
  );

  return hitRects;
}

// ============================================================================
// Master 4x HiDPI Renderer Entry Point
// ============================================================================

export function renderPhoneScreen(
  ctx: CanvasRenderingContext2D,
  state: PhoneScreenRenderState,
): ScreenHitRect[] {
  const preset =
    BUSINESS_PRESETS.find((item) => item.id === state.selectedPreset) ??
    BUSINESS_PRESETS[0];

  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  // Transparent outer canvas so iPhone rounded bezel corners have zero bleed
  ctx.clearRect(0, 0, SCREEN_CANVAS_W, SCREEN_CANVAS_H);

  // 4x native retina coordinate scaling over logical 280x605 viewport
  ctx.scale(SCREEN_RENDER_SCALE, SCREEN_RENDER_SCALE);

  // Crisp rounded-rectangle display mask matching iPhone 15 Pro bezel radius
  traceRoundedRect(
    ctx,
    0,
    0,
    SCREEN_LOGICAL_W,
    SCREEN_LOGICAL_H,
    SCREEN_CORNER_RADIUS,
  );
  ctx.clip();

  let hitRects: ScreenHitRect[];
  switch (state.activeChapter) {
    case 0:
      hitRects = renderChapter0(ctx, state, preset);
      break;
    case 1:
      hitRects = renderChapter1(ctx, state, preset);
      break;
    case 2:
      hitRects = renderChapter2(ctx, state, preset);
      break;
    case 3:
      hitRects = renderChapter3(ctx, state, preset);
      break;
  }

  // Always layer crisp iOS Status Bar, Dynamic Island & Home Indicator on top
  drawStatusBarAndChrome(ctx, state.activeChapter === 3);

  ctx.restore();
  return hitRects;
}
