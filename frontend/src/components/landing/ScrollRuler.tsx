"use client";

import { useEffect, useRef } from "react";
import type { MutableRefObject } from "react";

interface ScrollRulerProps {
  /** Imperative [0..1] scroll progress ref read at 60fps without React re-renders */
  progressRef: MutableRefObject<number>;
  /** Imperative [0..1] obsidian dark-theme mix ref */
  obsidianMixRef: MutableRefObject<number>;
  /** Pauses canvas drawing when off-screen */
  isVisible: boolean;
}

/**
 * Premotio-inspired precision vernier micro-tick ruler along the right viewport edge.
 * Runs imperatively on a HiDPI 2D canvas with zero React re-renders per frame.
 */
export function ScrollRuler({
  progressRef,
  obsidianMixRef,
  isVisible,
}: ScrollRulerProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    if (!isVisible) return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let rafId = 0;
    let lastP = -1;
    let lastObs = -1;
    let width = 18;
    let height = 420;

    const resize = () => {
      const rect = canvas.getBoundingClientRect();
      width = Math.max(16, Math.round(rect.width));
      height = Math.max(180, Math.round(rect.height));
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      lastP = -1;
    };

    resize();
    const ro = new ResizeObserver(resize);
    ro.observe(canvas);

    const draw = () => {
      const p = progressRef.current;
      const obs = obsidianMixRef.current;

      if (Math.abs(p - lastP) > 0.0005 || Math.abs(obs - lastObs) > 0.004) {
        lastP = p;
        lastObs = obs;
        ctx.clearRect(0, 0, width, height);

        const inkR = Math.round(29 + (245 - 29) * obs);
        const inkG = Math.round(29 + (245 - 29) * obs);
        const inkB = Math.round(31 + (247 - 31) * obs);

        const tickCount = 41;
        const padY = 10;
        const span = height - padY * 2;
        const activeY = padY + p * span;

        for (let i = 0; i < tickCount; i += 1) {
          const t = i / (tickCount - 1);
          const y = padY + t * span;
          const isMajor = i % 10 === 0;
          const dist = Math.abs(y - activeY);
          const proximity = Math.max(0, 1 - dist / 46);

          const tickW = (isMajor ? 9 : 4.5) + proximity * 6.5;
          const alpha = (isMajor ? 0.34 : 0.14) + proximity * 0.56;

          ctx.fillStyle = `rgba(${inkR}, ${inkG}, ${inkB}, ${alpha.toFixed(3)})`;
          ctx.fillRect(width - tickW, Math.round(y) - 0.5, tickW, isMajor ? 1.25 : 1);
        }

        // Crisp Bakong Jade active indicator needle
        const accentColor = obs > 0.5 ? "#5EEAD4" : "#00897B";
        ctx.fillStyle = accentColor;
        ctx.fillRect(width - 16, Math.round(activeY) - 1, 16, 2);
      }

      rafId = window.requestAnimationFrame(draw);
    };

    rafId = window.requestAnimationFrame(draw);
    return () => {
      window.cancelAnimationFrame(rafId);
      ro.disconnect();
    };
  }, [isVisible, obsidianMixRef, progressRef]);

  return (
    <div
      aria-hidden="true"
      className="pointer-events-none absolute right-4 xl:right-6 top-1/2 z-30 hidden lg:flex -translate-y-1/2 items-center"
    >
      <canvas
        ref={canvasRef}
        className="h-[360px] xl:h-[420px] w-[18px] block"
      />
    </div>
  );
}
