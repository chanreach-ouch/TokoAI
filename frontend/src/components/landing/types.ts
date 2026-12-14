import type { MutableRefObject } from "react";

export type LandingLang = "en" | "kh";

export type PhoneChapterId = "hero" | "stock" | "khqr" | "takeover";

export type PhoneChapterIndex = 0 | 1 | 2 | 3;

export interface CursorFieldState {
  /** Normalized cursor X in [0..1] across viewport */
  x: number;
  /** Normalized cursor Y in [0..1] across viewport */
  y: number;
  /** Smoothed horizontal pointer velocity */
  vx: number;
  /** Smoothed vertical pointer velocity */
  vy: number;
  /** Whether pointer is actively hovering the stage */
  active: boolean;
}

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

export interface WebGLPhoneStageProps {
  /** Imperative pose ref mutated at 60-120fps without triggering React re-renders */
  poseRef: MutableRefObject<Phone3DPose>;
  /** Optional cursor velocity ref for lenticular specular & micro-tilt reactions */
  cursorRef?: MutableRefObject<CursorFieldState>;
  /** Discrete active chapter (0..3) — only changes on chapter boundary */
  activeChapter: PhoneChapterIndex;
  /** Synced rolling social channel index (0..3) matching Hero headline */
  activeChannelIndex?: number;
  /** Language for the interactive screen mounted on the 3D iPhone display */
  lang: LandingLang;
  /** Compact mobile viewport mode */
  compact?: boolean;
  /** Pauses WebGL rendering when off-screen */
  isVisible?: boolean;
  /** Real GLB model load progress callback (0..100) for the rolling preloader */
  onLoadProgress?: (percent: number) => void;
}
