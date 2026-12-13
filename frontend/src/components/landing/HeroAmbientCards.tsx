"use client";

import { useEffect, useRef } from "react";
import type { CSSProperties, MutableRefObject } from "react";
import Image from "next/image";
import { usePrefersReducedMotion } from "./motion-hooks";
import type { CursorFieldState } from "./types";

export interface HeroAmbientCardsProps {
  cursorRef: MutableRefObject<CursorFieldState>;
  progressRef: MutableRefObject<number>;
  isVisible: boolean;
}

interface AmbientCardSpec {
  id: string;
  src: string;
  /** Outer gallery margin anchor — kept strictly clear of headline, utility block, and center 3D iPhone */
  positionStyle: CSSProperties;
  sizeClass: string;
  /** Pre-set static depth-of-field blur (0px..2.4px) — never mutated at runtime */
  blurPx: number;
  baseOpacity: number;
  /** Parallax shift amplitude in px (higher for foreground/near tier) */
  parallaxPx: number;
  /** Radial repulsion amplitude in px when cursor glides nearby */
  repelPx: number;
  /** Outward drift vector during scroll dissolve (progress 0.00 -> 0.16) */
  exitX: number;
  exitY: number;
  /** Gentle resting tilt & organic float parameters */
  baseRotateZ: number;
  baseRotateY: number;
  floatAmpY: number;
  floatAmpX: number;
  floatSpeed: number;
  phase: number;
}

const AMBIENT_CARDS: readonly AmbientCardSpec[] = [
  {
    id: "hero-card-tee",
    src: "/images/landing/streetwear-tee.png",
    // Upper-mid left margin (cleanly below top-left headline, far left of center phone)
    positionStyle: {
      left: "clamp(18px, 2.8vw, 54px)",
      top: "47%",
    },
    sizeClass: "w-[112px] xl:w-[128px]",
    blurPx: 1.1,
    baseOpacity: 0.9,
    parallaxPx: 14,
    repelPx: 18,
    exitX: -72,
    exitY: -16,
    baseRotateZ: -4.2,
    baseRotateY: 6,
    floatAmpY: 6.5,
    floatAmpX: 2.6,
    floatSpeed: 0.00105,
    phase: 0.4,
  },
  {
    id: "hero-card-tote",
    src: "/images/landing/canvas-tote.png",
    // Lower-left gallery corner (near foreground tier — razor crisp)
    positionStyle: {
      left: "clamp(54px, 8.2vw, 146px)",
      bottom: "7.5%",
    },
    sizeClass: "w-[124px] xl:w-[144px]",
    blurPx: 0,
    baseOpacity: 0.98,
    parallaxPx: 23,
    repelPx: 26,
    exitX: -84,
    exitY: 28,
    baseRotateZ: 3.1,
    baseRotateY: 8,
    floatAmpY: 7.5,
    floatAmpX: 3.2,
    floatSpeed: 0.00092,
    phase: 2.1,
  },
  {
    id: "hero-card-jacket",
    src: "/images/landing/work-jacket.png",
    // Upper-mid right margin (below top-right utility block, left of right vernier ruler)
    positionStyle: {
      right: "clamp(52px, 4.4vw, 84px)",
      top: "32%",
    },
    sizeClass: "w-[100px] xl:w-[116px]",
    blurPx: 2.3,
    baseOpacity: 0.78,
    parallaxPx: 8,
    repelPx: 12,
    exitX: 66,
    exitY: -22,
    baseRotateZ: 4.4,
    baseRotateY: -7,
    floatAmpY: 5.2,
    floatAmpX: 2.2,
    floatSpeed: 0.00084,
    phase: 3.7,
  },
  {
    id: "hero-card-denim",
    src: "/images/landing/relaxed-denim.png",
    // Mid-right gallery flank (near foreground tier — razor crisp)
    positionStyle: {
      right: "clamp(96px, 9.6vw, 174px)",
      top: "54%",
    },
    sizeClass: "w-[120px] xl:w-[138px]",
    blurPx: 0,
    baseOpacity: 0.98,
    parallaxPx: 21,
    repelPx: 25,
    exitX: 82,
    exitY: 12,
    baseRotateZ: -2.8,
    baseRotateY: -8,
    floatAmpY: 7.2,
    floatAmpX: 2.9,
    floatSpeed: 0.00112,
    phase: 5.0,
  },
  {
    id: "hero-card-sneaker",
    src: "/images/landing/minimal-sneaker.png",
    // Lower-right edge (mid depth tier)
    positionStyle: {
      right: "clamp(48px, 4.1vw, 78px)",
      bottom: "6.5%",
    },
    sizeClass: "w-[110px] xl:w-[126px]",
    blurPx: 1.25,
    baseOpacity: 0.88,
    parallaxPx: 13,
    repelPx: 17,
    exitX: 74,
    exitY: 30,
    baseRotateZ: 2.6,
    baseRotateY: -5,
    floatAmpY: 6.0,
    floatAmpX: 2.5,
    floatSpeed: 0.00098,
    phase: 1.3,
  },
];

const REPULSION_RADIUS = 270;
const DISSOLVE_END_PROGRESS = 0.16;

function clamp(value: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, value));
}

function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = clamp((x - edge0) / (edge1 - edge0), 0, 1);
  return t * t * (3 - 2 * t);
}

/**
 * Premotio-inspired floating depth-of-field studio product cards framing the Hero margins.
 * Animated via a single imperative requestAnimationFrame loop (0 React re-renders per frame)
 * with cursor parallax, soft radial repulsion, and clean scroll dissolve (0.00 -> 0.16).
 */
export function HeroAmbientCards({
  cursorRef,
  progressRef,
  isVisible,
}: HeroAmbientCardsProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const cardRefs = useRef<(HTMLDivElement | null)[]>([]);
  const reducedMotion = usePrefersReducedMotion();

  useEffect(() => {
    if (!isVisible) return;
    const container = containerRef.current;
    if (!container) return;

    let rafId = 0;
    let stageW = Math.max(1, container.clientWidth);
    let stageH = Math.max(1, container.clientHeight);
    let lastTime = performance.now();
    let wasFullyDissolved = false;

    // Cached card anchor centers (measured only on mount/resize — zero layout thrash in RAF)
    const anchorX = new Float32Array(AMBIENT_CARDS.length);
    const anchorY = new Float32Array(AMBIENT_CARDS.length);

    // Per-card damped repulsion offsets
    const repelX = new Float32Array(AMBIENT_CARDS.length);
    const repelY = new Float32Array(AMBIENT_CARDS.length);

    // Damped normalized cursor coordinates
    let smoothNx = 0;
    let smoothNy = 0;
    let smoothActive = 0;

    const measureAnchors = () => {
      stageW = Math.max(1, container.clientWidth);
      stageH = Math.max(1, container.clientHeight);
      for (let i = 0; i < AMBIENT_CARDS.length; i += 1) {
        const el = cardRefs.current[i];
        if (!el) continue;
        anchorX[i] = el.offsetLeft + el.offsetWidth * 0.5;
        anchorY[i] = el.offsetTop + el.offsetHeight * 0.5;
      }
    };

    measureAnchors();
    const ro = new ResizeObserver(measureAnchors);
    ro.observe(container);

    const tick = (now: number) => {
      const dt = Math.min(48, Math.max(1, now - lastTime));
      lastTime = now;

      const progress = clamp(progressRef.current, 0, 1);
      const dissolve = smoothstep(0, DISSOLVE_END_PROGRESS, progress);
      const isDissolved = dissolve >= 0.999;

      if (isDissolved) {
        if (!wasFullyDissolved) {
          wasFullyDissolved = true;
          for (let i = 0; i < AMBIENT_CARDS.length; i += 1) {
            const el = cardRefs.current[i];
            if (!el) continue;
            el.style.opacity = "0";
            el.style.visibility = "hidden";
          }
        }
        rafId = window.requestAnimationFrame(tick);
        return;
      }

      if (wasFullyDissolved) {
        wasFullyDissolved = false;
        for (let i = 0; i < AMBIENT_CARDS.length; i += 1) {
          const el = cardRefs.current[i];
          if (!el) continue;
          el.style.visibility = "visible";
        }
      }

      const cursor = cursorRef.current;
      const cursorEase = 1 - Math.exp(-dt * 0.0085);
      const repelEase = 1 - Math.exp(-dt * 0.0105);

      const targetNx = cursor.active ? clamp(cursor.x * 2 - 1, -1, 1) : 0;
      const targetNy = cursor.active ? clamp(cursor.y * 2 - 1, -1, 1) : 0;
      const targetActive = cursor.active ? 1 : 0;

      smoothNx += (targetNx - smoothNx) * cursorEase;
      smoothNy += (targetNy - smoothNy) * cursorEase;
      smoothActive += (targetActive - smoothActive) * cursorEase;

      const cursorPxX = clamp(cursor.x, 0, 1) * stageW;
      const cursorPxY = clamp(cursor.y, 0, 1) * stageH;
      const visibilityScale = 1 - dissolve;

      for (let i = 0; i < AMBIENT_CARDS.length; i += 1) {
        const el = cardRefs.current[i];
        if (!el) continue;
        const spec = AMBIENT_CARDS[i];

        let floatX = 0;
        let floatY = 0;
        let floatRotZ = 0;
        let floatRotY = 0;
        let parallaxOffsetX = 0;
        let parallaxOffsetY = 0;

        if (!reducedMotion) {
          const t = now * spec.floatSpeed + spec.phase;
          floatY = Math.sin(t) * spec.floatAmpY;
          floatX = Math.cos(t * 0.78) * spec.floatAmpX;
          floatRotZ = Math.sin(t * 0.65) * 1.15;
          floatRotY = Math.cos(t * 0.55) * 3.2;

          parallaxOffsetX = -smoothNx * spec.parallaxPx * smoothActive;
          parallaxOffsetY = -smoothNy * spec.parallaxPx * 0.72 * smoothActive;

          // Soft radial magnetic repulsion when cursor passes near card anchor
          let targetRepelX = 0;
          let targetRepelY = 0;
          if (cursor.active) {
            const dx = anchorX[i] - cursorPxX;
            const dy = anchorY[i] - cursorPxY;
            const distSq = dx * dx + dy * dy;
            if (distSq > 1 && distSq < REPULSION_RADIUS * REPULSION_RADIUS) {
              const dist = Math.sqrt(distSq);
              const u = 1 - dist / REPULSION_RADIUS;
              const push = u * u * spec.repelPx;
              targetRepelX = (dx / dist) * push;
              targetRepelY = (dy / dist) * push;
            }
          }

          repelX[i] += (targetRepelX - repelX[i]) * repelEase;
          repelY[i] += (targetRepelY - repelY[i]) * repelEase;
        }

        const totalX =
          floatX + parallaxOffsetX + repelX[i] + spec.exitX * dissolve;
        const totalY =
          floatY + parallaxOffsetY + repelY[i] + spec.exitY * dissolve;
        const rotZ =
          spec.baseRotateZ +
          floatRotZ +
          repelX[i] * 0.14 +
          (spec.exitX > 0 ? 5 : -5) * dissolve;
        const rotY =
          spec.baseRotateY +
          floatRotY +
          smoothNx * 4.5 * smoothActive +
          repelX[i] * 0.22;
        const rotX = -smoothNy * 3.5 * smoothActive - repelY[i] * 0.14;
        const scale = 1 - dissolve * 0.1;
        const opacity = spec.baseOpacity * visibilityScale;

        el.style.opacity = opacity.toFixed(3);
        el.style.transform = `perspective(900px) translate3d(${totalX.toFixed(2)}px, ${totalY.toFixed(2)}px, 0) rotateY(${rotY.toFixed(2)}deg) rotateX(${rotX.toFixed(2)}deg) rotateZ(${rotZ.toFixed(2)}deg) scale(${scale.toFixed(3)})`;
      }

      rafId = window.requestAnimationFrame(tick);
    };

    rafId = window.requestAnimationFrame(tick);

    return () => {
      window.cancelAnimationFrame(rafId);
      ro.disconnect();
    };
  }, [cursorRef, isVisible, progressRef, reducedMotion]);

  return (
    <div
      ref={containerRef}
      aria-hidden="true"
      className="pointer-events-none absolute inset-0 z-[5] hidden lg:block overflow-hidden"
    >
      {AMBIENT_CARDS.map((card, index) => (
        <div
          key={card.id}
          ref={(el) => {
            cardRefs.current[index] = el;
          }}
          className={`absolute will-change-transform ${card.sizeClass}`}
          style={{
            ...card.positionStyle,
            opacity: card.baseOpacity,
            transform: `perspective(900px) rotateY(${card.baseRotateY}deg) rotateZ(${card.baseRotateZ}deg)`,
          }}
        >
          <div
            className="rounded-[18px] border border-black/[0.06] bg-white p-2 shadow-[0_24px_50px_-24px_rgba(13,13,16,0.18)]"
            style={
              card.blurPx > 0
                ? { filter: `blur(${card.blurPx}px)` }
                : undefined
            }
          >
            <div className="relative aspect-square w-full overflow-hidden rounded-[12px] bg-[#F5F5F7]">
              <Image
                src={card.src}
                alt=""
                fill
                unoptimized
                sizes="160px"
                className="object-cover"
              />
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
