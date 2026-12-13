"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import dynamic from "next/dynamic";
import Link from "next/link";
import Lenis from "lenis";
import { ArrowDown, ArrowRight, Play, RotateCw, Square } from "lucide-react";
import { PHONE_STORY_COPY } from "./phone-story-data";
import { ScrollRuler } from "./ScrollRuler";
import { CursorFieldCanvas } from "./CursorFieldCanvas";
import { HeroAmbientCards } from "./HeroAmbientCards";
import { usePrefersReducedMotion } from "./motion-hooks";
import type {
  CursorFieldState,
  LandingLang,
  Phone3DPose,
  PhoneChapterIndex,
} from "./types";

const Phone3DWebGL = dynamic(() => import("./Phone3DWebGL"), {
  ssr: false,
  loading: () => (
    <div
      aria-hidden="true"
      className="flex h-full w-full items-center justify-center"
    >
      <div className="h-[500px] w-[254px] rounded-[46px] border border-black/[0.08] bg-white/80 shadow-[0_32px_70px_-24px_rgba(0,0,0,0.16)] backdrop-blur-md" />
    </div>
  ),
});

interface PhoneStoryStageProps {
  lang: LandingLang;
  onDarkThemeChange?: (isDark: boolean) => void;
  onModelProgress?: (percent: number) => void;
}

const CHAPTER_TARGETS: readonly [number, number, number, number] = [
  0.0,
  0.34,
  0.64,
  0.94,
];

const HERO_ROLLING_WORDS: Record<LandingLang, readonly string[]> = {
  en: ["orders", "KHQR", "sales"],
  kh: ["ការបញ្ជាទិញ", "KHQR", "ការលក់"],
};

function clamp(value: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, value));
}

function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t;
}

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
  return t * t * (3 - 2 * t);
}

/** Pure #FFFFFF gallery canvas -> #F3F5F8 cool silver -> #0A0A0C Cinema Obsidian */
function interpolateStageColor(p: number): string {
  const silverMix = smoothstep(0.4, 0.6, p);
  const obsidianMix = smoothstep(0.7, 0.86, p);

  const lightR = lerp(255, 243, silverMix);
  const lightG = lerp(255, 245, silverMix);
  const lightB = lerp(255, 248, silverMix);

  const r = Math.round(lerp(lightR, 10, obsidianMix));
  const g = Math.round(lerp(lightG, 10, obsidianMix));
  const b = Math.round(lerp(lightB, 12, obsidianMix));

  return `rgb(${r}, ${g}, ${b})`;
}

/**
 * Dead-center Hero (Orange Panda depth sandwich) -> Right Glide (Ch 2) ->
 * 360deg Titanium Flip Left into KHQR (Ch 3) -> Right Obsidian Takeover (Ch 4).
 */
function computeDesktopPose(
  p: number,
  stageWidth: number,
  stageHeight: number,
  idleY: number,
  idleRoll: number,
  pointerX: number,
  pointerY: number,
  velX: number,
  velY: number,
): Phone3DPose {
  const shiftX = clamp(stageWidth * 0.215, 195, 276);
  const vhScale = clamp((stageHeight - 190) / 620, 0.78, 1.02);
  const centerToRight = smoothstep(0.05, 0.28, p);
  const flipT = smoothstep(0.38, 0.62, p);
  const moveBackT = smoothstep(0.68, 0.88, p);
  const obsidianMix = smoothstep(0.7, 0.86, p);

  let x = lerp(0, shiftX, centerToRight);
  let y = idleY - 12;
  let rotateY = lerp(-7, -20, centerToRight);
  let rotateX = lerp(4, 4, centerToRight);
  let rotateZ = lerp(-1, 1, centerToRight);
  let scale = lerp(0.96, 1.01, centerToRight) * vhScale;

  if (p >= 0.28 && p < 0.66) {
    x = lerp(shiftX, -shiftX, flipT);
    y = idleY - 14 - Math.sin(flipT * Math.PI) * 16;
    rotateY = lerp(-20, 378, flipT);
    rotateX = lerp(4, 5, flipT) + Math.sin(flipT * Math.PI) * 5;
    rotateZ = lerp(1, -1.5, flipT) - Math.sin(flipT * Math.PI) * 3;
    scale = (1.01 - Math.sin(flipT * Math.PI) * 0.06) * vhScale;
  } else if (p >= 0.66) {
    x = lerp(-shiftX, shiftX, moveBackT);
    y = idleY - 14 - Math.sin(moveBackT * Math.PI) * 10;
    rotateY = lerp(378, 344, moveBackT);
    rotateX = 5;
    rotateZ = lerp(-1.5, 1.2, moveBackT);
    scale = 1.01 * vhScale;
  }

  // Lenticular cursor + pointer-velocity tilt (±6deg)
  const lenticularY = pointerX * 5.2 + clamp(velX * 14, -2.5, 2.5);
  const lenticularX = -pointerY * 3.8 + clamp(-velY * 10, -2.0, 2.0);
  const glareRaw = (((rotateY % 360) + 360) % 360) / 360;

  return {
    x,
    y,
    rotateY: rotateY + lenticularY,
    rotateX: rotateX + lenticularX,
    rotateZ: rotateZ + idleRoll,
    scale,
    obsidianMix,
    glareProgress: clamp(0.25 + glareRaw * 0.65 + pointerX * 0.16, 0, 1),
  };
}

function computeMobilePose(
  p: number,
  idleY: number,
  idleRoll: number,
): Phone3DPose {
  const segA = smoothstep(0.0, 0.34, p);
  const flipT = smoothstep(0.36, 0.64, p);
  const moveBackT = smoothstep(0.68, 0.94, p);
  const obsidianMix = smoothstep(0.7, 0.88, p);

  let rotateY = lerp(-8, -14, segA);
  let rotateX = lerp(4, 3, segA);
  let rotateZ = lerp(-1.2, 0.8, segA);
  let scale = 1.0;

  if (p >= 0.34 && p < 0.66) {
    rotateY = lerp(-14, 372, flipT);
    rotateX = 4 + Math.sin(flipT * Math.PI) * 5;
    rotateZ = lerp(0.8, -1.2, flipT);
    scale = 1.0 - Math.sin(flipT * Math.PI) * 0.06;
  } else if (p >= 0.66) {
    rotateY = lerp(372, 348, moveBackT);
    rotateX = 4;
    rotateZ = lerp(-1.2, 1.0, moveBackT);
    scale = 1.0;
  }

  return {
    x: 0,
    y: idleY * 0.7,
    rotateY,
    rotateX,
    rotateZ: rotateZ + idleRoll * 0.6,
    scale,
    obsidianMix,
    glareProgress: clamp(
      0.35 + ((((rotateY % 360) + 360) % 360) / 360) * 0.5,
      0,
      1,
    ),
  };
}

function getChapterForProgress(p: number): PhoneChapterIndex {
  if (p < 0.22) return 0;
  if (p < 0.5) return 1;
  if (p < 0.76) return 2;
  return 3;
}

function getStoryVisibility(
  p: number,
  index: PhoneChapterIndex,
): { opacity: number; translateY: number } {
  const ranges: readonly [number, number, number, number][] = [
    [-0.1, 0.0, 0.14, 0.23],
    [0.2, 0.29, 0.42, 0.5],
    [0.52, 0.6, 0.71, 0.78],
    [0.76, 0.84, 1.05, 1.2],
  ];
  const [inStart, inEnd, outStart, outEnd] = ranges[index];
  const enter = index === 0 ? 1 : smoothstep(inStart, inEnd, p);
  const exit = index === 3 ? 1 : 1 - smoothstep(outStart, outEnd, p);
  const opacity = clamp(enter * exit, 0, 1);

  let translateY = 0;
  if (enter < 1) {
    translateY = (1 - enter) * 26;
  } else if (exit < 1) {
    translateY = -(1 - exit) * 22;
  }

  return { opacity, translateY };
}

export function PhoneStoryStage({
  lang,
  onDarkThemeChange,
  onModelProgress,
}: PhoneStoryStageProps) {
  const copy = PHONE_STORY_COPY[lang];
  const khClass = lang === "kh" ? "font-khmer leading-relaxed" : "";
  const reducedMotion = usePrefersReducedMotion();

  const outerRef = useRef<HTMLDivElement | null>(null);
  const runwayRef = useRef<HTMLElement | null>(null);
  const stageRef = useRef<HTMLDivElement | null>(null);
  const obsidianRimRef = useRef<HTMLDivElement | null>(null);
  const watermarkRef = useRef<HTMLDivElement | null>(null);
  const heroLayerRef = useRef<HTMLDivElement | null>(null);
  const mobileSectionRef = useRef<HTMLElement | null>(null);
  const storyRefs = useRef<(HTMLDivElement | null)[]>([null, null, null, null]);
  const lenisRef = useRef<Lenis | null>(null);

  // Discrete React state ONLY — zero per-frame React re-renders!
  const [desktopChapter, setDesktopChapter] = useState<PhoneChapterIndex>(0);
  const [isDesktopObsidian, setIsDesktopObsidian] = useState(false);
  const [isHintVisible, setIsHintVisible] = useState(true);
  const [mobileChapter, setMobileChapter] = useState<PhoneChapterIndex>(0);
  const [mobileScreenChapter, setMobileScreenChapter] =
    useState<PhoneChapterIndex>(0);
  const [isMobileObsidian, setIsMobileObsidian] = useState(false);
  const [isAutoTouring, setIsAutoTouring] = useState(false);
  const [stageVisible, setStageVisible] = useState(true);
  const [rollingWordIdx, setRollingWordIdx] = useState(0);

  // Continuous imperative refs (mutated at 60–120fps)
  const desktopPoseRef = useRef<Phone3DPose>(
    computeDesktopPose(0, 1280, 820, 0, 0, 0, 0, 0, 0),
  );
  const mobilePoseRef = useRef<Phone3DPose>(computeMobilePose(0, 0, 0));
  const progressRef = useRef(0);
  const obsidianMixRef = useRef(0);
  const cursorRef = useRef<CursorFieldState>({
    x: 0.5,
    y: 0.5,
    vx: 0,
    vy: 0,
    active: false,
  });

  const targetProgressRef = useRef(0);
  const smoothProgressRef = useRef(0);
  const mobileTargetRef = useRef(0);
  const mobileSmoothRef = useRef(0);
  const pointerTargetRef = useRef({ x: 0.5, y: 0.5, active: false });
  const stageWidthRef = useRef(1280);
  const stageHeightRef = useRef(820);
  const runwayBottomRef = useRef(1000);
  const autoTourRef = useRef(false);

  const lastChapterRef = useRef<PhoneChapterIndex>(0);
  const lastMobileScreenRef = useRef<PhoneChapterIndex>(0);
  const lastDesktopObsRef = useRef(false);
  const lastMobileObsRef = useRef(false);
  const lastHintRef = useRef(true);
  const lastNavDarkRef = useRef(false);

  // Premotio-style inline rolling parenthetical word cadence
  useEffect(() => {
    if (reducedMotion) return;
    const id = window.setInterval(() => {
      setRollingWordIdx((prev) => (prev + 1) % 3);
    }, 3200);
    return () => window.clearInterval(id);
  }, [reducedMotion]);

  // Pause WebGL / canvas ticks when off-screen
  useEffect(() => {
    const el = outerRef.current;
    if (!el || typeof IntersectionObserver === "undefined") return;
    const observer = new IntersectionObserver(
      (entries) => {
        setStageVisible(entries.some((entry) => entry.isIntersecting));
      },
      { rootMargin: "220px 0px 220px 0px" },
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  // Initialize Lenis silky inertial scrolling
  useEffect(() => {
    if (reducedMotion || typeof window === "undefined") return;
    const lenis = new Lenis({
      lerp: 0.085,
      smoothWheel: true,
      autoRaf: false,
    });
    lenisRef.current = lenis;
    return () => {
      lenis.destroy();
      lenisRef.current = null;
    };
  }, [reducedMotion]);

  const scrollToChapter = useCallback(
    (idx: PhoneChapterIndex) => {
      autoTourRef.current = false;
      setIsAutoTouring(false);

      const runway = runwayRef.current;
      if (!runway) return;

      const rect = runway.getBoundingClientRect();
      const sectionTop = window.scrollY + rect.top;
      const maxScroll = Math.max(1, rect.height - window.innerHeight);
      const destY = sectionTop + CHAPTER_TARGETS[idx] * maxScroll;

      if (lenisRef.current && !reducedMotion) {
        lenisRef.current.scrollTo(destY, { duration: 1.15 });
      } else {
        window.scrollTo({
          top: destY,
          behavior: reducedMotion ? "auto" : "smooth",
        });
      }
    },
    [reducedMotion],
  );

  const toggleAutoTour = useCallback(() => {
    if (autoTourRef.current) {
      autoTourRef.current = false;
      setIsAutoTouring(false);
      return;
    }

    const runway = runwayRef.current;
    if (!runway) return;

    const rect = runway.getBoundingClientRect();
    const maxScroll = Math.max(1, rect.height - window.innerHeight);
    const currentP = clamp(-rect.top / maxScroll, 0, 1);

    if (currentP > 0.92) {
      const sectionTop = window.scrollY + rect.top;
      if (lenisRef.current) {
        lenisRef.current.scrollTo(sectionTop, { immediate: true });
      } else {
        window.scrollTo({ top: sectionTop, behavior: "auto" });
      }
    }

    autoTourRef.current = true;
    setIsAutoTouring(true);
  }, []);

  useEffect(() => {
    mobileTargetRef.current = CHAPTER_TARGETS[mobileChapter];
  }, [mobileChapter]);

  useEffect(() => {
    const stopTour = () => {
      if (autoTourRef.current) {
        autoTourRef.current = false;
        setIsAutoTouring(false);
      }
    };
    window.addEventListener("wheel", stopTour, { passive: true });
    window.addEventListener("touchstart", stopTour, { passive: true });
    window.addEventListener("keydown", stopTour, { passive: true });
    return () => {
      window.removeEventListener("wheel", stopTour);
      window.removeEventListener("touchstart", stopTour);
      window.removeEventListener("keydown", stopTour);
    };
  }, []);

  // Single unified 60–120fps imperative loop: Lenis + cursor physics + WebGL poses + DOM chapters
  useEffect(() => {
    let rafId = 0;
    let lastTime = performance.now();

    const readScrollTarget = () => {
      const runway = runwayRef.current;
      if (!runway) return;
      const rect = runway.getBoundingClientRect();
      const vh = window.innerHeight || 800;
      const maxScroll = Math.max(1, rect.height - vh);
      targetProgressRef.current = clamp(-rect.top / maxScroll, 0, 1);
      runwayBottomRef.current = rect.bottom;
      if (stageRef.current) {
        stageWidthRef.current = stageRef.current.clientWidth || 1280;
        stageHeightRef.current = stageRef.current.clientHeight || 820;
      }
    };

    readScrollTarget();
    window.addEventListener("scroll", readScrollTarget, { passive: true });
    window.addEventListener("resize", readScrollTarget, { passive: true });

    const tick = (now: number) => {
      const dt = Math.min(48, now - lastTime);
      lastTime = now;

      lenisRef.current?.raf(now);

      if (autoTourRef.current && runwayRef.current) {
        const rect = runwayRef.current.getBoundingClientRect();
        const maxScroll = Math.max(1, rect.height - window.innerHeight);
        const stepPx = (maxScroll / 11500) * dt;
        const currentTop = -rect.top;
        if (currentTop + stepPx >= maxScroll * 0.96) {
          autoTourRef.current = false;
          setIsAutoTouring(false);
        } else {
          window.scrollBy(0, stepPx);
        }
      }

      readScrollTarget();

      const factor = reducedMotion ? 1 : 1 - Math.pow(0.0012, dt / 1000);
      const desktopLerp = reducedMotion ? 1 : Math.min(0.22, factor * 0.52);

      smoothProgressRef.current +=
        (targetProgressRef.current - smoothProgressRef.current) * desktopLerp;
      mobileSmoothRef.current +=
        (mobileTargetRef.current - mobileSmoothRef.current) * desktopLerp;

      // Smooth cursor position + velocity tracking
      const prevCx = cursorRef.current.x;
      const prevCy = cursorRef.current.y;
      const cLerp = reducedMotion ? 1 : 0.11;
      const nextCx = prevCx + (pointerTargetRef.current.x - prevCx) * cLerp;
      const nextCy = prevCy + (pointerTargetRef.current.y - prevCy) * cLerp;
      cursorRef.current.x = nextCx;
      cursorRef.current.y = nextCy;
      cursorRef.current.vx = (nextCx - prevCx) * (60 / Math.max(16, dt));
      cursorRef.current.vy = (nextCy - prevCy) * (60 / Math.max(16, dt));
      cursorRef.current.active = pointerTargetRef.current.active;

      const normPtrX = (nextCx - 0.5) * 2;
      const normPtrY = (nextCy - 0.5) * 2;

      const idleY = reducedMotion ? 0 : Math.sin(now * 0.0017) * 7.0;
      const idleRoll = reducedMotion ? 0 : Math.cos(now * 0.0013) * 0.8;

      const p = smoothProgressRef.current;
      const mp = mobileSmoothRef.current;

      const nextDesktopPose = computeDesktopPose(
        p,
        stageWidthRef.current,
        stageHeightRef.current,
        idleY,
        idleRoll,
        normPtrX,
        normPtrY,
        cursorRef.current.vx,
        cursorRef.current.vy,
      );
      const nextMobilePose = computeMobilePose(mp, idleY, idleRoll);

      // Imperative writes — zero React re-renders per frame!
      desktopPoseRef.current = nextDesktopPose;
      mobilePoseRef.current = nextMobilePose;
      progressRef.current = p;
      obsidianMixRef.current = nextDesktopPose.obsidianMix;

      if (stageRef.current) {
        stageRef.current.style.backgroundColor = interpolateStageColor(p);
      }
      if (obsidianRimRef.current) {
        obsidianRimRef.current.style.opacity = String(
          nextDesktopPose.obsidianMix,
        );
      }
      if (mobileSectionRef.current) {
        mobileSectionRef.current.style.backgroundColor =
          interpolateStageColor(mp);
      }

      // Monumental bottom TokoAI watermark depth parallax + smooth dissolve
      if (watermarkRef.current) {
        const wmFade = 1 - smoothstep(0.02, 0.17, p);
        const wmShiftY = smoothstep(0.0, 0.2, p) * 56;
        const wmShiftX = -normPtrX * 14;
        watermarkRef.current.style.opacity = wmFade.toFixed(3);
        watermarkRef.current.style.transform = `translate3d(${wmShiftX.toFixed(1)}px, ${wmShiftY.toFixed(1)}px, 0)`;
      }

      // Chapter 0 Hero Corner Frame visibility
      if (heroLayerRef.current) {
        const vis0 = getStoryVisibility(p, 0);
        heroLayerRef.current.style.opacity = vis0.opacity.toFixed(3);
        heroLayerRef.current.style.transform = `translate3d(0, ${vis0.translateY.toFixed(1)}px, 0)`;
        const active0 = vis0.opacity > 0.45;
        heroLayerRef.current.style.pointerEvents = active0 ? "auto" : "none";
        heroLayerRef.current.setAttribute("aria-hidden", active0 ? "false" : "true");
      }

      // Chapters 1..3 Lateral Storytelling Blocks
      for (let i = 1; i < 4; i += 1) {
        const node = storyRefs.current[i];
        if (!node) continue;
        const vis = getStoryVisibility(p, i as PhoneChapterIndex);
        node.style.opacity = vis.opacity.toFixed(3);
        node.style.transform = `translate3d(0, calc(-50% + ${vis.translateY.toFixed(1)}px), 0)`;
        const interactive = vis.opacity > 0.45;
        node.style.pointerEvents = interactive ? "auto" : "none";
        node.setAttribute("aria-hidden", interactive ? "false" : "true");
      }

      // Discrete React transitions ONLY on chapter/theme boundaries
      const nextChapter = getChapterForProgress(p);
      if (nextChapter !== lastChapterRef.current) {
        lastChapterRef.current = nextChapter;
        setDesktopChapter(nextChapter);
      }

      const nextMobileScreen = getChapterForProgress(mp);
      if (nextMobileScreen !== lastMobileScreenRef.current) {
        lastMobileScreenRef.current = nextMobileScreen;
        setMobileScreenChapter(nextMobileScreen);
      }

      const nextDesktopObs = nextDesktopPose.obsidianMix > 0.52;
      if (nextDesktopObs !== lastDesktopObsRef.current) {
        lastDesktopObsRef.current = nextDesktopObs;
        setIsDesktopObsidian(nextDesktopObs);
      }

      const nextMobileObs = nextMobilePose.obsidianMix > 0.52;
      if (nextMobileObs !== lastMobileObsRef.current) {
        lastMobileObsRef.current = nextMobileObs;
        setIsMobileObsidian(nextMobileObs);
      }

      const nextHint = p < 0.08;
      if (nextHint !== lastHintRef.current) {
        lastHintRef.current = nextHint;
        setIsHintVisible(nextHint);
      }

      const isDesktop = window.innerWidth >= 1024;
      const effectiveDark = isDesktop
        ? p >= 0.77 && runwayBottomRef.current > 84
        : mp >= 0.77 && window.scrollY < 760;
      if (effectiveDark !== lastNavDarkRef.current) {
        lastNavDarkRef.current = effectiveDark;
        onDarkThemeChange?.(effectiveDark);
      }

      rafId = window.requestAnimationFrame(tick);
    };

    rafId = window.requestAnimationFrame(tick);
    return () => {
      window.cancelAnimationFrame(rafId);
      window.removeEventListener("scroll", readScrollTarget);
      window.removeEventListener("resize", readScrollTarget);
    };
  }, [onDarkThemeChange, reducedMotion]);

  const handlePointerMove = (e: React.PointerEvent<HTMLDivElement>) => {
    if (reducedMotion) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const nx = clamp((e.clientX - rect.left) / rect.width, 0, 1);
    const ny = clamp((e.clientY - rect.top) / rect.height, 0, 1);
    pointerTargetRef.current = { x: nx, y: ny, active: true };
  };

  const handlePointerLeave = () => {
    pointerTargetRef.current = { x: 0.5, y: 0.5, active: false };
  };

  const heroChapter = copy.chapters[0];
  const lateralChapters = copy.chapters.slice(1);
  const activeMobileCopy = copy.chapters[mobileChapter];
  const rollingWord = HERO_ROLLING_WORDS[lang][rollingWordIdx];

  return (
    <div id="walkthrough" ref={outerRef}>
      {/* ================================================================
          DESKTOP (>= lg): 430vh Orange Panda x Premotio 3D Depth Runway
          ================================================================ */}
      <section
        ref={runwayRef}
        aria-label="Interactive 3D TokoAI sales walkthrough"
        className="hidden lg:block relative h-[430vh]"
      >
        <div
          ref={stageRef}
          onPointerMove={handlePointerMove}
          onPointerLeave={handlePointerLeave}
          className="sticky top-0 h-screen w-full overflow-hidden"
          style={{ backgroundColor: "rgb(255, 255, 255)" }}
        >
          {/* z-0: Cursor-Reactive Swiss Magnetic Vernier Micro-Grid + Lenticular Light Sweep */}
          <CursorFieldCanvas
            cursorRef={cursorRef}
            obsidianMixRef={obsidianMixRef}
            isVisible={stageVisible}
          />

          {/* Subtle Obsidian Studio Rim Light (fades in on Chapter 4) */}
          <div
            ref={obsidianRimRef}
            aria-hidden="true"
            className="pointer-events-none absolute inset-0 z-[1]"
            style={{
              opacity: 0,
              background:
                "radial-gradient(46% 58% at 70% 50%, rgba(255,255,255,0.10) 0%, rgba(255,255,255,0.025) 42%, rgba(10,10,12,0) 74%), radial-gradient(60% 38% at 50% 0%, rgba(255,255,255,0.045) 0%, rgba(10,10,12,0) 65%)",
            }}
          />

          {/* z-[5]: Premotio Floating Depth-of-Field Studio Product Cards (Hero Only) */}
          <HeroAmbientCards
            cursorRef={cursorRef}
            progressRef={progressRef}
            isVisible={stageVisible}
          />

          {/* z-10: Orange Panda Monumental Bottom Horizon Wordmark BEHIND the 3D iPhone */}
          <div
            ref={watermarkRef}
            aria-hidden="true"
            className="pointer-events-none absolute inset-x-0 bottom-[-2.5vh] z-10 flex justify-center overflow-hidden select-none"
          >
            <span className="font-display text-[19vw] font-bold leading-[0.80] tracking-[-0.055em] text-[#0D0D10]/[0.92] whitespace-nowrap">
              TokoAI
            </span>
          </div>

          {/* z-20: Real WebGL iPhone 15 Pro + Hybrid Interactive Screen Layer (IN FRONT of Wordmark!) */}
          <div className="pointer-events-none absolute inset-0 z-20 flex items-center justify-center">
            <Phone3DWebGL
              poseRef={desktopPoseRef}
              cursorRef={cursorRef}
              activeChapter={desktopChapter}
              lang={lang}
              isVisible={stageVisible}
              onLoadProgress={onModelProgress}
            />
          </div>

          {/* Premotio Right-Edge Vernier Scroll Ruler */}
          <ScrollRuler
            progressRef={progressRef}
            obsidianMixRef={obsidianMixRef}
            isVisible={stageVisible}
          />

          {/* z-30: Chapter 0 — Orange Panda x Premotio Corner-Anchored Gallery Hero Frame */}
          <div
            ref={heroLayerRef}
            className="pointer-events-none absolute inset-0 z-30 mx-auto max-w-[1380px] px-8 xl:px-12"
            style={{ opacity: 1, pointerEvents: "auto" }}
          >
            {/* Top-Left Poster Headline */}
            <div className="pointer-events-auto absolute left-8 xl:left-12 top-24 max-w-[440px]">
              <h1
                className={`text-[3.25rem] xl:text-[4.35rem] font-bold ${
                  lang === "kh"
                    ? "font-khmer font-semibold leading-[1.32] tracking-normal"
                    : "font-display leading-[0.90] tracking-[-0.045em]"
                } text-[#0D0D10]`}
              >
                {heroChapter.headlineLines.map((line) => (
                  <span key={line} className="block">
                    {line}
                  </span>
                ))}
                <span className="block text-[#00897B]">
                  <span aria-hidden="true">(</span>
                  <span className="toko-paren-slot px-[0.05em]">
                    <span
                      key={`${lang}-${rollingWord}`}
                      className="toko-paren-roll"
                    >
                      {rollingWord}
                    </span>
                  </span>
                  <span aria-hidden="true">)</span>
                </span>
              </h1>
            </div>

            {/* Top-Right Architectural Utility & CTA Block (Orange Panda precision box) */}
            <div className="pointer-events-auto absolute right-10 xl:right-14 top-24 w-[285px] xl:w-[310px] rounded-[20px] bg-[#0D0D10] p-5 text-white shadow-[0_24px_60px_-24px_rgba(0,0,0,0.35)]">
              <p
                className={`text-[13px] xl:text-[13.5px] text-white/80 ${
                  lang === "kh"
                    ? "font-khmer leading-[1.8]"
                    : "font-medium leading-[1.52]"
                }`}
              >
                {heroChapter.body}
              </p>

              <div className="mt-4 flex flex-col gap-2">
                <Link
                  href="/register"
                  className={`group inline-flex min-h-11 items-center justify-between rounded-full bg-white px-4 text-[13px] font-semibold text-[#0D0D10] transition-all duration-300 toko-ease hover:bg-[#F5F5F7] ${khClass}`}
                >
                  <span>{copy.primaryCta}</span>
                  <ArrowRight
                    size={14}
                    aria-hidden="true"
                    className="transition-transform duration-300 toko-ease group-hover:translate-x-0.5"
                  />
                </Link>
                <button
                  type="button"
                  onClick={toggleAutoTour}
                  className={`inline-flex min-h-10 items-center justify-between rounded-full border border-white/15 bg-white/[0.06] px-4 text-[12.5px] font-medium text-white/90 transition-colors hover:bg-white/[0.12] ${khClass}`}
                >
                  <span>{copy.secondaryCta}</span>
                  {isAutoTouring ? (
                    <Square size={12} aria-hidden="true" />
                  ) : (
                    <Play size={12} aria-hidden="true" />
                  )}
                </button>
              </div>
            </div>

            {/* Subtle Premotio Stepped Micro-Statements framing lower corners */}
            <div className="pointer-events-none absolute left-8 xl:left-12 bottom-28 max-w-[230px]">
              <p
                className={`text-[12px] font-semibold text-[#0D0D10]/75 ${khClass}`}
              >
                {lang === "kh"
                  ? "ឆ្លើយសារខ្មែរធម្មជាតិ ផ្អែកលើស្តុកពិត"
                  : "Natural spoken Khmer replies grounded in real saved stock."}
              </p>
            </div>

            <div className="pointer-events-none absolute right-12 xl:right-16 bottom-28 max-w-[225px] text-right">
              <p
                className={`text-[12px] font-semibold text-[#0D0D10]/75 ${khClass}`}
              >
                {lang === "kh"
                  ? "សន្លឹក KHQR ពិត និងផ្អាក AI ក្នុង ១ ចុច"
                  : "Order-specific KHQR prep with 1-tap owner takeover."}
              </p>
            </div>
          </div>

          {/* z-30: Chapters 2–4 Lateral Editorial Storytelling synchronized to scroll */}
          <div className="pointer-events-none relative z-30 mx-auto h-full max-w-6xl px-8 xl:px-10">
            {lateralChapters.map((chapter) => {
              const isDarkStory = chapter.index === 3;

              return (
                <div
                  key={chapter.id}
                  ref={(el) => {
                    storyRefs.current[chapter.index] = el;
                  }}
                  aria-hidden="true"
                  className={`absolute top-1/2 w-[44%] max-w-[475px] ${
                    chapter.align === "right"
                      ? "right-10 xl:right-12"
                      : "left-8 xl:left-10"
                  }`}
                  style={{
                    opacity: 0,
                    transform: "translate3d(0, calc(-50% + 26px), 0)",
                    pointerEvents: "none",
                  }}
                >
                  <p
                    className={`text-xs font-semibold tracking-[0.04em] tabular-nums ${
                      isDarkStory ? "text-[#8E93A0]" : "text-[#6E6E73]"
                    } ${khClass}`}
                  >
                    {chapter.stepTag}
                  </p>

                  <h2
                    className={`mt-4 text-[3rem] xl:text-[3.95rem] font-bold ${
                      lang === "kh"
                        ? "font-khmer font-semibold leading-[1.34] tracking-normal"
                        : "font-display leading-[0.94] tracking-[-0.044em]"
                    } ${isDarkStory ? "text-[#F5F5F7]" : "text-[#0D0D10]"}`}
                  >
                    {chapter.headlineLines.map((line) => (
                      <span key={line} className="block">
                        {line}
                      </span>
                    ))}
                    <span
                      className={`block ${
                        isDarkStory ? "text-[#5EEAD4]" : "text-[#00897B]"
                      }`}
                    >
                      {chapter.parenAccent}
                    </span>
                  </h2>

                  <p
                    className={`mt-5 max-w-[420px] text-[15px] xl:text-[16.5px] ${
                      lang === "kh"
                        ? "font-khmer leading-[1.85]"
                        : "leading-[1.6]"
                    } ${isDarkStory ? "text-[#A1A5B0]" : "text-[#5C606B]"}`}
                  >
                    {chapter.body}
                  </p>

                  {chapter.index === 3 ? (
                    <div className="mt-7 flex flex-wrap items-center gap-3">
                      <Link
                        href="/register"
                        className={`group inline-flex min-h-12 items-center justify-center gap-2 rounded-full bg-white px-6 text-sm font-semibold text-[#0A0A0C] transition-all duration-300 toko-ease hover:-translate-y-0.5 hover:bg-[#F5F5F7] ${khClass}`}
                      >
                        <span>{copy.primaryCta}</span>
                        <ArrowRight
                          size={15}
                          aria-hidden="true"
                          className="transition-transform duration-300 toko-ease group-hover:translate-x-0.5"
                        />
                      </Link>
                      <a
                        href="#how-it-works"
                        className={`inline-flex min-h-12 items-center justify-center gap-1.5 rounded-full border border-white/15 bg-white/[0.06] px-5 text-sm font-medium text-[#F5F5F7] transition-colors hover:bg-white/[0.12] ${khClass}`}
                      >
                        <ArrowDown size={14} aria-hidden="true" />
                        <span>
                          {lang === "kh" ? "មើលបញ្ជីទំនិញ" : "Explore catalog"}
                        </span>
                      </a>
                    </div>
                  ) : null}

                  <p
                    className={`mt-6 inline-flex items-center gap-2 text-xs font-medium ${
                      isDarkStory ? "text-[#7A7F8C]" : "text-[#86868B]"
                    } ${khClass}`}
                  >
                    <span
                      className={`h-1.5 w-1.5 rounded-full ${
                        isDarkStory ? "bg-[#5EEAD4]" : "bg-[#00897B]"
                      }`}
                      aria-hidden="true"
                    />
                    <span>{chapter.footnote}</span>
                  </p>
                </div>
              );
            })}
          </div>

          {/* Sticky Bottom Chapter Jump & Progress Rail */}
          <div className="pointer-events-none absolute inset-x-0 bottom-5 z-40 flex flex-col items-center gap-2 px-6">
            <div
              className={`pointer-events-auto inline-flex items-center gap-1 rounded-full border p-1 backdrop-blur-xl transition-colors duration-300 ${
                isDesktopObsidian
                  ? "border-white/12 bg-white/[0.07] shadow-[0_10px_30px_-10px_rgba(0,0,0,0.75)]"
                  : "border-black/[0.09] bg-white/85 shadow-[0_12px_32px_-12px_rgba(0,0,0,0.14)]"
              }`}
            >
              {copy.chapters.map((chapter) => {
                const isActive = desktopChapter === chapter.index;
                return (
                  <button
                    key={chapter.id}
                    type="button"
                    aria-current={isActive ? "step" : undefined}
                    onClick={() => scrollToChapter(chapter.index)}
                    className={`min-h-9 rounded-full px-3.5 text-xs font-medium transition-all duration-200 ${khClass} ${
                      isActive
                        ? isDesktopObsidian
                          ? "bg-white text-[#0A0A0C]"
                          : "bg-[#0D0D10] text-white"
                        : isDesktopObsidian
                          ? "text-[#A1A5B0] hover:text-white"
                          : "text-[#6E6E73] hover:text-[#0D0D10]"
                    }`}
                  >
                    <span className="mr-1.5 opacity-60 tabular-nums">
                      0{chapter.index + 1}
                    </span>
                    {chapter.navLabel}
                  </button>
                );
              })}

              <span
                aria-hidden="true"
                className={`mx-1 h-4 w-px ${
                  isDesktopObsidian ? "bg-white/15" : "bg-black/10"
                }`}
              />

              <button
                type="button"
                onClick={toggleAutoTour}
                aria-label={
                  isAutoTouring ? "Pause 3D scroll tour" : "Play 3D scroll tour"
                }
                className={`inline-flex h-9 w-9 items-center justify-center rounded-full transition-colors ${
                  isDesktopObsidian
                    ? "text-white/80 hover:bg-white/10 hover:text-white"
                    : "text-[#0D0D10]/80 hover:bg-black/[0.05] hover:text-[#0D0D10]"
                }`}
              >
                {isAutoTouring ? <Square size={12} /> : <Play size={12} />}
              </button>
            </div>

            <div className="flex items-center gap-3 text-[11px] font-medium">
              <span
                className={`rounded-full px-2.5 py-0.5 backdrop-blur-sm transition-colors duration-300 ${
                  isDesktopObsidian
                    ? "bg-[#0A0A0C]/60 text-[#8E93A0]"
                    : "bg-white/75 text-[#6E6E73]"
                } ${khClass}`}
              >
                {isHintVisible ? copy.scrollHint : copy.previewFootnote}
              </span>
            </div>
          </div>
        </div>
      </section>

      {/* ================================================================
          MOBILE & TABLET (< lg): Bespoke Interactive WebGL 3D Phone Stage
          ================================================================ */}
      <section
        ref={mobileSectionRef}
        aria-label="Interactive 3D TokoAI sales walkthrough"
        className="lg:hidden relative px-4 pt-24 pb-16 transition-colors duration-500"
        style={{ backgroundColor: "rgb(255, 255, 255)" }}
      >
        <div className="mx-auto max-w-xl">
          <div className="text-center">
            <p
              className={`text-xs font-semibold tracking-[0.04em] tabular-nums ${
                isMobileObsidian ? "text-[#8E93A0]" : "text-[#6E6E73]"
              } ${khClass}`}
            >
              {activeMobileCopy.stepTag}
            </p>

            {mobileChapter === 0 ? (
              <h1
                className={`mt-3 text-[2.5rem] sm:text-[3.4rem] font-bold ${
                  lang === "kh"
                    ? "font-khmer font-semibold leading-[1.34] tracking-normal"
                    : "font-display leading-[0.94] tracking-[-0.044em]"
                } text-[#0D0D10]`}
              >
                {activeMobileCopy.headlineLines.join(" ")}{" "}
                <span className="text-[#00897B]">({rollingWord})</span>
              </h1>
            ) : (
              <h2
                className={`mt-3 text-[2.25rem] sm:text-[2.95rem] font-bold ${
                  lang === "kh"
                    ? "font-khmer font-semibold leading-[1.34] tracking-normal"
                    : "font-display leading-[0.98] tracking-[-0.04em]"
                } ${isMobileObsidian ? "text-[#F5F5F7]" : "text-[#0D0D10]"}`}
              >
                {activeMobileCopy.headlineLines.join(" ")}{" "}
                <span
                  className={
                    isMobileObsidian ? "text-[#5EEAD4]" : "text-[#00897B]"
                  }
                >
                  {activeMobileCopy.parenAccent}
                </span>
              </h2>
            )}

            <p
              className={`mx-auto mt-3.5 max-w-md text-sm sm:text-[15px] ${
                lang === "kh" ? "font-khmer leading-[1.85]" : "leading-[1.6]"
              } ${isMobileObsidian ? "text-[#A1A5B0]" : "text-[#5C606B]"}`}
            >
              {activeMobileCopy.body}
            </p>
          </div>

          <div
            role="tablist"
            aria-label="3D walkthrough chapters"
            className={`mt-6 grid grid-cols-2 gap-1.5 rounded-2xl border p-1.5 ${
              isMobileObsidian
                ? "border-white/12 bg-white/[0.06]"
                : "border-black/[0.08] bg-[#F7F7F9]"
            }`}
          >
            {copy.chapters.map((chapter) => {
              const isSelected = mobileChapter === chapter.index;
              return (
                <button
                  key={chapter.id}
                  type="button"
                  role="tab"
                  aria-selected={isSelected}
                  onClick={() => setMobileChapter(chapter.index)}
                  className={`min-h-10 rounded-xl px-3 py-2 text-xs font-medium transition-colors ${khClass} ${
                    isSelected
                      ? isMobileObsidian
                        ? "bg-white text-[#0A0A0C]"
                        : "bg-[#0D0D10] text-white"
                      : isMobileObsidian
                        ? "text-[#A1A5B0] hover:text-white"
                        : "text-[#6E6E73] hover:text-[#0D0D10]"
                  }`}
                >
                  <span className="mr-1 opacity-60 tabular-nums">
                    0{chapter.index + 1}
                  </span>
                  {chapter.navLabel}
                </button>
              );
            })}
          </div>

          {/* Real WebGL Compact 3D iPhone Stage */}
          <div className="relative mx-auto mt-6 h-[560px] w-full max-w-[360px]">
            <Phone3DWebGL
              poseRef={mobilePoseRef}
              activeChapter={mobileScreenChapter}
              lang={lang}
              compact
              isVisible={stageVisible}
              onLoadProgress={onModelProgress}
            />
          </div>

          <div className="mt-6 flex flex-col sm:flex-row items-stretch sm:items-center justify-center gap-3">
            <button
              type="button"
              onClick={() =>
                setMobileChapter(
                  ((mobileChapter + 1) % 4) as PhoneChapterIndex,
                )
              }
              className={`inline-flex min-h-12 items-center justify-center gap-2 rounded-full border px-6 text-sm font-medium transition-colors ${khClass} ${
                isMobileObsidian
                  ? "border-white/15 bg-white/[0.08] text-white hover:bg-white/[0.14]"
                  : "border-black/[0.12] bg-white text-[#0D0D10] hover:bg-black/[0.03]"
              }`}
            >
              <RotateCw size={14} aria-hidden="true" />
              <span>
                {mobileChapter === 1
                  ? copy.replayFlipLabel
                  : lang === "kh"
                    ? "ជំហានបន្ទាប់"
                    : "Next 3D step"}
              </span>
            </button>

            <Link
              href="/register"
              className={`inline-flex min-h-12 items-center justify-center gap-2 rounded-full px-6 text-sm font-semibold transition-colors ${khClass} ${
                isMobileObsidian
                  ? "bg-white text-[#0A0A0C] hover:bg-[#F5F5F7]"
                  : "bg-[#0D0D10] text-white hover:bg-black"
              }`}
            >
              <span>{copy.primaryCta}</span>
              <ArrowRight size={15} aria-hidden="true" />
            </Link>
          </div>

          <p
            className={`mt-5 text-center text-xs ${
              isMobileObsidian ? "text-[#7A7F8C]" : "text-[#86868B]"
            } ${khClass}`}
          >
            {copy.previewFootnote}
          </p>
        </div>
      </section>
    </div>
  );
}
