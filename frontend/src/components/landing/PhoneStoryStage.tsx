"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { ArrowDown, ArrowRight, Play, RotateCw, Square } from "lucide-react";
import { Phone3DChassis } from "./Phone3DChassis";
import { PhoneAppScreens } from "./PhoneAppScreens";
import { PHONE_STORY_COPY } from "./phone-story-data";
import { usePrefersReducedMotion } from "./motion-hooks";
import type {
  LandingLang,
  Phone3DPose,
  PhoneChapterIndex,
} from "./types";

interface PhoneStoryStageProps {
  lang: LandingLang;
  onDarkThemeChange?: (isDark: boolean) => void;
}

const CHAPTER_TARGETS: readonly [number, number, number, number] = [
  0.0,
  0.34,
  0.64,
  0.94,
];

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

function interpolateStageColor(p: number): string {
  const silverMix = smoothstep(0.42, 0.62, p);
  const obsidianMix = smoothstep(0.7, 0.86, p);

  const lightR = lerp(245, 236, silverMix);
  const lightG = lerp(245, 239, silverMix);
  const lightB = lerp(247, 244, silverMix);

  const r = Math.round(lerp(lightR, 10, obsidianMix));
  const g = Math.round(lerp(lightG, 10, obsidianMix));
  const b = Math.round(lerp(lightB, 12, obsidianMix));

  return `rgb(${r}, ${g}, ${b})`;
}

function computeDesktopPose(
  p: number,
  stageWidth: number,
  stageHeight: number,
  idleY: number,
  idleRoll: number,
  pointerX: number,
  pointerY: number,
): Phone3DPose {
  const shiftX = clamp(stageWidth * 0.215, 195, 272);
  const vhScale = clamp((stageHeight - 190) / 620, 0.78, 1.02);
  const segA = smoothstep(0.0, 0.28, p);
  const flipT = smoothstep(0.38, 0.62, p);
  const moveBackT = smoothstep(0.68, 0.88, p);
  const obsidianMix = smoothstep(0.7, 0.86, p);

  let x = lerp(shiftX * 0.88, shiftX, segA);
  let y = idleY - 18;
  let rotateY = lerp(-13, -20, segA);
  let rotateX = lerp(6, 4, segA);
  let rotateZ = lerp(-2, 1, segA);
  let scale = lerp(1.0, 1.02, segA) * vhScale;

  if (p >= 0.28 && p < 0.66) {
    x = lerp(shiftX, -shiftX, flipT);
    y = idleY - 18 - Math.sin(flipT * Math.PI) * 16;
    rotateY = lerp(-20, 378, flipT);
    rotateX = lerp(4, 5, flipT) + Math.sin(flipT * Math.PI) * 5;
    rotateZ = lerp(1, -1.5, flipT) - Math.sin(flipT * Math.PI) * 3;
    scale = (1.02 - Math.sin(flipT * Math.PI) * 0.06) * vhScale;
  } else if (p >= 0.66) {
    x = lerp(-shiftX, shiftX, moveBackT);
    y = idleY - 18 - Math.sin(moveBackT * Math.PI) * 10;
    rotateY = lerp(378, 344, moveBackT);
    rotateX = 5;
    rotateZ = lerp(-1.5, 1.2, moveBackT);
    scale = 1.02 * vhScale;
  }

  const glareRaw = (((rotateY % 360) + 360) % 360) / 360;

  return {
    x,
    y,
    rotateY: rotateY + pointerX * 4.5,
    rotateX: rotateX - pointerY * 3.2,
    rotateZ: rotateZ + idleRoll,
    scale,
    obsidianMix,
    glareProgress: clamp(0.25 + glareRaw * 0.65 + pointerX * 0.12, 0, 1),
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

  let rotateY = lerp(-10, -14, segA);
  let rotateX = lerp(5, 3, segA);
  let rotateZ = lerp(-1.5, 0.8, segA);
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
    glareProgress: clamp(0.35 + ((((rotateY % 360) + 360) % 360) / 360) * 0.5, 0, 1),
  };
}

function getChapterForProgress(p: number): PhoneChapterIndex {
  if (p < 0.24) return 0;
  if (p < 0.5) return 1;
  if (p < 0.76) return 2;
  return 3;
}

function getStoryVisibility(p: number, index: PhoneChapterIndex): {
  opacity: number;
  translateY: number;
} {
  const ranges: readonly [number, number, number, number][] = [
    [-0.1, 0.0, 0.19, 0.27],
    [0.21, 0.29, 0.42, 0.5],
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
}: PhoneStoryStageProps) {
  const copy = PHONE_STORY_COPY[lang];
  const khClass = lang === "kh" ? "font-khmer leading-relaxed" : "";
  const reducedMotion = usePrefersReducedMotion();

  const runwayRef = useRef<HTMLElement | null>(null);
  const stageRef = useRef<HTMLDivElement | null>(null);

  const [progress, setProgress] = useState(0);
  const [mobileChapter, setMobileChapter] = useState<PhoneChapterIndex>(0);
  const [mobileProgress, setMobileProgress] = useState(0);
  const [isAutoTouring, setIsAutoTouring] = useState(false);

  const [desktopPose, setDesktopPose] = useState<Phone3DPose>(() =>
    computeDesktopPose(0, 1280, 820, 0, 0, 0, 0),
  );
  const [mobilePose, setMobilePose] = useState<Phone3DPose>(() =>
    computeMobilePose(0, 0, 0),
  );

  const targetProgressRef = useRef(0);
  const smoothProgressRef = useRef(0);
  const mobileTargetRef = useRef(0);
  const mobileSmoothRef = useRef(0);
  const pointerTargetRef = useRef({ x: 0, y: 0 });
  const pointerSmoothRef = useRef({ x: 0, y: 0 });
  const stageWidthRef = useRef(1280);
  const stageHeightRef = useRef(820);
  const runwayBottomRef = useRef(1000);
  const autoTourRef = useRef(false);
  const lastDarkRef = useRef(false);

  const scrollToChapter = useCallback((idx: PhoneChapterIndex) => {
    autoTourRef.current = false;
    setIsAutoTouring(false);

    const runway = runwayRef.current;
    if (!runway) return;

    const rect = runway.getBoundingClientRect();
    const sectionTop = window.scrollY + rect.top;
    const maxScroll = Math.max(1, rect.height - window.innerHeight);
    const destY = sectionTop + CHAPTER_TARGETS[idx] * maxScroll;

    window.scrollTo({
      top: destY,
      behavior: reducedMotion ? "auto" : "smooth",
    });
  }, [reducedMotion]);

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
      window.scrollTo({ top: sectionTop, behavior: "auto" });
    }

    autoTourRef.current = true;
    setIsAutoTouring(true);
  }, []);

  // Sync mobile target when user taps a mobile chapter pill
  useEffect(() => {
    mobileTargetRef.current = CHAPTER_TARGETS[mobileChapter];
  }, [mobileChapter]);

  // Cancel auto-tour gracefully if the user manually scrolls or touches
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

  // Main 60fps spring-lerp scroll & 3D animation loop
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

      // Gentle optional auto-scroll tour down the 4 chapters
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

      const factor = reducedMotion ? 1 : 1 - Math.pow(0.0012, dt / 1000);
      const desktopLerp = reducedMotion ? 1 : Math.min(0.22, factor * 0.52);

      smoothProgressRef.current +=
        (targetProgressRef.current - smoothProgressRef.current) * desktopLerp;
      mobileSmoothRef.current +=
        (mobileTargetRef.current - mobileSmoothRef.current) * desktopLerp;

      pointerSmoothRef.current.x +=
        (pointerTargetRef.current.x - pointerSmoothRef.current.x) * 0.08;
      pointerSmoothRef.current.y +=
        (pointerTargetRef.current.y - pointerSmoothRef.current.y) * 0.08;

      const idleY = reducedMotion ? 0 : Math.sin(now * 0.0017) * 7.5;
      const idleRoll = reducedMotion ? 0 : Math.cos(now * 0.0013) * 0.85;

      const p = smoothProgressRef.current;
      const mp = mobileSmoothRef.current;

      setProgress(p);
      setMobileProgress(mp);
      setDesktopPose(
        computeDesktopPose(
          p,
          stageWidthRef.current,
          stageHeightRef.current,
          idleY,
          idleRoll,
          pointerSmoothRef.current.x,
          pointerSmoothRef.current.y,
        ),
      );
      setMobilePose(computeMobilePose(mp, idleY, idleRoll));

      const isDesktop = window.innerWidth >= 1024;
      const effectiveDark = isDesktop
        ? p >= 0.77 && runwayBottomRef.current > 84
        : mp >= 0.77 && window.scrollY < 760;
      if (effectiveDark !== lastDarkRef.current) {
        lastDarkRef.current = effectiveDark;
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
    const nx = ((e.clientX - rect.left) / rect.width) * 2 - 1;
    const ny = ((e.clientY - rect.top) / rect.height) * 2 - 1;
    pointerTargetRef.current = { x: clamp(nx, -1, 1), y: clamp(ny, -1, 1) };
  };

  const handlePointerLeave = () => {
    pointerTargetRef.current = { x: 0, y: 0 };
  };

  const desktopChapter = getChapterForProgress(progress);
  const desktopBg = interpolateStageColor(progress);
  const isDesktopObsidian = desktopPose.obsidianMix > 0.52;

  const mobileBg = interpolateStageColor(mobileProgress);
  const activeMobileScreen = getChapterForProgress(mobileProgress);
  const activeMobileCopy = copy.chapters[mobileChapter];
  const isMobileObsidian = mobilePose.obsidianMix > 0.52;

  return (
    <div id="walkthrough">
      {/* ================================================================
          DESKTOP (>= lg): 430vh Sticky Real-Scroll 3D Phone Runway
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
          style={{ backgroundColor: desktopBg }}
        >
          {/* Subtle architectural studio lighting (light -> obsidian rim) */}
          <div
            aria-hidden="true"
            className="pointer-events-none absolute inset-0"
            style={{
              opacity: 1 - desktopPose.obsidianMix,
              background:
                "radial-gradient(56% 58% at 72% 48%, rgba(255,255,255,0.78) 0%, rgba(255,255,255,0) 70%), radial-gradient(65% 55% at 14% 18%, rgba(255,255,255,0.45) 0%, rgba(255,255,255,0) 62%)",
            }}
          />
          <div
            aria-hidden="true"
            className="pointer-events-none absolute inset-0"
            style={{
              opacity: desktopPose.obsidianMix,
              background:
                "radial-gradient(46% 58% at 70% 50%, rgba(255,255,255,0.10) 0%, rgba(255,255,255,0.025) 42%, rgba(10,10,12,0) 74%), radial-gradient(60% 38% at 50% 0%, rgba(255,255,255,0.045) 0%, rgba(10,10,12,0) 65%)",
            }}
          />

          {/* Centered 3D Titanium Smartphone Layer */}
          <div className="toko-phone-scene pointer-events-none absolute inset-0 z-10 flex items-center justify-center">
            <div className="pointer-events-auto">
              <Phone3DChassis pose={desktopPose}>
                <PhoneAppScreens
                  lang={lang}
                  activeChapter={desktopChapter}
                  obsidianMix={desktopPose.obsidianMix}
                />
              </Phone3DChassis>
            </div>
          </div>

          {/* 4 Editorial Storytelling Chapters synchronized to scroll */}
          <div className="pointer-events-none relative z-20 mx-auto h-full max-w-6xl px-8 xl:px-10">
            {copy.chapters.map((chapter) => {
              const vis = getStoryVisibility(progress, chapter.index);
              const isDarkStory = chapter.index === 3;
              const isInteractive = vis.opacity > 0.45;

              return (
                <div
                  key={chapter.id}
                  aria-hidden={!isInteractive}
                  className={`absolute top-1/2 w-[45%] max-w-[470px] ${
                    chapter.align === "right" ? "right-8 xl:right-10" : "left-8 xl:left-10"
                  } ${isInteractive ? "pointer-events-auto" : "pointer-events-none"}`}
                  style={{
                    opacity: vis.opacity,
                    transform: `translate3d(0, calc(-50% + ${vis.translateY}px), 0)`,
                  }}
                >
                  <p
                    className={`text-xs font-medium tracking-[0.04em] ${
                      isDarkStory ? "text-[#8E93A0]" : "text-[#6E6E73]"
                    } ${khClass}`}
                  >
                    {chapter.stepTag}
                  </p>

                  {chapter.index === 0 ? (
                    <h1
                      className={`mt-4 text-[3.35rem] xl:text-[4.15rem] font-medium ${
                        lang === "kh"
                          ? "font-khmer leading-[1.28] tracking-[-0.01em]"
                          : "leading-[0.98] tracking-[-0.045em]"
                      } text-[#1D1D1F]`}
                    >
                      {chapter.headlineLines.map((line) => (
                        <span key={line} className="block">
                          {line}
                        </span>
                      ))}
                      <span className="block text-[#00897B]">
                        {chapter.parenAccent}
                      </span>
                    </h1>
                  ) : (
                    <h2
                      className={`mt-4 text-[2.85rem] xl:text-[3.55rem] font-medium ${
                        lang === "kh"
                          ? "font-khmer leading-[1.3] tracking-[-0.01em]"
                          : "leading-[1.02] tracking-[-0.04em]"
                      } ${isDarkStory ? "text-[#F5F5F7]" : "text-[#1D1D1F]"}`}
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
                  )}

                  <p
                    className={`mt-5 max-w-[420px] text-[15px] xl:text-[16px] ${
                      lang === "kh"
                        ? "font-khmer leading-[1.85]"
                        : "leading-[1.62]"
                    } ${isDarkStory ? "text-[#A1A5B0]" : "text-[#5C606B]"}`}
                  >
                    {chapter.body}
                  </p>

                  {chapter.index === 0 ? (
                    <div className="mt-7 flex flex-wrap items-center gap-3">
                      <Link
                        href="/register"
                        className={`inline-flex min-h-12 items-center justify-center gap-2 rounded-full bg-[#1D1D1F] px-6 text-sm font-medium text-white shadow-[0_12px_28px_-10px_rgba(0,0,0,0.35)] transition-all duration-300 toko-ease hover:-translate-y-0.5 hover:bg-black ${khClass}`}
                      >
                        <span>{copy.primaryCta}</span>
                        <ArrowRight size={15} aria-hidden="true" />
                      </Link>
                      <button
                        type="button"
                        onClick={toggleAutoTour}
                        className={`inline-flex min-h-12 items-center justify-center gap-2 rounded-full border border-black/[0.12] bg-white/90 px-5 text-sm font-medium text-[#1D1D1F] backdrop-blur-md transition-colors hover:bg-white ${khClass}`}
                      >
                        {isAutoTouring ? (
                          <Square size={13} aria-hidden="true" />
                        ) : (
                          <Play size={13} aria-hidden="true" />
                        )}
                        <span>{copy.secondaryCta}</span>
                      </button>
                    </div>
                  ) : chapter.index === 3 ? (
                    <div className="mt-7 flex flex-wrap items-center gap-3">
                      <Link
                        href="/register"
                        className={`inline-flex min-h-12 items-center justify-center gap-2 rounded-full bg-white px-6 text-sm font-medium text-[#0A0A0C] transition-all duration-300 toko-ease hover:-translate-y-0.5 hover:bg-[#F5F5F7] ${khClass}`}
                      >
                        <span>{copy.primaryCta}</span>
                        <ArrowRight size={15} aria-hidden="true" />
                      </Link>
                      <a
                        href="#how-it-works"
                        className={`inline-flex min-h-12 items-center justify-center gap-1.5 rounded-full border border-white/15 bg-white/[0.06] px-5 text-sm font-medium text-[#F5F5F7] transition-colors hover:bg-white/[0.12] ${khClass}`}
                      >
                        <ArrowDown size={14} aria-hidden="true" />
                        <span>{lang === "kh" ? "មើលបញ្ជីទំនិញ" : "Explore catalog"}</span>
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
                        isDarkStory ? "bg-[#5EEAD4]" : "bg-[#1D1D1F]/40"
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
          <div className="pointer-events-none absolute inset-x-0 bottom-6 z-30 flex flex-col items-center gap-2 px-6">
            <div
              className={`pointer-events-auto inline-flex items-center gap-1 rounded-full border p-1 backdrop-blur-xl transition-colors duration-300 ${
                isDesktopObsidian
                  ? "border-white/12 bg-white/[0.07] shadow-[0_10px_30px_-10px_rgba(0,0,0,0.75)]"
                  : "border-black/[0.08] bg-white/80 shadow-[0_10px_30px_-12px_rgba(0,0,0,0.12)]"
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
                          : "bg-[#1D1D1F] text-white"
                        : isDesktopObsidian
                          ? "text-[#A1A5B0] hover:text-white"
                          : "text-[#6E6E73] hover:text-[#1D1D1F]"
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
                aria-label={isAutoTouring ? "Pause 3D scroll tour" : "Play 3D scroll tour"}
                className={`inline-flex h-9 w-9 items-center justify-center rounded-full transition-colors ${
                  isDesktopObsidian
                    ? "text-white/80 hover:bg-white/10 hover:text-white"
                    : "text-[#1D1D1F]/80 hover:bg-black/[0.05] hover:text-[#1D1D1F]"
                }`}
              >
                {isAutoTouring ? <Square size={12} /> : <Play size={12} />}
              </button>
            </div>

            <div className="flex items-center gap-3 text-[11px] font-medium">
              <span
                className={`transition-colors duration-300 ${
                  isDesktopObsidian ? "text-[#7A7F8C]" : "text-[#86868B]"
                } ${khClass}`}
              >
                {progress < 0.08 ? copy.scrollHint : copy.previewFootnote}
              </span>
            </div>
          </div>
        </div>
      </section>

      {/* ================================================================
          MOBILE & TABLET (< lg): Bespoke Interactive 3D Phone Stage
          ================================================================ */}
      <section
        aria-label="Interactive 3D TokoAI sales walkthrough"
        className="lg:hidden relative px-4 pt-24 pb-16 transition-colors duration-500"
        style={{ backgroundColor: mobileBg }}
      >
        <div className="mx-auto max-w-xl">
          {/* Editorial Story Header for Active Chapter */}
          <div className="text-center">
            <p
              className={`text-xs font-medium tracking-[0.04em] ${
                isMobileObsidian ? "text-[#8E93A0]" : "text-[#6E6E73]"
              } ${khClass}`}
            >
              {activeMobileCopy.stepTag}
            </p>

            {mobileChapter === 0 ? (
              <h1
                className={`mt-3 text-[2.4rem] sm:text-[3.2rem] font-medium ${
                  lang === "kh"
                    ? "font-khmer leading-[1.3] tracking-[-0.01em]"
                    : "leading-[1.02] tracking-[-0.04em]"
                } text-[#1D1D1F]`}
              >
                {activeMobileCopy.headlineLines.join(" ")}{" "}
                <span className="text-[#00897B]">
                  {activeMobileCopy.parenAccent}
                </span>
              </h1>
            ) : (
              <h2
                className={`mt-3 text-[2.15rem] sm:text-[2.8rem] font-medium ${
                  lang === "kh"
                    ? "font-khmer leading-[1.3] tracking-[-0.01em]"
                    : "leading-[1.05] tracking-[-0.035em]"
                } ${isMobileObsidian ? "text-[#F5F5F7]" : "text-[#1D1D1F]"}`}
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

          {/* 4-Step Interactive Chapter Selector (triggers real 3D flip!) */}
          <div
            role="tablist"
            aria-label="3D walkthrough chapters"
            className={`mt-6 grid grid-cols-2 gap-1.5 rounded-2xl border p-1.5 ${
              isMobileObsidian
                ? "border-white/12 bg-white/[0.06]"
                : "border-black/[0.08] bg-white/80"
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
                        : "bg-[#1D1D1F] text-white"
                      : isMobileObsidian
                        ? "text-[#A1A5B0] hover:text-white"
                        : "text-[#6E6E73] hover:text-[#1D1D1F]"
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

          {/* Centered Compact 3D Titanium Smartphone */}
          <div className="toko-phone-scene mt-8 flex justify-center py-2">
            <Phone3DChassis pose={mobilePose} compact>
              <PhoneAppScreens
                lang={lang}
                activeChapter={activeMobileScreen}
                obsidianMix={mobilePose.obsidianMix}
              />
            </Phone3DChassis>
          </div>

          {/* Mobile Quick Flip & Primary CTA */}
          <div className="mt-8 flex flex-col sm:flex-row items-stretch sm:items-center justify-center gap-3">
            <button
              type="button"
              onClick={() =>
                setMobileChapter(((mobileChapter + 1) % 4) as PhoneChapterIndex)
              }
              className={`inline-flex min-h-12 items-center justify-center gap-2 rounded-full border px-6 text-sm font-medium transition-colors ${khClass} ${
                isMobileObsidian
                  ? "border-white/15 bg-white/[0.08] text-white hover:bg-white/[0.14]"
                  : "border-black/[0.12] bg-white text-[#1D1D1F] hover:bg-black/[0.03]"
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
              className={`inline-flex min-h-12 items-center justify-center gap-2 rounded-full px-6 text-sm font-medium transition-colors ${khClass} ${
                isMobileObsidian
                  ? "bg-white text-[#0A0A0C] hover:bg-[#F5F5F7]"
                  : "bg-[#1D1D1F] text-white hover:bg-black"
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
