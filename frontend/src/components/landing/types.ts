export type LandingLang = "en" | "kh";

export type PhoneChapterId = "hero" | "stock" | "khqr" | "takeover";

export type PhoneChapterIndex = 0 | 1 | 2 | 3;

export interface Phone3DPose {
  /** Horizontal offset in pixels (desktop stage coordinates) */
  x: number;
  /** Vertical offset in pixels (combined with idle float) */
  y: number;
  /** 3D Y-axis rotation in degrees (sweeps 360deg during flip) */
  rotateY: number;
  /** 3D X-axis pitch in degrees */
  rotateX: number;
  /** 3D Z-axis roll in degrees */
  rotateZ: number;
  /** Scale multiplier */
  scale: number;
  /** 0 = light studio surface, 1 = dark cinema obsidian surface */
  obsidianMix: number;
  /** 0..1 glass glare sweep position */
  glareProgress: number;
}
