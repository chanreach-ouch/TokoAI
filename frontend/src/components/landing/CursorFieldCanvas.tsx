"use client";

import { useEffect, useRef } from "react";
import type { MutableRefObject } from "react";
import { usePrefersReducedMotion } from "./motion-hooks";
import type { CursorFieldState } from "./types";

export interface CursorFieldCanvasProps {
  cursorRef: MutableRefObject<CursorFieldState>;
  obsidianMixRef: MutableRefObject<number>;
  isVisible: boolean;
}

const GRID_SPACING = 44;
const LENS_RADIUS = 230;
const LENS_RADIUS_SQ = LENS_RADIUS * LENS_RADIUS;
const FOCAL_JADE_RADIUS = 138;
const SHEEN_RADIUS = 370;

function clamp(value: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, value));
}

function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t;
}

/**
 * Museum-grade Swiss magnetic vernier micro-grid with optical lens cursor warp
 * and lenticular studio light sheen.
 * Runs 100% imperatively on a HiDPI 2D canvas (zero React re-renders per frame)
 * and pauses cleanly when off-screen or when prefers-reduced-motion is active.
 */
export function CursorFieldCanvas({
  cursorRef,
  obsidianMixRef,
  isVisible,
}: CursorFieldCanvasProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const reducedMotion = usePrefersReducedMotion();

  useEffect(() => {
    if (!isVisible) return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let width = 1280;
    let height = 800;
    let dpr = 1;
    let rafId = 0;
    let needsRedraw = true;

    // Damped imperative cursor & theme state (zero per-frame heap allocations)
    let smoothX = 0.5;
    let smoothY = 0.5;
    let smoothVx = 0;
    let smoothVy = 0;
    let smoothActive = 0;
    let lastDrawnObs = -1;
    let lastTime = performance.now();

    const resize = () => {
      const rect = canvas.getBoundingClientRect();
      width = Math.max(1, Math.round(rect.width));
      height = Math.max(1, Math.round(rect.height));
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      needsRedraw = true;
    };

    const drawGridFrame = (
      cx: number,
      cy: number,
      lensStrength: number,
      velX: number,
      velY: number,
      obs: number,
    ) => {
      ctx.clearRect(0, 0, width, height);

      // 1. Lenticular radial ambient light sheen following the cursor
      if (lensStrength > 0.004) {
        const velBoost = Math.min(1, Math.hypot(velX, velY));
        const sheenR = SHEEN_RADIUS + velBoost * 54;
        const sheenX = cx + velX * 18;
        const sheenY = cy + velY * 18;

        const lightWeight = (1 - obs) * lensStrength;
        if (lightWeight > 0.004) {
          const lightGrad = ctx.createRadialGradient(
            sheenX,
            sheenY,
            0,
            sheenX,
            sheenY,
            sheenR,
          );
          lightGrad.addColorStop(
            0,
            `rgba(13, 13, 16, ${(0.025 * lightWeight).toFixed(4)})`,
          );
          lightGrad.addColorStop(
            0.48,
            `rgba(13, 13, 16, ${(0.011 * lightWeight).toFixed(4)})`,
          );
          lightGrad.addColorStop(1, "rgba(13, 13, 16, 0)");
          ctx.fillStyle = lightGrad;
          ctx.fillRect(0, 0, width, height);
        }

        const darkWeight = obs * lensStrength;
        if (darkWeight > 0.004) {
          const darkGrad = ctx.createRadialGradient(
            sheenX,
            sheenY,
            0,
            sheenX,
            sheenY,
            sheenR,
          );
          darkGrad.addColorStop(
            0,
            `rgba(255, 255, 255, ${(0.045 * darkWeight).toFixed(4)})`,
          );
          darkGrad.addColorStop(
            0.45,
            `rgba(255, 255, 255, ${(0.018 * darkWeight).toFixed(4)})`,
          );
          darkGrad.addColorStop(1, "rgba(255, 255, 255, 0)");
          ctx.fillStyle = darkGrad;
          ctx.fillRect(0, 0, width, height);
        }
      }

      // 2. Swiss Magnetic Vernier Micro-Grid (44px centered rhythm)
      const cols = Math.floor(width / GRID_SPACING);
      const rows = Math.floor(height / GRID_SPACING);
      const offsetX = (width - cols * GRID_SPACING) * 0.5;
      const offsetY = (height - rows * GRID_SPACING) * 0.5;

      const baseR = Math.round(lerp(13, 245, obs));
      const baseG = Math.round(lerp(13, 245, obs));
      const baseB = Math.round(lerp(16, 247, obs));
      const baseAlpha = lerp(0.08, 0.09, obs);

      // Bakong Jade (#00897B on white -> #5EEAD4 on Obsidian)
      const jadeR = Math.round(lerp(0, 94, obs));
      const jadeG = Math.round(lerp(137, 234, obs));
      const jadeB = Math.round(lerp(123, 212, obs));

      const hasLens = lensStrength > 0.004;
      const lensMinCol = hasLens
        ? Math.max(0, Math.floor((cx - LENS_RADIUS - offsetX) / GRID_SPACING))
        : -1;
      const lensMaxCol = hasLens
        ? Math.min(cols, Math.ceil((cx + LENS_RADIUS - offsetX) / GRID_SPACING))
        : -2;
      const lensMinRow = hasLens
        ? Math.max(0, Math.floor((cy - LENS_RADIUS - offsetY) / GRID_SPACING))
        : -1;
      const lensMaxRow = hasLens
        ? Math.min(rows, Math.ceil((cy + LENS_RADIUS - offsetY) / GRID_SPACING))
        : -2;

      // Batch pass A: Static background micro-dots outside optical lens
      ctx.fillStyle = `rgba(${baseR}, ${baseG}, ${baseB}, ${baseAlpha.toFixed(3)})`;
      for (let r = 0; r <= rows; r += 1) {
        const gy = offsetY + r * GRID_SPACING;
        const inRowBand = hasLens && r >= lensMinRow && r <= lensMaxRow;

        for (let c = 0; c <= cols; c += 1) {
          const isMajor = c % 4 === 0 && r % 4 === 0;
          if (isMajor) continue;

          const gx = offsetX + c * GRID_SPACING;
          if (inRowBand && c >= lensMinCol && c <= lensMaxCol) {
            const dx = gx - cx;
            const dy = gy - cy;
            if (dx * dx + dy * dy < LENS_RADIUS_SQ) continue;
          }

          ctx.fillRect(gx - 0.85, gy - 0.85, 1.7, 1.7);
        }
      }

      // Batch pass B: Static background vernier crosshairs outside optical lens
      ctx.beginPath();
      ctx.strokeStyle = `rgba(${baseR}, ${baseG}, ${baseB}, ${(baseAlpha * 1.18).toFixed(3)})`;
      ctx.lineWidth = 1;
      for (let r = 0; r <= rows; r += 4) {
        const gy = offsetY + r * GRID_SPACING;
        const inRowBand = hasLens && r >= lensMinRow && r <= lensMaxRow;

        for (let c = 0; c <= cols; c += 4) {
          const gx = offsetX + c * GRID_SPACING;
          if (inRowBand && c >= lensMinCol && c <= lensMaxCol) {
            const dx = gx - cx;
            const dy = gy - cy;
            if (dx * dx + dy * dy < LENS_RADIUS_SQ) continue;
          }

          const arm = 3.2;
          ctx.moveTo(gx - arm, gy);
          ctx.lineTo(gx + arm, gy);
          ctx.moveTo(gx, gy - arm);
          ctx.lineTo(gx, gy + arm);
        }
      }
      ctx.stroke();

      // Pass C: Optical lens warped & focused points within 230px radius
      if (!hasLens) return;

      const velMagnitude = Math.min(1, Math.hypot(velX, velY));
      const maxWarp = (14.5 + velMagnitude * 5.5) * lensStrength;

      for (let r = lensMinRow; r <= lensMaxRow; r += 1) {
        const gy = offsetY + r * GRID_SPACING;
        const dy = gy - cy;
        const dySq = dy * dy;

        for (let c = lensMinCol; c <= lensMaxCol; c += 1) {
          const gx = offsetX + c * GRID_SPACING;
          const dx = gx - cx;
          const distSq = dx * dx + dySq;
          if (distSq >= LENS_RADIUS_SQ) continue;

          const dist = Math.sqrt(distSq);
          const normDist = dist / LENS_RADIUS;
          const u = 1 - normDist;
          const focus = u * u * (3 - 2 * u) * lensStrength;

          // Smooth optical convex lens radial displacement + faint trailing inertia
          let px = gx;
          let py = gy;
          if (dist > 0.5) {
            const radialPush = Math.sin(normDist * Math.PI) * u * maxWarp;
            const invDist = 1 / dist;
            px += dx * invDist * radialPush + velX * focus * 5.5;
            py += dy * invDist * radialPush + velY * focus * 5.5;
          }

          const isMajor = c % 4 === 0 && r % 4 === 0;
          const isInnerFocal = dist < FOCAL_JADE_RADIUS;
          const isSubCrosshair = (c + r) % 2 === 0 && isInnerFocal;

          if (isMajor || isSubCrosshair) {
            const jadeProximity = clamp(1 - dist / FOCAL_JADE_RADIUS, 0, 1);
            const jadeFactor =
              jadeProximity * jadeProximity * (3 - 2 * jadeProximity) * lensStrength;
            const cr = Math.round(lerp(baseR, jadeR, jadeFactor));
            const cg = Math.round(lerp(baseG, jadeG, jadeFactor));
            const cb = Math.round(lerp(baseB, jadeB, jadeFactor));

            const targetAlpha = isMajor
              ? clamp(baseAlpha * 1.18 + focus * 0.145, baseAlpha, 0.24)
              : clamp(baseAlpha + jadeFactor * 0.15, baseAlpha, 0.24);
            const arm = isMajor ? 3.2 + focus * 2.1 : 2.1 + jadeFactor * 1.9;

            ctx.beginPath();
            ctx.strokeStyle = `rgba(${cr}, ${cg}, ${cb}, ${targetAlpha.toFixed(3)})`;
            ctx.lineWidth = 1;
            ctx.moveTo(px - arm, py);
            ctx.lineTo(px + arm, py);
            ctx.moveTo(px, py - arm);
            ctx.lineTo(px, py + arm);
            ctx.stroke();
          } else {
            const dotAlpha = clamp(baseAlpha + focus * 0.14, baseAlpha, 0.23);
            const dotSize = 1.7 + focus * 1.05;
            const half = dotSize * 0.5;
            ctx.fillStyle = `rgba(${baseR}, ${baseG}, ${baseB}, ${dotAlpha.toFixed(3)})`;
            ctx.fillRect(px - half, py - half, dotSize, dotSize);
          }
        }
      }
    };

    resize();
    const ro = new ResizeObserver(() => {
      resize();
      if (reducedMotion) {
        drawGridFrame(0, 0, 0, 0, 0, clamp(obsidianMixRef.current, 0, 1));
      }
    });
    ro.observe(canvas);

    // Under prefers-reduced-motion: render a crisp static architectural grid, no RAF loop
    if (reducedMotion) {
      drawGridFrame(0, 0, 0, 0, 0, clamp(obsidianMixRef.current, 0, 1));
      return () => {
        ro.disconnect();
      };
    }

    const tick = (now: number) => {
      const dt = Math.min(48, Math.max(1, now - lastTime));
      lastTime = now;

      const cursor = cursorRef.current;
      const obs = clamp(obsidianMixRef.current, 0, 1);

      const posEase = 1 - Math.exp(-dt * 0.0115);
      const velEase = 1 - Math.exp(-dt * 0.0095);
      const activeEase = 1 - Math.exp(-dt * (cursor.active ? 0.012 : 0.0065));

      const targetX = clamp(cursor.x, 0, 1);
      const targetY = clamp(cursor.y, 0, 1);
      const targetVx = cursor.active ? Math.tanh(cursor.vx * 0.55) : 0;
      const targetVy = cursor.active ? Math.tanh(cursor.vy * 0.55) : 0;
      const targetActive = cursor.active ? 1 : 0;

      const prevX = smoothX;
      const prevY = smoothY;
      const prevActive = smoothActive;

      smoothX += (targetX - smoothX) * posEase;
      smoothY += (targetY - smoothY) * posEase;
      smoothVx += (targetVx - smoothVx) * velEase;
      smoothVy += (targetVy - smoothVy) * velEase;
      smoothActive += (targetActive - smoothActive) * activeEase;

      const motionDelta =
        Math.abs(smoothX - prevX) +
        Math.abs(smoothY - prevY) +
        Math.abs(smoothActive - prevActive);
      const obsChanged = Math.abs(obs - lastDrawnObs) > 0.0015;
      const isSettledIdle =
        smoothActive < 0.002 &&
        targetActive === 0 &&
        Math.abs(smoothVx) < 0.002 &&
        Math.abs(smoothVy) < 0.002;

      if (needsRedraw || obsChanged || (!isSettledIdle && motionDelta > 0.00005) || smoothActive >= 0.002) {
        lastDrawnObs = obs;
        needsRedraw = false;
        drawGridFrame(
          smoothX * width,
          smoothY * height,
          smoothActive,
          smoothVx,
          smoothVy,
          obs,
        );
      }

      rafId = window.requestAnimationFrame(tick);
    };

    rafId = window.requestAnimationFrame(tick);

    return () => {
      window.cancelAnimationFrame(rafId);
      ro.disconnect();
    };
  }, [cursorRef, isVisible, obsidianMixRef, reducedMotion]);

  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className="pointer-events-none absolute inset-0 z-0 h-full w-full block"
    />
  );
}
