"use client";

import type { ReactNode } from "react";
import type { Phone3DPose } from "./types";

export interface Phone3DChassisProps {
  pose: Phone3DPose;
  compact?: boolean;
  children: ReactNode;
}

const TITANIUM_MID_SLICES = [
  {
    id: "bevel-front",
    z: 2.6,
    bg: "linear-gradient(135deg, #747882 0%, #3E4149 28%, #26282F 58%, #5F636E 85%, #34363E 100%)",
    border: "rgba(255, 255, 255, 0.24)",
    buttons: false,
  },
  {
    id: "band-upper",
    z: 1.1,
    bg: "linear-gradient(135deg, #5B5E68 0%, #2F3138 30%, #1D1F25 60%, #4C4F59 86%, #282A31 100%)",
    border: "rgba(255, 255, 255, 0.16)",
    buttons: true,
  },
  {
    id: "band-core-a",
    z: -0.4,
    bg: "linear-gradient(135deg, #4E515A 0%, #272930 34%, #1A1B20 62%, #444750 86%, #24262C 100%)",
    border: "rgba(255, 255, 255, 0.14)",
    buttons: true,
  },
  {
    id: "band-core-b",
    z: -1.9,
    bg: "linear-gradient(135deg, #565963 0%, #2C2E35 30%, #1C1E23 58%, #4A4D57 85%, #26282F 100%)",
    border: "rgba(255, 255, 255, 0.15)",
    buttons: false,
  },
  {
    id: "band-lower",
    z: -3.3,
    bg: "linear-gradient(135deg, #4B4E57 0%, #27292F 32%, #191B20 62%, #42454E 88%, #23252B 100%)",
    border: "rgba(255, 255, 255, 0.14)",
    buttons: false,
  },
  {
    id: "bevel-rear",
    z: -4.4,
    bg: "linear-gradient(135deg, #6B6F79 0%, #373A42 28%, #23252B 58%, #575B66 85%, #30323A 100%)",
    border: "rgba(255, 255, 255, 0.22)",
    buttons: false,
  },
] as const;

function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

export function Phone3DChassis({
  pose,
  compact = false,
  children,
}: Phone3DChassisProps) {
  const obsidian = clamp(pose.obsidianMix, 0, 1);
  const isDarkChrome = obsidian > 0.55;
  const obsidianRimStrength = clamp((obsidian - 0.5) / 0.5, 0, 1);

  // Normalize rotateY to [-180, 180] for realistic specular glare & shadow compression
  const normY = (((pose.rotateY % 360) + 540) % 360) - 180;
  const ryRad = (pose.rotateY * Math.PI) / 180;
  const faceWidthFactor = 0.34 + 0.66 * Math.abs(Math.cos(ryRad));

  // Shadow tracks horizontal x, compresses when phone floats higher (more negative y), and softens in obsidian
  const heightRatio = clamp(1 + pose.y / 85, 0.82, 1.12);
  const shadowScaleX = faceWidthFactor * heightRatio * clamp(pose.scale, 0.78, 1.08);
  const shadowScaleY = clamp(0.84 + pose.y / 110, 0.72, 1.08);
  const shadowOpacity =
    (0.84 - obsidian * 0.32) * (0.76 + 0.24 * faceWidthFactor);

  // Specular glass sheen reacts smoothly to glareProgress and rotateY
  const glareShift =
    (clamp(pose.glareProgress, 0, 1) - 0.5) * 90 + clamp(normY * 0.85, -42, 42);
  const glareOpacity = clamp(
    0.34 + Math.abs(Math.sin(ryRad)) * 0.38 + Math.sin(pose.glareProgress * Math.PI) * 0.14,
    0.26,
    0.78,
  );

  const shellSizeClass = compact
    ? "w-[258px] h-[524px]"
    : "w-[282px] h-[576px] xl:w-[302px] xl:h-[614px]";
  const outerRadiusClass = compact ? "rounded-[42px]" : "rounded-[46px]";
  const innerRadiusClass = compact ? "rounded-[34px]" : "rounded-[38px]";
  const bezelPadClass = compact ? "p-[8px]" : "p-[9px]";

  const chassisTransform = `translate3d(${pose.x.toFixed(2)}px, ${pose.y.toFixed(2)}px, 0) rotateY(${pose.rotateY.toFixed(2)}deg) rotateX(${pose.rotateX.toFixed(2)}deg) rotateZ(${pose.rotateZ.toFixed(2)}deg) scale(${pose.scale.toFixed(4)})`;

  const frontBoxShadow =
    obsidianRimStrength > 0.02
      ? [
          `inset 0 0 0 1px rgba(255, 255, 255, ${(0.22 + obsidianRimStrength * 0.1).toFixed(3)})`,
          "inset 0 1px 2px rgba(255, 255, 255, 0.32)",
          `0 0 0 1px rgba(255, 255, 255, ${(obsidianRimStrength * 0.12).toFixed(3)})`,
          `0 0 34px rgba(226, 232, 240, ${(obsidianRimStrength * 0.11).toFixed(3)})`,
          `0 30px 64px rgba(0, 0, 0, ${(0.34 + obsidianRimStrength * 0.42).toFixed(3)})`,
        ].join(", ")
      : [
          "inset 0 0 0 1px rgba(255, 255, 255, 0.24)",
          "inset 0 1px 2px rgba(255, 255, 255, 0.3)",
          "0 28px 56px -10px rgba(13, 13, 16, 0.24)",
          "0 10px 22px -6px rgba(13, 13, 16, 0.12)",
        ].join(", ");

  const backBoxShadow =
    obsidianRimStrength > 0.02
      ? [
          "inset 0 0 0 1px rgba(255, 255, 255, 0.26)",
          "inset 0 0 26px rgba(0, 0, 0, 0.48)",
          `0 0 30px rgba(226, 232, 240, ${(obsidianRimStrength * 0.1).toFixed(3)})`,
          "0 28px 58px rgba(0, 0, 0, 0.68)",
        ].join(", ")
      : [
          "inset 0 0 0 1px rgba(255, 255, 255, 0.24)",
          "inset 0 0 24px rgba(0, 0, 0, 0.42)",
          "0 26px 52px -8px rgba(13, 13, 16, 0.28)",
        ].join(", ");

  return (
    <div className="relative flex items-center justify-center toko-preserve-3d select-none">
      {/* Grounded dynamic floor shadow / obsidian contact reflection */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute left-1/2 top-full rounded-full blur-[12px] will-change-transform"
        style={{
          width: compact ? "214px" : "248px",
          height: compact ? "26px" : "30px",
          marginTop: compact ? "16px" : "22px",
          opacity: Number(shadowOpacity.toFixed(3)),
          transform: `translate3d(calc(-50% + ${pose.x.toFixed(2)}px), 0, 0) scale(${shadowScaleX.toFixed(3)}, ${shadowScaleY.toFixed(3)})`,
          background:
            obsidian > 0.52
              ? "radial-gradient(ellipse at center, rgba(255, 255, 255, 0.15) 0%, rgba(255, 255, 255, 0.045) 46%, rgba(10, 10, 12, 0) 74%)"
              : "radial-gradient(ellipse at center, rgba(13, 13, 16, 0.3) 0%, rgba(13, 13, 16, 0.12) 48%, rgba(13, 13, 16, 0) 76%)",
        }}
      />

      {/* 3D Transformed Hardware Rig */}
      <div
        className={`relative ${shellSizeClass} toko-preserve-3d will-change-transform`}
        style={{ transform: chassisTransform }}
      >
        {/* Subtle ambient obsidian rim aura behind the chassis */}
        {obsidianRimStrength > 0.02 && (
          <div
            aria-hidden="true"
            className={`pointer-events-none absolute -inset-[10px] ${outerRadiusClass}`}
            style={{
              transform: "translateZ(-6px)",
              opacity: Number((obsidianRimStrength * 0.85).toFixed(3)),
              background:
                "radial-gradient(65% 55% at 50% 45%, rgba(255, 255, 255, 0.14) 0%, rgba(255, 255, 255, 0.03) 56%, rgba(10, 10, 12, 0) 80%)",
              filter: "blur(14px)",
            }}
          />
        )}

        {/* Stacked Machined Titanium Mid-Chassis Slices */}
        {TITANIUM_MID_SLICES.map((slice) => (
          <div
            key={slice.id}
            aria-hidden="true"
            className={`pointer-events-none absolute inset-0 ${outerRadiusClass}`}
            style={{
              transform: `translateZ(${slice.z}px)`,
              background: slice.bg,
              border: `1px solid ${slice.border}`,
            }}
          >
            {slice.buttons && (
              <>
                {/* Right side machined Power / Side button */}
                <span
                  className="absolute -right-[3px] top-[25%] h-[54px] w-[3.5px] rounded-r-[2px]"
                  style={{
                    background:
                      "linear-gradient(180deg, #777B86 0%, #3E414A 45%, #23252C 100%)",
                    boxShadow: "inset 0 1px 0 rgba(255, 255, 255, 0.3)",
                  }}
                />
                {/* Left side Action button */}
                <span
                  className="absolute -left-[3px] top-[17.5%] h-[20px] w-[3px] rounded-l-[2px]"
                  style={{
                    background:
                      "linear-gradient(180deg, #777B86 0%, #3E414A 50%, #23252C 100%)",
                  }}
                />
                {/* Left side Volume Up button */}
                <span
                  className="absolute -left-[3px] top-[24%] h-[38px] w-[3.5px] rounded-l-[2px]"
                  style={{
                    background:
                      "linear-gradient(180deg, #777B86 0%, #3E414A 45%, #23252C 100%)",
                    boxShadow: "inset 0 1px 0 rgba(255, 255, 255, 0.28)",
                  }}
                />
                {/* Left side Volume Down button */}
                <span
                  className="absolute -left-[3px] top-[32.5%] h-[38px] w-[3.5px] rounded-l-[2px]"
                  style={{
                    background:
                      "linear-gradient(180deg, #777B86 0%, #3E414A 45%, #23252C 100%)",
                    boxShadow: "inset 0 1px 0 rgba(255, 255, 255, 0.28)",
                  }}
                />
              </>
            )}
          </div>
        ))}

        {/* FRONT FACE */}
        <div
          className={`absolute inset-0 ${outerRadiusClass} ${bezelPadClass} toko-backface-hidden`}
          style={{
            transform: "translateZ(4px)",
            background:
              "linear-gradient(148deg, #474A53 0%, #1B1C21 20%, #121317 78%, #3F424B 100%)",
            boxShadow: frontBoxShadow,
          }}
        >
          {/* Inner Ceramic Shield Display Viewport */}
          <div
            className={`relative h-full w-full overflow-hidden ${innerRadiusClass} transition-colors duration-300 ${
              isDarkChrome ? "bg-[#111215]" : "bg-white"
            }`}
            style={{
              boxShadow: "inset 0 0 0 1px rgba(0, 0, 0, 0.35)",
              isolation: "isolate",
              WebkitMaskImage: "-webkit-radial-gradient(white, black)",
            }}
          >
            {/* iOS Status Bar */}
            <div
              aria-hidden="true"
              className={`pointer-events-none absolute inset-x-0 top-0 z-30 flex items-center justify-between transition-colors duration-300 ${
                compact ? "h-[34px] px-4 text-[10px]" : "h-[38px] px-5 text-[11px]"
              } font-semibold tracking-[-0.01em] tabular-nums ${
                isDarkChrome ? "text-[#F5F5F7]" : "text-[#0D0D10]"
              }`}
            >
              <span>9:41</span>
              <div className="flex items-center gap-1.5">
                {/* Cellular Signal Bars */}
                <svg
                  width="14"
                  height="10"
                  viewBox="0 0 14 10"
                  fill="currentColor"
                  className="shrink-0"
                >
                  <rect x="0.5" y="6.8" width="2.2" height="3.2" rx="0.7" />
                  <rect x="4" y="4.8" width="2.2" height="5.2" rx="0.7" />
                  <rect x="7.5" y="2.6" width="2.2" height="7.4" rx="0.7" />
                  <rect x="11" y="0.4" width="2.2" height="9.6" rx="0.7" />
                </svg>
                {/* Wi-Fi Arc */}
                <svg
                  width="13"
                  height="10"
                  viewBox="0 0 14 10"
                  fill="none"
                  className="shrink-0"
                >
                  <path
                    d="M1.2 3.3C4.4 0.5 9.6 0.5 12.8 3.3"
                    stroke="currentColor"
                    strokeWidth="1.4"
                    strokeLinecap="round"
                  />
                  <path
                    d="M3.4 5.7C5.4 3.9 8.6 3.9 10.6 5.7"
                    stroke="currentColor"
                    strokeWidth="1.4"
                    strokeLinecap="round"
                  />
                  <circle cx="7" cy="8.4" r="1.2" fill="currentColor" />
                </svg>
                {/* Battery Icon */}
                <svg
                  width="20"
                  height="10"
                  viewBox="0 0 22 11"
                  fill="none"
                  className="shrink-0"
                >
                  <rect
                    x="0.8"
                    y="1"
                    width="17.4"
                    height="9"
                    rx="2.6"
                    stroke="currentColor"
                    strokeOpacity="0.85"
                    strokeWidth="1.2"
                  />
                  <rect
                    x="2.6"
                    y="2.7"
                    width="13.8"
                    height="5.6"
                    rx="1.2"
                    fill="currentColor"
                  />
                  <path
                    d="M19.8 3.8C20.5 4 21 4.6 21 5.5C21 6.4 20.5 7 19.8 7.2V3.8Z"
                    fill="currentColor"
                    fillOpacity="0.7"
                  />
                </svg>
              </div>
            </div>

            {/* Authentic Dynamic Island Pill */}
            <div
              aria-hidden="true"
              className={`pointer-events-none absolute left-1/2 z-30 flex -translate-x-1/2 items-center justify-end rounded-full bg-[#060608] ${
                compact
                  ? "top-[8px] h-[20px] w-[76px] pr-[6px]"
                  : "top-[9px] h-[23px] w-[88px] pr-[7px]"
              }`}
              style={{
                boxShadow:
                  "inset 0 0 0 0.5px rgba(255, 255, 255, 0.14), 0 1px 2px rgba(0, 0, 0, 0.25)",
              }}
            >
              {/* TrueDepth optical lens dot */}
              <span
                className="relative h-[8px] w-[8px] rounded-full"
                style={{
                  background:
                    "radial-gradient(circle at 36% 36%, #314B75 0%, #10182B 52%, #050507 100%)",
                  boxShadow: "inset 0 0 0 0.6px rgba(255, 255, 255, 0.18)",
                }}
              >
                <span className="absolute left-[2px] top-[1.8px] h-[2px] w-[2px] rounded-full bg-[#9FC5FF]/60" />
              </span>
            </div>

            {/* Interactive Live App Screen Viewport */}
            <div className="relative h-full w-full">{children}</div>

            {/* Diagonal Glass Specular Reflection Overlay */}
            <div
              aria-hidden="true"
              className="pointer-events-none absolute -inset-[24%] z-30 will-change-transform"
              style={{
                transform: `translate3d(${glareShift.toFixed(1)}px, 0, 0)`,
                opacity: Number(glareOpacity.toFixed(3)),
                mixBlendMode: "screen",
                background:
                  "linear-gradient(116deg, rgba(255,255,255,0) 26%, rgba(255,255,255,0.22) 44%, rgba(255,255,255,0.06) 53%, rgba(255,255,255,0) 68%)",
              }}
            />

            {/* Subtle iOS Home Indicator */}
            <div
              aria-hidden="true"
              className={`pointer-events-none absolute bottom-[7px] left-1/2 z-30 h-[4px] -translate-x-1/2 rounded-full transition-colors duration-300 ${
                compact ? "w-[92px]" : "w-[106px]"
              } ${isDarkChrome ? "bg-white/35" : "bg-[#0D0D10]/25"}`}
            />
          </div>
        </div>

        {/* BACK FACE (Brushed Matte-Titanium Backplate revealed during 360° flip) */}
        <div
          aria-hidden="true"
          className={`pointer-events-none absolute inset-0 overflow-hidden ${outerRadiusClass} toko-backface-hidden`}
          style={{
            transform: "rotateY(180deg) translateZ(5px)",
            background:
              "linear-gradient(142deg, #3E414A 0%, #282A31 32%, #1D1F25 64%, #353841 100%)",
            boxShadow: backBoxShadow,
          }}
        >
          {/* Brushed Matte-Titanium Anodized Metallic Sweep */}
          <div
            className="absolute inset-0"
            style={{
              background:
                "linear-gradient(124deg, rgba(255,255,255,0.16) 0%, rgba(255,255,255,0.03) 34%, rgba(0,0,0,0.16) 62%, rgba(255,255,255,0.09) 100%)",
            }}
          />

          {/* Subtle Inner Edge Chamfer Highlight */}
          <div
            className={`absolute inset-[3px] ${
              compact ? "rounded-[39px]" : "rounded-[43px]"
            }`}
            style={{
              border: "1px solid rgba(255, 255, 255, 0.08)",
            }}
          />

          {/* Pro Triple-Lens Titanium Camera Bump */}
          <div
            className={`absolute ${
              compact
                ? "left-[16px] top-[16px] h-[98px] w-[96px] rounded-[25px]"
                : "left-[18px] top-[18px] h-[112px] w-[110px] rounded-[28px]"
            }`}
            style={{
              background:
                "linear-gradient(148deg, #33363F 0%, #202229 58%, #1A1C22 100%)",
              border: "1px solid rgba(255, 255, 255, 0.16)",
              boxShadow:
                "0 10px 22px rgba(0, 0, 0, 0.44), inset 0 1px 1px rgba(255, 255, 255, 0.18)",
            }}
          >
            {/* Top-Left Main Wide Lens */}
            <CameraLens
              className={
                compact
                  ? "left-[9px] top-[9px] h-[34px] w-[34px]"
                  : "left-[10px] top-[10px] h-[39px] w-[39px]"
              }
            />
            {/* Bottom-Left Ultra-Wide Lens */}
            <CameraLens
              className={
                compact
                  ? "bottom-[9px] left-[9px] h-[34px] w-[34px]"
                  : "bottom-[10px] left-[10px] h-[39px] w-[39px]"
              }
            />
            {/* Center-Right Telephoto Lens */}
            <CameraLens
              className={
                compact
                  ? "right-[9px] top-1/2 h-[34px] w-[34px] -translate-y-1/2"
                  : "right-[10px] top-1/2 h-[39px] w-[39px] -translate-y-1/2"
              }
            />

            {/* True-Tone LED Flash */}
            <div
              className={`absolute rounded-full ${
                compact
                  ? "right-[18px] top-[12px] h-[13px] w-[13px]"
                  : "right-[21px] top-[14px] h-[15px] w-[15px]"
              }`}
              style={{
                background:
                  "radial-gradient(circle, #FFFDF5 0%, #EAD8AF 55%, #9B9079 100%)",
                border: "1px solid rgba(255, 255, 255, 0.3)",
                boxShadow: "inset 0 0 3px rgba(0, 0, 0, 0.25)",
              }}
            />

            {/* LiDAR Scanner Sensor */}
            <div
              className={`absolute rounded-full ${
                compact
                  ? "bottom-[13px] right-[18px] h-[12px] w-[12px]"
                  : "bottom-[15px] right-[21px] h-[14px] w-[14px]"
              }`}
              style={{
                background:
                  "radial-gradient(circle at 40% 40%, #1F222C 0%, #090A0D 75%)",
                border: "1px solid rgba(255, 255, 255, 0.14)",
              }}
            />

            {/* Micro Studio Microphone Pinhole */}
            <div
              className={`absolute rounded-full bg-[#090A0D] ${
                compact
                  ? "bottom-[10px] right-[36px] h-[3px] w-[3px]"
                  : "bottom-[11px] right-[41px] h-[3.5px] w-[3.5px]"
              }`}
            />
          </div>

          {/* Center Laser-Engraved Monochrome Geometric TokoAI Emblem */}
          <div className="absolute left-1/2 top-[52%] flex -translate-x-1/2 -translate-y-1/2 flex-col items-center gap-2 opacity-35">
            <svg
              width={compact ? 34 : 38}
              height={compact ? 34 : 38}
              viewBox="0 0 32 32"
              fill="none"
              xmlns="http://www.w3.org/2000/svg"
            >
              <rect
                x="2"
                y="2"
                width="28"
                height="28"
                rx="8"
                stroke="#E2E5EE"
                strokeWidth="1.6"
              />
              <path
                d="M9.8 11.5H22.2M16 11.5V21.5"
                stroke="#E2E5EE"
                strokeWidth="2.2"
                strokeLinecap="round"
              />
              <circle cx="21.5" cy="20.4" r="2.2" fill="#E2E5EE" />
            </svg>
            <span className="text-[9.5px] font-semibold tracking-[0.22em] text-[#D8DCE6] uppercase">
              TokoAI
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}

function CameraLens({ className }: { className: string }) {
  return (
    <div
      className={`absolute rounded-full ${className}`}
      style={{
        background:
          "linear-gradient(145deg, #626773 0%, #2D3038 48%, #4E525D 100%)",
        padding: "2.5px",
        boxShadow:
          "0 3px 8px rgba(0, 0, 0, 0.55), inset 0 1px 1px rgba(255, 255, 255, 0.22)",
      }}
    >
      <div
        className="relative h-full w-full rounded-full"
        style={{
          background:
            "radial-gradient(circle at 38% 34%, #2B3B58 0%, #121724 38%, #06070A 72%, #191C24 100%)",
          boxShadow: "inset 0 0 0 1.2px rgba(255, 255, 255, 0.1)",
        }}
      >
        {/* Inner optical barrel */}
        <span
          className="absolute inset-[24%] rounded-full"
          style={{
            background:
              "radial-gradient(circle at 42% 38%, #1E2E4E 0%, #090C14 60%, #030406 100%)",
            boxShadow: "inset 0 0 0 0.75px rgba(145, 180, 240, 0.2)",
          }}
        />
        {/* Crisp studio specular glint */}
        <span className="absolute left-[22%] top-[20%] h-[20%] w-[26%] -rotate-[26deg] rounded-full bg-[#B9D3FF]/35" />
      </div>
    </div>
  );
}
