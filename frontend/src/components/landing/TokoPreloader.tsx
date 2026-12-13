"use client";

import { useEffect, useRef, useState } from "react";
import { usePrefersReducedMotion } from "./motion-hooks";
import type { LandingLang } from "./types";

interface TokoPreloaderProps {
  /** Real 0..100 GLB load progress from Phone3DWebGL */
  progress: number;
  lang: LandingLang;
}

/**
 * Orange Panda x Premotio tabular rolling counter preloader.
 * Tracks real GLB load progress and exits cleanly within <=650ms (instant on reduced motion).
 */
export function TokoPreloader({ progress, lang }: TokoPreloaderProps) {
  const reducedMotion = usePrefersReducedMotion();
  const [displayPct, setDisplayPct] = useState(0);
  const [exiting, setExiting] = useState(false);
  const [dismissed, setDismissed] = useState(false);
  const startTimeRef = useRef<number>(0);

  useEffect(() => {
    if (reducedMotion) {
      const id = window.requestAnimationFrame(() => setDismissed(true));
      return () => window.cancelAnimationFrame(id);
    }

    startTimeRef.current = performance.now();
    let rafId = 0;

    const tick = (now: number) => {
      const elapsed = now - startTimeRef.current;
      // Smooth floor ramp capped at 580ms so the page is never artificially delayed
      const timeTarget = Math.min(100, (elapsed / 520) * 100);
      const target = Math.max(progress, timeTarget);

      setDisplayPct((prev) => {
        const next = Math.min(100, Math.round(prev + (target - prev) * 0.28 + 1));
        return next;
      });

      if (elapsed >= 580 || (progress >= 100 && elapsed >= 260)) {
        setDisplayPct(100);
        setExiting(true);
        window.setTimeout(() => setDismissed(true), 340);
        return;
      }

      rafId = window.requestAnimationFrame(tick);
    };

    rafId = window.requestAnimationFrame(tick);
    return () => window.cancelAnimationFrame(rafId);
  }, [progress, reducedMotion]);

  if (dismissed) return null;

  const formatted = String(displayPct).padStart(2, "0");

  return (
    <div
      aria-hidden="true"
      className={`fixed inset-0 z-[70] flex flex-col items-center justify-center bg-white text-[#0D0D10] transition-all duration-300 toko-ease ${
        exiting ? "pointer-events-none opacity-0 scale-[1.015]" : "opacity-100 scale-100"
      }`}
    >
      <div className="px-6 text-center">
        <p
          className={`text-[1.85rem] sm:text-[2.6rem] font-bold ${
            lang === "kh"
              ? "font-khmer leading-[1.35] tracking-normal"
              : "font-display leading-[0.96] tracking-[-0.045em]"
          }`}
        >
          <span>{lang === "kh" ? "កំពុងរៀបចំ " : "Loading "}</span>
          <span className="inline-block tabular-nums text-[#00897B]">
            ({formatted})
          </span>
          <span className="block mt-1">
            {lang === "kh" ? "បទពិសោធន៍ TokoAI" : "your AI sales studio"}
          </span>
        </p>
      </div>
    </div>
  );
}
