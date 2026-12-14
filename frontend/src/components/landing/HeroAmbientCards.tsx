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
  /** Collision-free right-margin gallery anchor — clear of left headline column, 3D iPhone, and right ScrollRuler */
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
    id: "hero-card-skincare",
    src: "/images/landing/skincare-serum.jpg",
    // Top-right gallery air — Skincare & Beauty (crisp near-mid depth)
    positionStyle: {
      left: "clamp(81%, 82.5%, calc(100% - 180px))",
      top: "16%",
    },
    sizeClass: "w-[102px] xl:w-[116px]",
    blurPx: 0.45,
    baseOpacity: 0.92,
    parallaxPx: 12,
    repelPx: 16,
    exitX: 68,
    exitY: -22,
    baseRotateZ: 3.6,
    baseRotateY: -6,
    floatAmpY: 5.8,
    floatAmpX: 2.4,
    floatSpeed: 0.00096,
    phase: 0.5,
  },
  {
    id: "hero-card-tech",
    src: "/images/landing/wireless-earbuds.jpg",
    // Mid-right studio flank — Electronics & Gadgets (foreground tier, razor sharp)
    positionStyle: {
      left: "clamp(82%, 85.5%, calc(100% - 196px))",
      top: "48%",
    },
    sizeClass: "w-[110px] xl:w-[126px]",
    blurPx: 0,
    baseOpacity: 0.99,
    parallaxPx: 22,
    repelPx: 25,
    exitX: 84,
    exitY: 8,
    baseRotateZ: -2.8,
    baseRotateY: -8,
    floatAmpY: 7.2,
    floatAmpX: 2.9,
    floatSpeed: 0.0011,
    phase: 2.8,
  },
  {
    id: "hero-card-cafe",
    src: "/images/landing/matcha-coffee-box.jpg",
    // Bottom-right gallery air — Food, Café & Bakery
    positionStyle: {
      left: "clamp(81%, 82%, calc(100% - 182px))",
      top: "74%",
    },
    sizeClass: "w-[104px] xl:w-[118px]",
    blurPx: 0.4,
    baseOpacity: 0.94,
    parallaxPx: 15,
    repelPx: 19,
    exitX: 74,
    exitY: 26,
    baseRotateZ: 2.6,
    baseRotateY: -5,
    floatAmpY: 6.2,
    floatAmpX: 2.5,
    floatSpeed: 0.00092,
    phase: 4.9,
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
