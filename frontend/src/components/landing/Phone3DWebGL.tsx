"use client";

import { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import {
  CSS3DObject,
  CSS3DRenderer,
} from "three/addons/renderers/CSS3DRenderer.js";
import { Phone3DChassis } from "./Phone3DChassis";
import { PhoneAppScreens } from "./PhoneAppScreens";
import type { Phone3DPose, WebGLPhoneStageProps } from "./types";

const MODEL_URL = "/models/iphone-15-pro.glb";
const DRACO_DECODER_PATH = "/decoders/draco/";

// Polyman Studio iPhone 15 Pro mesh & material identifiers
const SCREEN_MESH_NAME = "xXDHkMplTIDAXLN";
const SCREEN_MATERIAL_NAME = "pIJKfZsazmcpEiU";
// Hide backplate trademark logo meshes for commercial hygiene:
// - IykfmVvLplTsTEW (PaletteMaterial004): center backplate Apple emblem
// - IkoiNqATMVoZFKD (hiVunnLeAHkwGEo): requested trademark exclusion
const HIDDEN_MESH_NAMES = new Set(["IkoiNqATMVoZFKD", "IykfmVvLplTsTEW"]);
const HIDDEN_MATERIAL_NAMES = new Set(["hiVunnLeAHkwGEo", "PaletteMaterial004"]);

// Logical screen aspect matches xXDHkMplTIDAXLN (0.071278 / 0.154030 = 0.46275)
const DOM_SCREEN_LOGICAL_W = 280;
const DOM_SCREEN_LOGICAL_H = 605;
// 2x Retina backing layer prevents CSS3DRenderer text/SVG blur on HiDPI displays
const RETINA_SCALE = 2;
const SCREEN_CORNER_RADIUS_PX = 38;

const CAMERA_FOV = 32;
const CAMERA_Z_DESKTOP = 11.5;
const CAMERA_Z_COMPACT = 9.4;

type RenderMode = "loading" | "webgl" | "fallback";

const DEFAULT_FALLBACK_POSE: Phone3DPose = {
  x: 0,
  y: 0,
  rotateY: -13,
  rotateX: 6,
  rotateZ: -2,
  scale: 1,
  obsidianMix: 0,
  glareProgress: 0.35,
};

function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

function posesDiffer(a: Phone3DPose, b: Phone3DPose): boolean {
  return (
    Math.abs(a.x - b.x) > 0.05 ||
    Math.abs(a.y - b.y) > 0.05 ||
    Math.abs(a.rotateY - b.rotateY) > 0.03 ||
    Math.abs(a.rotateX - b.rotateX) > 0.03 ||
    Math.abs(a.rotateZ - b.rotateZ) > 0.03 ||
    Math.abs(a.scale - b.scale) > 0.0005 ||
    Math.abs(a.obsidianMix - b.obsidianMix) > 0.002 ||
    Math.abs(a.glareProgress - b.glareProgress) > 0.005
  );
}

function canInitializeWebGL(): boolean {
  if (typeof window === "undefined" || typeof document === "undefined") {
    return false;
  }
  try {
    const probeCanvas = document.createElement("canvas");
    const gl =
      probeCanvas.getContext("webgl2", {
        failIfMajorPerformanceCaveat: false,
      }) ||
      probeCanvas.getContext("webgl", {
        failIfMajorPerformanceCaveat: false,
      });
    if (!gl) {
      return false;
    }
    const loseContext = gl.getExtension("WEBGL_lose_context");
    loseContext?.loseContext();
    return true;
  } catch {
    return false;
  }
}

function disposeMaterial(material: THREE.Material): void {
  const mapKeys = [
    "map",
    "normalMap",
    "roughnessMap",
    "metalnessMap",
    "aoMap",
    "emissiveMap",
    "alphaMap",
    "envMap",
    "bumpMap",
    "clearcoatMap",
    "clearcoatNormalMap",
    "clearcoatRoughnessMap",
  ] as const;

  const matRecord = material as unknown as Record<string, unknown>;
  for (const key of mapKeys) {
    const tex = matRecord[key];
    if (tex instanceof THREE.Texture) {
      tex.dispose();
    }
  }
  material.dispose();
}

function disposeObject3D(
  root: THREE.Object3D,
  extraMaterials: Set<THREE.Material>,
): void {
  const geometries = new Set<THREE.BufferGeometry>();
  const materials = new Set<THREE.Material>(extraMaterials);

  root.traverse((obj) => {
    if (obj instanceof THREE.Mesh) {
      if (obj.geometry instanceof THREE.BufferGeometry) {
        geometries.add(obj.geometry);
      }
      if (Array.isArray(obj.material)) {
        for (const mat of obj.material) {
          materials.add(mat);
        }
      } else if (obj.material) {
        materials.add(obj.material);
      }
    }
  });

  for (const geo of geometries) {
    geo.dispose();
  }
  for (const mat of materials) {
    disposeMaterial(mat);
  }
}

function getMaterialNames(material: THREE.Material | THREE.Material[]): string[] {
  if (Array.isArray(material)) {
    return material.map((m) => m.name);
  }
  return [material.name];
}

export function Phone3DWebGL({
  poseRef,
  cursorRef,
  activeChapter,
  activeChannelIndex = 0,
  lang,
  compact = false,
  isVisible = true,
  onLoadProgress,
}: WebGLPhoneStageProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const webglMountRef = useRef<HTMLDivElement | null>(null);
  const cssMountRef = useRef<HTMLDivElement | null>(null);
  const shadowRef = useRef<HTMLDivElement | null>(null);
  const shadowCoreRef = useRef<HTMLDivElement | null>(null);
  const shadowOuterRef = useRef<HTMLDivElement | null>(null);
  const shadowObsidianRef = useRef<HTMLDivElement | null>(null);
  const obsidianHaloRef = useRef<HTMLDivElement | null>(null);
  const glareRef = useRef<HTMLDivElement | null>(null);

  const isVisibleRef = useRef(isVisible);
  const cursorRefProp = useRef(cursorRef);
  const onLoadProgressRef = useRef(onLoadProgress);
  const wakeLoopRef = useRef<(() => void) | null>(null);

  const [renderMode, setRenderMode] = useState<RenderMode>("loading");
  const [portalHost, setPortalHost] = useState<HTMLDivElement | null>(null);
  const [fallbackPose, setFallbackPose] = useState<Phone3DPose>(
    DEFAULT_FALLBACK_POSE,
  );

  // Sync optional refs without tearing down WebGL or reloading the GLB
  useEffect(() => {
    cursorRefProp.current = cursorRef;
  }, [cursorRef]);

  useEffect(() => {
    onLoadProgressRef.current = onLoadProgress;
  }, [onLoadProgress]);

  // Sync visibility without tearing down the WebGL context or reloading the GLB
  useEffect(() => {
    isVisibleRef.current = isVisible;
    if (isVisible) {
      wakeLoopRef.current?.();
    }
  }, [isVisible]);

  // Animate fallback CSS 3D chassis while GLB is loading or when WebGL is unavailable
  useEffect(() => {
    if (renderMode === "webgl" || !isVisible) {
      return;
    }

    let rafId = 0;
    let lastPose: Phone3DPose = DEFAULT_FALLBACK_POSE;

    const syncFallback = () => {
      const current = poseRef.current;
      if (posesDiffer(current, lastPose)) {
        lastPose = { ...current };
        setFallbackPose(lastPose);
      }
      rafId = window.requestAnimationFrame(syncFallback);
    };

    rafId = window.requestAnimationFrame(syncFallback);
    return () => {
      window.cancelAnimationFrame(rafId);
    };
  }, [renderMode, isVisible, poseRef]);

  // Main photorealistic WebGL + CSS3D hybrid rig
  useEffect(() => {
    const container = containerRef.current;
    const webglMount = webglMountRef.current;
    const cssMount = cssMountRef.current;
    if (!container || !webglMount || !cssMount) {
      return;
    }

    let disposed = false;
    let fallbackScheduleId = 0;
    let lastReportedProgress = -1;

    const reportProgress = (percent: number) => {
      if (disposed) return;
      const clamped = Math.round(clamp(percent, 0, 100));
      if (clamped > lastReportedProgress) {
        lastReportedProgress = clamped;
        onLoadProgressRef.current?.(clamped);
      }
    };

    const scheduleFallback = () => {
      if (disposed) return;
      reportProgress(100);
      fallbackScheduleId = window.requestAnimationFrame(() => {
        if (!disposed) {
          setPortalHost(null);
          setRenderMode("fallback");
        }
      });
    };

    if (!canInitializeWebGL()) {
      scheduleFallback();
      return () => {
        disposed = true;
        window.cancelAnimationFrame(fallbackScheduleId);
      };
    }

    let renderer: THREE.WebGLRenderer | null = null;
    let cssRenderer: CSS3DRenderer | null = null;
    let pmremGenerator: THREE.PMREMGenerator | null = null;
    let roomEnvironment: RoomEnvironment | null = null;
    let envRenderTarget: THREE.WebGLRenderTarget | null = null;
    let dracoLoader: DRACOLoader | null = null;
    let resizeObserver: ResizeObserver | null = null;
    let rafId = 0;

    const webglScene = new THREE.Scene();
    const cssScene = new THREE.Scene();
    const replacedMaterials = new Set<THREE.Material>();

    try {
      renderer = new THREE.WebGLRenderer({
        antialias: true,
        alpha: true,
        powerPreference: "high-performance",
      });
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.12;
      renderer.outputColorSpace = THREE.SRGBColorSpace;
      renderer.setClearColor(0x000000, 0);

      const canvas = renderer.domElement;
      canvas.style.position = "absolute";
      canvas.style.inset = "0";
      canvas.style.width = "100%";
      canvas.style.height = "100%";
      canvas.style.display = "block";
      canvas.style.pointerEvents = "none";
      canvas.setAttribute("aria-hidden", "true");
      webglMount.appendChild(canvas);

      cssRenderer = new CSS3DRenderer();
      const cssDom = cssRenderer.domElement;
      cssDom.style.position = "absolute";
      cssDom.style.inset = "0";
      cssDom.style.width = "100%";
      cssDom.style.height = "100%";
      cssDom.style.pointerEvents = "none";
      cssDom.style.overflow = "hidden";
      cssMount.appendChild(cssDom);

      // Studio HDRI reflections via RoomEnvironment + PMREM
      pmremGenerator = new THREE.PMREMGenerator(renderer);
      pmremGenerator.compileEquirectangularShader();
      roomEnvironment = new RoomEnvironment();
      envRenderTarget = pmremGenerator.fromScene(roomEnvironment, 0.04);
      webglScene.environment = envRenderTarget.texture;
    } catch {
      if (envRenderTarget) envRenderTarget.dispose();
      if (roomEnvironment) roomEnvironment.dispose();
      if (pmremGenerator) pmremGenerator.dispose();
      if (renderer) {
        renderer.domElement.remove();
        renderer.dispose();
      }
      if (cssRenderer) {
        cssRenderer.domElement.remove();
      }
      scheduleFallback();
      return () => {
        disposed = true;
        window.cancelAnimationFrame(fallbackScheduleId);
      };
    }

    const activeRenderer = renderer;
    const activeCssRenderer = cssRenderer;

    // 3-point studio lighting + dynamic obsidian dual rim
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.26);
    const keyLight = new THREE.DirectionalLight(0xfffcf8, 2.25);
    keyLight.position.set(4.5, 6.2, 7.8);

    const fillLight = new THREE.DirectionalLight(0xdbe8ff, 1.15);
    fillLight.position.set(-6.0, 2.2, 5.5);

    const rimLightLeft = new THREE.DirectionalLight(0xe2f1ff, 1.25);
    rimLightLeft.position.set(-3.8, 4.6, -6.4);

    const rimLightRight = new THREE.DirectionalLight(0xf1f5f9, 0.8);
    rimLightRight.position.set(5.0, 3.2, -5.2);

    webglScene.add(
      ambientLight,
      keyLight,
      fillLight,
      rimLightLeft,
      rimLightRight,
    );

    const cameraZ = compact ? CAMERA_Z_COMPACT : CAMERA_Z_DESKTOP;
    const camera = new THREE.PerspectiveCamera(CAMERA_FOV, 1, 0.1, 100);
    camera.position.set(0, 0, cameraZ);

    // Match CSS rotateY -> rotateX -> rotateZ choreography order
    const phoneGroup = new THREE.Group();
    phoneGroup.rotation.order = "YXZ";
    const modelPivot = new THREE.Group();
    phoneGroup.add(modelPivot);
    webglScene.add(phoneGroup);

    const cssPhoneGroup = new THREE.Group();
    cssPhoneGroup.rotation.order = "YXZ";
    cssScene.add(cssPhoneGroup);

    // Retina 2x host for React portal screen inside CSS3DRenderer
    const hostW = DOM_SCREEN_LOGICAL_W * RETINA_SCALE;
    const hostH = DOM_SCREEN_LOGICAL_H * RETINA_SCALE;
    const screenHost = document.createElement("div");
    screenHost.style.width = `${hostW}px`;
    screenHost.style.height = `${hostH}px`;
    screenHost.style.borderRadius = `${SCREEN_CORNER_RADIUS_PX * RETINA_SCALE}px`;
    screenHost.style.overflow = "hidden";
    screenHost.style.isolation = "isolate";
    screenHost.style.backfaceVisibility = "hidden";
    screenHost.style.setProperty("-webkit-backface-visibility", "hidden");
    screenHost.style.willChange = "transform, opacity";
    screenHost.style.opacity = "0";
    screenHost.style.pointerEvents = "none";

    const screenCssObject = new CSS3DObject(screenHost);
    cssPhoneGroup.add(screenCssObject);

    let stageWidth = Math.max(1, container.clientWidth);
    let stageHeight = Math.max(1, container.clientHeight);
    let modelLoaded = false;

    const updateSize = () => {
      const rect = container.getBoundingClientRect();
      stageWidth = Math.max(1, Math.round(rect.width));
      stageHeight = Math.max(1, Math.round(rect.height));

      camera.aspect = stageWidth / stageHeight;
      camera.updateProjectionMatrix();

      activeRenderer.setSize(stageWidth, stageHeight, false);
      activeCssRenderer.setSize(stageWidth, stageHeight);
    };

    updateSize();
    resizeObserver = new ResizeObserver(updateSize);
    resizeObserver.observe(container);

    const handleContextLost = (event: Event) => {
      event.preventDefault();
      if (rafId) {
        window.cancelAnimationFrame(rafId);
        rafId = 0;
      }
      scheduleFallback();
    };
    activeRenderer.domElement.addEventListener(
      "webglcontextlost",
      handleContextLost,
      false,
    );

    // Scratch vectors allocated once (zero per-frame GC pressure)
    const frontNormal = new THREE.Vector3();
    const toCamera = new THREE.Vector3();
    const fovTanHalf = Math.tan(THREE.MathUtils.degToRad(CAMERA_FOV) / 2);

    let lastOpacityStr = "";
    let lastPointerStr = "";
    let lastVisibilityStr = "";

    // Damped cursor position & velocity state for lenticular specular light sweep
    let lastFrameTime = performance.now();
    let smoothCursorX = 0;
    let smoothCursorY = 0;
    let smoothCursorVx = 0;
    let smoothCursorVy = 0;

    const renderFrame = (now: number) => {
      rafId = 0;
      if (disposed || !isVisibleRef.current || !modelLoaded) {
        return;
      }

      const dt = Math.min(48, Math.max(1, now - lastFrameTime));
      lastFrameTime = now;

      const p = poseRef.current;
      const obsidian = clamp(p.obsidianMix, 0, 1);

      // Smoothly damp cursor position & velocity for tactile lenticular studio lighting
      const cursor = cursorRefProp.current?.current;
      const posEase = 1 - Math.exp(-dt * 0.0095);
      const velEase = 1 - Math.exp(-dt * 0.0085);
      const targetCx = cursor && cursor.active ? clamp(cursor.x * 2 - 1, -1, 1) : 0;
      const targetCy = cursor && cursor.active ? clamp(cursor.y * 2 - 1, -1, 1) : 0;
      const targetVx = cursor && cursor.active ? Math.tanh(cursor.vx * 0.6) : 0;
      const targetVy = cursor && cursor.active ? Math.tanh(cursor.vy * 0.6) : 0;

      smoothCursorX += (targetCx - smoothCursorX) * posEase;
      smoothCursorY += (targetCy - smoothCursorY) * posEase;
      smoothCursorVx += (targetVx - smoothCursorVx) * velEase;
      smoothCursorVy += (targetVy - smoothCursorVy) * velEase;

      const lightSweepX = smoothCursorX * 0.55 + smoothCursorVx * 0.95;
      const lightSweepY = smoothCursorY * 0.45 + smoothCursorVy * 0.8;
      const velEnergy = Math.min(1, Math.hypot(smoothCursorVx, smoothCursorVy));

      // Exact camera frustum mapping at z = 0: CSS px -> Three.js world units
      const visibleHeight = 2 * fovTanHalf * camera.position.z;
      const worldPerPx = stageHeight > 0 ? visibleHeight / stageHeight : 0.008;

      phoneGroup.position.set(p.x * worldPerPx, -p.y * worldPerPx, 0);
      phoneGroup.rotation.set(
        -THREE.MathUtils.degToRad(p.rotateX),
        THREE.MathUtils.degToRad(p.rotateY),
        -THREE.MathUtils.degToRad(p.rotateZ),
      );
      phoneGroup.scale.setScalar(p.scale);

      cssPhoneGroup.position.copy(phoneGroup.position);
      cssPhoneGroup.rotation.copy(phoneGroup.rotation);
      cssPhoneGroup.scale.copy(phoneGroup.scale);

      // Sweep key & dual rim directional lights across the brushed titanium frame
      keyLight.position.set(
        4.5 + lightSweepX * 3.4,
        6.2 - lightSweepY * 2.4,
        7.8 + velEnergy * 0.75,
      );
      rimLightLeft.position.set(
        -3.8 - lightSweepX * 2.5,
        4.6 + lightSweepY * 1.9,
        -6.4,
      );
      rimLightRight.position.set(
        5.0 + lightSweepX * 2.4,
        3.2 - lightSweepY * 1.8,
        -5.2,
      );

      // Scale obsidian rim lighting so titanium bezel & camera rings gleam against #0A0A0C
      rimLightLeft.intensity =
        1.25 + obsidian * 2.55 + velEnergy * (0.35 + obsidian * 0.45);
      rimLightRight.intensity =
        0.8 + obsidian * 2.15 + velEnergy * (0.3 + obsidian * 0.4);
      keyLight.intensity = 2.25 - obsidian * 0.35 + velEnergy * 0.28;
      fillLight.intensity = 1.15 - obsidian * 0.25;
      ambientLight.intensity = 0.26 - obsidian * 0.11;
      activeRenderer.toneMappingExposure = 1.12 + obsidian * 0.08;

      // Flawless 360-degree flip occlusion via world front normal dot camera vector
      frontNormal.set(0, 0, 1).applyQuaternion(phoneGroup.quaternion).normalize();
      toCamera.subVectors(camera.position, phoneGroup.position).normalize();
      const facingDot = frontNormal.dot(toCamera);

      let opacityStr = "1";
      let pointerStr = "auto";
      let visibilityStr = "visible";

      if (facingDot <= 0.04) {
        opacityStr = "0";
        pointerStr = "none";
        visibilityStr = "hidden";
      } else if (facingDot < 0.14) {
        const ramp = (facingDot - 0.04) / 0.1;
        opacityStr = ramp.toFixed(3);
        pointerStr = facingDot > 0.1 ? "auto" : "none";
        visibilityStr = "visible";
      }

      if (opacityStr !== lastOpacityStr) {
        screenHost.style.opacity = opacityStr;
        lastOpacityStr = opacityStr;
      }
      if (pointerStr !== lastPointerStr) {
        screenHost.style.pointerEvents = pointerStr;
        lastPointerStr = pointerStr;
      }
      if (visibilityStr !== lastVisibilityStr) {
        screenHost.style.visibility = visibilityStr;
        lastVisibilityStr = visibilityStr;
      }

      // Imperative diagonal glass specular sheen on the hybrid OLED overlay
      const glareEl = glareRef.current;
      if (glareEl && visibilityStr === "visible") {
        const normY = (((p.rotateY % 360) + 540) % 360) - 180;
        const ryRad = THREE.MathUtils.degToRad(p.rotateY);
        const glareShift =
          (clamp(p.glareProgress, 0, 1) - 0.5) * 90 +
          clamp(normY * 0.85, -42, 42) +
          lightSweepX * 34;
        const glareShiftY = -lightSweepY * 16;
        const glareTilt = lightSweepX * 4.5;
        const glareOpacity = clamp(
          0.26 +
            Math.abs(Math.sin(ryRad)) * 0.34 +
            Math.sin(clamp(p.glareProgress, 0, 1) * Math.PI) * 0.12 +
            velEnergy * 0.14,
          0.2,
          0.76,
        );
        glareEl.style.transform = `translate3d(${glareShift.toFixed(1)}px, ${glareShiftY.toFixed(1)}px, 0) rotate(${glareTilt.toFixed(2)}deg)`;
        glareEl.style.opacity = glareOpacity.toFixed(3);
      }

      // Subtle monochrome Obsidian backlight rim separation (strictly scales with obsidianMix: 0 on light, 1 on Obsidian)
      const obsidianHaloEl = obsidianHaloRef.current;
      if (obsidianHaloEl) {
        const haloScale = clamp(p.scale, 0.78, 1.08);
        obsidianHaloEl.style.transform = `translate3d(calc(-50% + ${p.x.toFixed(2)}px), calc(-50% + ${p.y.toFixed(2)}px), 0) scale(${haloScale.toFixed(3)})`;
        obsidianHaloEl.style.opacity = obsidian.toFixed(3);
      }

      // Imperative two-tier studio contact shadow on #FFFFFF transitioning into subtle Obsidian floor aura
      const shadowEl = shadowRef.current;
      if (shadowEl) {
        const ryRad = THREE.MathUtils.degToRad(p.rotateY);
        const faceWidthFactor = 0.34 + 0.66 * Math.abs(Math.cos(ryRad));
        // Positive p.y moves phone closer to floor; negative p.y lifts phone higher (inverse scale with float height)
        const floatHeightPx = -p.y;
        const heightScale = clamp(1 - floatHeightPx / 160, 0.8, 1.12);
        const phoneScale = clamp(p.scale, 0.76, 1.08);
        const shadowDropY = Math.round((1 - phoneScale) * -18);

        shadowEl.style.transform = `translate3d(calc(-50% + ${p.x.toFixed(2)}px), ${shadowDropY}px, 0)`;

        // Smooth transition from two-tier light studio shadow into subtle dark studio floor aura across obsidianMix > 0.5
        const darkFloorMix = clamp((obsidian - 0.38) / 0.34, 0, 1);
        const lightFloorMix = 1 - darkFloorMix;
        const heightOpacity = clamp(1 - floatHeightPx / 260, 0.72, 1.08);

        const coreEl = shadowCoreRef.current;
        if (coreEl) {
          const coreScaleX = faceWidthFactor * heightScale * phoneScale;
          const coreScaleY = clamp(0.86 - floatHeightPx / 190, 0.7, 1.1);
          const coreOpacity =
            lightFloorMix * heightOpacity * (0.72 + 0.28 * faceWidthFactor);
          coreEl.style.transform = `translate3d(-50%, -50%, 0) scale(${coreScaleX.toFixed(3)}, ${coreScaleY.toFixed(3)})`;
          coreEl.style.opacity = coreOpacity.toFixed(3);
        }

        const outerEl = shadowOuterRef.current;
        if (outerEl) {
          const outerScaleX =
            (0.5 + 0.5 * faceWidthFactor) *
            clamp(1 + floatHeightPx / 320, 0.9, 1.14) *
            phoneScale;
          const outerScaleY = clamp(0.92 - floatHeightPx / 280, 0.78, 1.08);
          const outerOpacity =
            lightFloorMix * (0.86 - Math.max(0, floatHeightPx) / 360);
          outerEl.style.transform = `translate3d(-50%, -50%, 0) scale(${outerScaleX.toFixed(3)}, ${outerScaleY.toFixed(3)})`;
          outerEl.style.opacity = clamp(outerOpacity, 0, 1).toFixed(3);
        }

        const darkEl = shadowObsidianRef.current;
        if (darkEl) {
          const darkScaleX = (0.46 + 0.54 * faceWidthFactor) * phoneScale;
          const darkScaleY = clamp(0.9 - floatHeightPx / 240, 0.76, 1.08);
          const darkOpacity =
            darkFloorMix * (0.78 + 0.22 * faceWidthFactor);
          darkEl.style.transform = `translate3d(-50%, -50%, 0) scale(${darkScaleX.toFixed(3)}, ${darkScaleY.toFixed(3)})`;
          darkEl.style.opacity = darkOpacity.toFixed(3);
        }
      }

      activeRenderer.render(webglScene, camera);
      activeCssRenderer.render(cssScene, camera);

      rafId = window.requestAnimationFrame(renderFrame);
    };

    const startLoop = () => {
      if (!disposed && isVisibleRef.current && modelLoaded && rafId === 0) {
        lastFrameTime = performance.now();
        rafId = window.requestAnimationFrame(renderFrame);
      }
    };
    wakeLoopRef.current = startLoop;

    // Load self-hosted Draco-compressed iPhone 15 Pro GLB
    dracoLoader = new DRACOLoader();
    dracoLoader.setDecoderPath(DRACO_DECODER_PATH);
    const gltfLoader = new GLTFLoader();
    gltfLoader.setDRACOLoader(dracoLoader);

    reportProgress(5);
    gltfLoader.load(
      MODEL_URL,
      (gltf) => {
        if (disposed) {
          disposeObject3D(gltf.scene, replacedMaterials);
          return;
        }

        const root = gltf.scene;
        root.updateMatrixWorld(true);

        const rawBox = new THREE.Box3().setFromObject(root);
        const rawCenter = rawBox.getCenter(new THREE.Vector3());
        const rawSize = rawBox.getSize(new THREE.Vector3());

        const targetHeight = compact ? 4.1 : 4.6;
        const normScale = rawSize.y > 0 ? targetHeight / rawSize.y : 1;

        root.position.set(-rawCenter.x, -rawCenter.y, -rawCenter.z);
        modelPivot.scale.setScalar(normScale);
        modelPivot.add(root);

        let screenMesh: THREE.Mesh | null = null;
        const maxAnisotropy = Math.min(
          8,
          activeRenderer.capabilities.getMaxAnisotropy(),
        );
        const oledScreenMaterial = new THREE.MeshPhysicalMaterial({
          color: 0x07080b,
          metalness: 0.1,
          roughness: 0.12,
          clearcoat: 1.0,
          clearcoatRoughness: 0.08,
          envMapIntensity: 1.25,
        });

        root.traverse((obj) => {
          if (!(obj instanceof THREE.Mesh)) {
            return;
          }
          const matNames = getMaterialNames(obj.material);

          // Hide backplate Apple trademark emblem(s)
          if (
            HIDDEN_MESH_NAMES.has(obj.name) ||
            matNames.some((name) => HIDDEN_MATERIAL_NAMES.has(name))
          ) {
            obj.visible = false;
            return;
          }

          // Replace front display surface with sleek deep OLED glass
          if (
            obj.name === SCREEN_MESH_NAME ||
            matNames.includes(SCREEN_MATERIAL_NAME)
          ) {
            screenMesh = obj;
            if (Array.isArray(obj.material)) {
              for (const m of obj.material) replacedMaterials.add(m);
            } else if (obj.material) {
              replacedMaterials.add(obj.material);
            }
            obj.material = oledScreenMaterial;
            return;
          }

          // Tune titanium frame & body metallic IBL response + texture anisotropy
          const mats = Array.isArray(obj.material)
            ? obj.material
            : [obj.material];
          for (const mat of mats) {
            if (
              mat instanceof THREE.MeshStandardMaterial ||
              mat instanceof THREE.MeshPhysicalMaterial
            ) {
              if (mat.map) {
                mat.map.anisotropy = maxAnisotropy;
                mat.map.needsUpdate = true;
              }
              if (mat.roughnessMap) {
                mat.roughnessMap.anisotropy = maxAnisotropy;
                mat.roughnessMap.needsUpdate = true;
              }
              if (mat.normalMap) {
                mat.normalMap.anisotropy = maxAnisotropy;
                mat.normalMap.needsUpdate = true;
              }
              mat.envMapIntensity = 1.15;
              mat.needsUpdate = true;
            }
          }
        });

        // Guarantee front screen ALWAYS faces +Z toward camera at rotateY = 0
        phoneGroup.updateMatrixWorld(true);
        if (screenMesh) {
          const preScreenBox = new THREE.Box3().setFromObject(screenMesh);
          const preScreenCenter = preScreenBox.getCenter(new THREE.Vector3());
          if (preScreenCenter.z < 0) {
            modelPivot.rotation.y = Math.PI;
          }

          phoneGroup.updateMatrixWorld(true);
          const alignedScreenBox = new THREE.Box3().setFromObject(screenMesh);
          const alignedCenter = alignedScreenBox.getCenter(new THREE.Vector3());
          const alignedSize = alignedScreenBox.getSize(new THREE.Vector3());

          screenCssObject.position.set(
            alignedCenter.x,
            alignedCenter.y,
            alignedScreenBox.max.z + 0.015,
          );
          screenCssObject.scale.set(
            (alignedSize.x * 0.996) / hostW,
            (alignedSize.y * 0.996) / hostH,
            1,
          );
        } else {
          // Fallback bounding calibration if screen mesh identifier is absent
          const fallbackW = targetHeight * (DOM_SCREEN_LOGICAL_W / DOM_SCREEN_LOGICAL_H) * 0.96;
          const fallbackH = targetHeight * 0.96;
          screenCssObject.position.set(0, 0, 0.2);
          screenCssObject.scale.set(fallbackW / hostW, fallbackH / hostH, 1);
        }

        modelLoaded = true;
        setPortalHost(screenHost);
        setRenderMode("webgl");
        reportProgress(100);
        startLoop();
      },
      (progressEvent) => {
        if (disposed) return;
        if (progressEvent.lengthComputable && progressEvent.total > 0) {
          const pct = (progressEvent.loaded / progressEvent.total) * 95;
          reportProgress(pct);
        } else if (progressEvent.loaded > 0) {
          const est = 90 * (1 - Math.exp(-progressEvent.loaded / 650_000));
          reportProgress(clamp(est, 5, 90));
        }
      },
      () => {
        scheduleFallback();
      },
    );

    return () => {
      disposed = true;
      wakeLoopRef.current = null;
      window.cancelAnimationFrame(fallbackScheduleId);
      if (rafId) {
        window.cancelAnimationFrame(rafId);
      }
      resizeObserver?.disconnect();
      activeRenderer.domElement.removeEventListener(
        "webglcontextlost",
        handleContextLost,
        false,
      );
      dracoLoader?.dispose();
      cssPhoneGroup.remove(screenCssObject);
      screenHost.remove();
      disposeObject3D(webglScene, replacedMaterials);
      envRenderTarget?.dispose();
      roomEnvironment?.dispose();
      pmremGenerator?.dispose();
      activeRenderer.dispose();
      activeRenderer.domElement.remove();
      activeCssRenderer.domElement.remove();
    };
  }, [compact, poseRef]);

  const isDarkChrome = activeChapter === 3;
  const isWebGLActive = renderMode === "webgl";

  return (
    <div
      ref={containerRef}
      className={`relative select-none ${
        compact ? "h-[540px] w-full" : "h-full w-full min-h-[540px]"
      }`}
    >
      {/* Subtle Obsidian Backlight Rim Halo (Ch 4 separation off #0A0A0C) */}
      <div
        ref={obsidianHaloRef}
        aria-hidden="true"
        className={`pointer-events-none absolute left-1/2 top-1/2 rounded-full blur-[30px] will-change-transform ${
          isWebGLActive ? "" : "hidden"
        }`}
        style={{
          width: compact ? "350px" : "430px",
          height: compact ? "510px" : "620px",
          opacity: 0,
          transform: "translate3d(-50%, -50%, 0)",
          background:
            "radial-gradient(ellipse 56% 64% at 50% 48%, rgba(255, 255, 255, 0.08) 0%, rgba(94, 234, 212, 0.06) 38%, rgba(10, 10, 12, 0) 72%)",
        }}
      />

      {/* Two-Tier Grounded Studio Contact Shadow / Obsidian Floor Aura */}
      <div
        ref={shadowRef}
        aria-hidden="true"
        className={`pointer-events-none absolute bottom-[10%] left-1/2 h-0 w-0 transition-opacity duration-300 will-change-transform ${
          isWebGLActive ? "opacity-100" : "opacity-0"
        }`}
        style={{
          transform: "translate3d(-50%, 0, 0)",
        }}
      >
        {/* Tier 1: Wide ultra-soft ambient floor falloff */}
        <div
          ref={shadowOuterRef}
          className="absolute left-0 top-0 rounded-full blur-[18px] will-change-transform"
          style={{
            width: compact ? "244px" : "312px",
            height: compact ? "32px" : "42px",
            transform: "translate3d(-50%, -50%, 0)",
            background:
              "radial-gradient(ellipse at center, rgba(13, 13, 16, 0.11) 0%, rgba(13, 13, 16, 0.045) 52%, rgba(13, 13, 16, 0) 76%)",
          }}
        />
        {/* Tier 2: Tighter darker core occlusion shadow directly beneath chassis */}
        <div
          ref={shadowCoreRef}
          className="absolute left-0 top-0 rounded-full blur-[7px] will-change-transform"
          style={{
            width: compact ? "142px" : "178px",
            height: compact ? "15px" : "18px",
            transform: "translate3d(-50%, -50%, 0)",
            background:
              "radial-gradient(ellipse at center, rgba(13, 13, 16, 0.22) 0%, rgba(13, 13, 16, 0.09) 54%, rgba(13, 13, 16, 0) 78%)",
          }}
        />
        {/* Obsidian dark-studio ambient floor reflection aura */}
        <div
          ref={shadowObsidianRef}
          className="absolute left-0 top-0 rounded-full blur-[16px] will-change-transform"
          style={{
            width: compact ? "226px" : "284px",
            height: compact ? "28px" : "34px",
            opacity: 0,
            transform: "translate3d(-50%, -50%, 0)",
            background:
              "radial-gradient(ellipse at center, rgba(255, 255, 255, 0.1) 0%, rgba(94, 234, 212, 0.05) 44%, rgba(10, 10, 12, 0) 74%)",
          }}
        />
      </div>

      {/* WebGL 3D iPhone 15 Pro Canvas Layer */}
      <div
        ref={webglMountRef}
        className={`pointer-events-none absolute inset-0 transition-opacity duration-500 ${
          isWebGLActive ? "opacity-100" : "opacity-0"
        }`}
      />

      {/* CSS3DRenderer Hybrid Interactive Screen Layer */}
      <div
        ref={cssMountRef}
        className={`pointer-events-none absolute inset-0 transition-opacity duration-500 ${
          isWebGLActive ? "opacity-100" : "opacity-0"
        }`}
      />

      {/* React Portal mounting the live interactive app UI at 2x Retina sharpness */}
      {portalHost &&
        isWebGLActive &&
        createPortal(
          <div
            style={{
              width: `${DOM_SCREEN_LOGICAL_W}px`,
              height: `${DOM_SCREEN_LOGICAL_H}px`,
              transform: `scale(${RETINA_SCALE})`,
              transformOrigin: "0 0",
            }}
            className={`relative overflow-hidden rounded-[38px] antialiased transition-colors duration-300 ${
              isDarkChrome ? "bg-[#111215]" : "bg-white"
            }`}
          >
            {/* Crisp iOS Status Bar */}
            <div
              aria-hidden="true"
              className={`pointer-events-none absolute inset-x-0 top-0 z-30 flex h-[38px] items-center justify-between px-5 font-display text-[11px] font-semibold tracking-[-0.01em] tabular-nums transition-colors duration-300 ${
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
              className="pointer-events-none absolute left-1/2 top-[9px] z-30 flex h-[23px] w-[88px] -translate-x-1/2 items-center justify-end rounded-full bg-[#060608] pr-[7px]"
              style={{
                boxShadow:
                  "inset 0 0 0 0.5px rgba(255, 255, 255, 0.14), 0 1px 2px rgba(0, 0, 0, 0.25)",
              }}
            >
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

            {/* Live Interactive TokoAI App Chapters */}
            <div className="relative h-full w-full">
              <PhoneAppScreens
                lang={lang}
                activeChapter={activeChapter}
                activeChannelIndex={activeChannelIndex}
                obsidianMix={isDarkChrome ? 1 : 0}
              />
            </div>

            {/* Subtle Diagonal OLED Glass Specular Reflection */}
            <div
              ref={glareRef}
              aria-hidden="true"
              className="pointer-events-none absolute -inset-[24%] z-30 will-change-transform"
              style={{
                opacity: 0.28,
                mixBlendMode: "screen",
                background:
                  "linear-gradient(116deg, rgba(255,255,255,0) 26%, rgba(255,255,255,0.2) 44%, rgba(255,255,255,0.05) 53%, rgba(255,255,255,0) 68%)",
              }}
            />

            {/* iOS Home Indicator */}
            <div
              aria-hidden="true"
              className={`pointer-events-none absolute bottom-[7px] left-1/2 z-30 h-[4px] w-[106px] -translate-x-1/2 rounded-full transition-colors duration-300 ${
                isDarkChrome ? "bg-white/35" : "bg-[#0D0D10]/25"
              }`}
            />
          </div>,
          portalHost,
        )}

      {/* Graceful CSS 3D Chassis Fallback (SSR, GLB loading, headless CI, or WebGL unavailable) */}
      {!isWebGLActive && (
        <div className="toko-phone-scene absolute inset-0 flex items-center justify-center">
          <div className="pointer-events-auto">
            <Phone3DChassis pose={fallbackPose} compact={compact}>
              <PhoneAppScreens
                lang={lang}
                activeChapter={activeChapter}
                activeChannelIndex={activeChannelIndex}
                obsidianMix={isDarkChrome ? 1 : 0}
              />
            </Phone3DChassis>
          </div>
        </div>
      )}
    </div>
  );
}

export default Phone3DWebGL;
