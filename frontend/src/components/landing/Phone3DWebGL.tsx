"use client";

import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { Phone3DChassis } from "./Phone3DChassis";
import { PhoneAppScreens } from "./PhoneAppScreens";
import {
  preloadProductImages,
  renderPhoneScreen,
  SCREEN_CANVAS_H,
  SCREEN_CANVAS_W,
  SCREEN_LOGICAL_H,
  SCREEN_LOGICAL_W,
  type BusinessPresetId,
  type PhoneScreenRenderState,
  type ScreenHitRect,
} from "./phone-screen-renderer";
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

const CAMERA_FOV = 32;
const CAMERA_NEAR = 0.1;
const CAMERA_FAR = 100;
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
  const shadowRef = useRef<HTMLDivElement | null>(null);
  const shadowCoreRef = useRef<HTMLDivElement | null>(null);
  const shadowOuterRef = useRef<HTMLDivElement | null>(null);
  const shadowObsidianRef = useRef<HTMLDivElement | null>(null);
  const obsidianHaloRef = useRef<HTMLDivElement | null>(null);

  const [renderMode, setRenderMode] = useState<RenderMode>("loading");
  const [fallbackPose, setFallbackPose] = useState<Phone3DPose>(
    DEFAULT_FALLBACK_POSE,
  );

  // Interactive phone UI state (redraws 4x CanvasTexture only on user/chapter changes)
  const [selectedPreset, setSelectedPreset] =
    useState<BusinessPresetId>("beauty");
  const [khqrChecked, setKhqrChecked] = useState(false);
  const [aiPaused, setAiPaused] = useState(true);

  const isVisibleRef = useRef(isVisible);
  const cursorRefProp = useRef(cursorRef);
  const onLoadProgressRef = useRef(onLoadProgress);
  const wakeLoopRef = useRef<(() => void) | null>(null);
  const redrawScreenRef = useRef<(() => void) | null>(null);
  const screenStateRef = useRef<PhoneScreenRenderState>({
    activeChapter,
    activeChannelIndex,
    lang,
    selectedPreset,
    khqrChecked,
    aiPaused,
  });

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

  // Redraw the 4x HiDPI CanvasTexture whenever screen inputs change (zero per-frame overhead)
  useEffect(() => {
    screenStateRef.current = {
      activeChapter,
      activeChannelIndex,
      lang,
      selectedPreset,
      khqrChecked,
      aiPaused,
    };
    redrawScreenRef.current?.();
  }, [
    activeChapter,
    activeChannelIndex,
    lang,
    selectedPreset,
    khqrChecked,
    aiPaused,
  ]);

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

  // Main photorealistic WebGL rig with 4x HiDPI CanvasTexture OLED display & raycast interaction
  useEffect(() => {
    const container = containerRef.current;
    const webglMount = webglMountRef.current;
    if (!container || !webglMount) {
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
    let pmremGenerator: THREE.PMREMGenerator | null = null;
    let roomEnvironment: RoomEnvironment | null = null;
    let envRenderTarget: THREE.WebGLRenderTarget | null = null;
    let dracoLoader: DRACOLoader | null = null;
    let resizeObserver: ResizeObserver | null = null;
    let rafId = 0;

    const webglScene = new THREE.Scene();
    const replacedMaterials = new Set<THREE.Material>();

    try {
      renderer = new THREE.WebGLRenderer({
        antialias: true,
        alpha: true,
        powerPreference: "high-performance",
      });
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2.5));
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
      canvas.style.pointerEvents = "auto";
      canvas.style.touchAction = "pan-y";
      webglMount.appendChild(canvas);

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
      scheduleFallback();
      return () => {
        disposed = true;
        window.cancelAnimationFrame(fallbackScheduleId);
      };
    }

    const activeRenderer = renderer;

    // Dedicated 4x HiDPI offscreen canvas (1120 × 2420) for razor-sharp WebGL OLED display
    const offscreenCanvas = document.createElement("canvas");
    offscreenCanvas.width = SCREEN_CANVAS_W;
    offscreenCanvas.height = SCREEN_CANVAS_H;
    const screenCtx = offscreenCanvas.getContext("2d");

    const screenTexture = new THREE.CanvasTexture(offscreenCanvas);
    screenTexture.colorSpace = THREE.SRGBColorSpace;
    screenTexture.generateMipmaps = true;
    screenTexture.minFilter = THREE.LinearMipmapLinearFilter;
    screenTexture.magFilter = THREE.LinearFilter;
    screenTexture.anisotropy = Math.min(
      16,
      activeRenderer.capabilities.getMaxAnisotropy(),
    );

    let activeHitRects: ScreenHitRect[] = [];
    let screenPlaneMesh: THREE.Mesh | null = null;
    let lastFacingDot = 1;

    const redrawScreen = () => {
      if (disposed || !screenCtx) return;
      activeHitRects = renderPhoneScreen(screenCtx, screenStateRef.current);
      screenTexture.needsUpdate = true;
    };
    redrawScreenRef.current = redrawScreen;

    // Initial draw + redraw once webfonts and real studio product photos finish loading
    redrawScreen();
    const unsubscribeImages = preloadProductImages(() => {
      if (!disposed) {
        redrawScreen();
      }
    });
    if (typeof document !== "undefined" && document.fonts?.ready) {
      void document.fonts.ready.then(() => {
        if (!disposed) {
          redrawScreen();
        }
      });
    }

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
    const targetHeight = compact ? 4.1 : 4.6;
    const camera = new THREE.PerspectiveCamera(
      CAMERA_FOV,
      1,
      CAMERA_NEAR,
      CAMERA_FAR,
    );
    camera.position.set(0, 0, cameraZ);

    // Match CSS rotateY -> rotateX -> rotateZ choreography order
    const phoneGroup = new THREE.Group();
    phoneGroup.rotation.order = "YXZ";
    const modelPivot = new THREE.Group();
    phoneGroup.add(modelPivot);
    webglScene.add(phoneGroup);

    let stageWidth = Math.max(1, container.clientWidth);
    let stageHeight = Math.max(1, container.clientHeight);
    let modelLoaded = false;

    const updateSize = () => {
      const rect = container.getBoundingClientRect();
      stageWidth = Math.max(1, Math.round(rect.width));
      stageHeight = Math.max(1, Math.round(rect.height));

      camera.aspect = stageWidth / stageHeight;
      camera.updateProjectionMatrix();

      activeRenderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2.5));
      activeRenderer.setSize(stageWidth, stageHeight, false);
    };

    updateSize();
    resizeObserver = new ResizeObserver(updateSize);
    resizeObserver.observe(container);

    // Scratch vectors & raycaster allocated once (zero per-frame GC pressure)
    const frontNormal = new THREE.Vector3();
    const toCamera = new THREE.Vector3();
    const raycaster = new THREE.Raycaster();
    const pointerNdc = new THREE.Vector2();
    const fovTanHalf = Math.tan(THREE.MathUtils.degToRad(CAMERA_FOV) / 2);

    const hitTestScreen = (
      clientX: number,
      clientY: number,
    ): ScreenHitRect | null => {
      if (
        disposed ||
        !modelLoaded ||
        !screenPlaneMesh ||
        lastFacingDot <= 0.1 ||
        activeHitRects.length === 0
      ) {
        return null;
      }

      const rect = activeRenderer.domElement.getBoundingClientRect();
      if (rect.width <= 0 || rect.height <= 0) {
        return null;
      }

      pointerNdc.set(
        ((clientX - rect.left) / rect.width) * 2 - 1,
        -((clientY - rect.top) / rect.height) * 2 + 1,
      );

      raycaster.setFromCamera(pointerNdc, camera);
      const intersections = raycaster.intersectObject(screenPlaneMesh, false);
      if (intersections.length === 0) {
        return null;
      }

      const uv = intersections[0]?.uv;
      if (!uv) {
        return null;
      }

      const logicalX = uv.x * SCREEN_LOGICAL_W;
      const logicalY = (1 - uv.y) * SCREEN_LOGICAL_H;

      for (const hit of activeHitRects) {
        if (
          logicalX >= hit.x &&
          logicalX <= hit.x + hit.w &&
          logicalY >= hit.y &&
          logicalY <= hit.y + hit.h
        ) {
          return hit;
        }
      }
      return null;
    };

    let lastCursorStr = "";
    const setCanvasCursor = (nextCursor: string) => {
      if (nextCursor !== lastCursorStr) {
        activeRenderer.domElement.style.cursor = nextCursor;
        lastCursorStr = nextCursor;
      }
    };

    const handlePointerMove = (event: PointerEvent) => {
      const hit = hitTestScreen(event.clientX, event.clientY);
      setCanvasCursor(hit ? "pointer" : "");
    };

    const handlePointerLeave = () => {
      setCanvasCursor("");
    };

    const handleCanvasClick = (event: MouseEvent) => {
      const hit = hitTestScreen(event.clientX, event.clientY);
      if (!hit) {
        return;
      }

      switch (hit.action.type) {
        case "selectPreset":
          setSelectedPreset(hit.action.presetId);
          setKhqrChecked(false);
          break;
        case "toggleKhqrCheck":
          setKhqrChecked((prev) => !prev);
          break;
        case "toggleAiPaused":
          setAiPaused((prev) => !prev);
          break;
      }
    };

    const handleContextLost = (event: Event) => {
      event.preventDefault();
      if (rafId) {
        window.cancelAnimationFrame(rafId);
        rafId = 0;
      }
      scheduleFallback();
    };

    const domCanvas = activeRenderer.domElement;
    domCanvas.addEventListener("pointermove", handlePointerMove, {
      passive: true,
    });
    domCanvas.addEventListener("pointerleave", handlePointerLeave, {
      passive: true,
    });
    domCanvas.addEventListener("click", handleCanvasClick);
    domCanvas.addEventListener("webglcontextlost", handleContextLost, false);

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
      const targetCx =
        cursor && cursor.active ? clamp(cursor.x * 2 - 1, -1, 1) : 0;
      const targetCy =
        cursor && cursor.active ? clamp(cursor.y * 2 - 1, -1, 1) : 0;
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

      // Track front-facing dot for pointer hit-testing during 360-degree flip
      frontNormal.set(0, 0, 1).applyQuaternion(phoneGroup.quaternion).normalize();
      toCamera.subVectors(camera.position, phoneGroup.position).normalize();
      lastFacingDot = frontNormal.dot(toCamera);
      if (lastFacingDot <= 0.1) {
        setCanvasCursor("");
      }

      // Subtle monochrome Obsidian backlight rim separation (strictly scales with obsidianMix)
      const obsidianHaloEl = obsidianHaloRef.current;
      if (obsidianHaloEl) {
        const haloScale = clamp(p.scale, 0.78, 1.08);
        obsidianHaloEl.style.transform = `translate3d(calc(-50% + ${p.x.toFixed(2)}px), calc(-50% + ${p.y.toFixed(2)}px), 0) scale(${haloScale.toFixed(3)})`;
        obsidianHaloEl.style.opacity = obsidian.toFixed(3);
      }

      // Tight Apple-style studio contact shadow grounded closely under the phone base
      const shadowEl = shadowRef.current;
      if (shadowEl) {
        const ryRad = THREE.MathUtils.degToRad(p.rotateY);
        const faceWidthFactor = 0.36 + 0.64 * Math.abs(Math.cos(ryRad));
        const floatHeightPx = -p.y;
        const heightScale = clamp(1 - floatHeightPx / 180, 0.82, 1.1);
        const phoneScale = clamp(p.scale, 0.76, 1.08);
        const shadowDropY = Math.round((1 - phoneScale) * -14);

        shadowEl.style.transform = `translate3d(calc(-50% + ${p.x.toFixed(2)}px), ${shadowDropY}px, 0)`;

        const darkFloorMix = clamp((obsidian - 0.38) / 0.34, 0, 1);
        const lightFloorMix = 1 - darkFloorMix;
        const heightOpacity = clamp(1 - floatHeightPx / 260, 0.72, 1.05);

        const coreEl = shadowCoreRef.current;
        if (coreEl) {
          const coreScaleX = faceWidthFactor * heightScale * phoneScale;
          const coreScaleY = clamp(0.88 - floatHeightPx / 210, 0.72, 1.08);
          const coreOpacity =
            lightFloorMix * heightOpacity * (0.76 + 0.24 * faceWidthFactor);
          coreEl.style.transform = `translate3d(-50%, -50%, 0) scale(${coreScaleX.toFixed(3)}, ${coreScaleY.toFixed(3)})`;
          coreEl.style.opacity = coreOpacity.toFixed(3);
        }

        const outerEl = shadowOuterRef.current;
        if (outerEl) {
          const outerScaleX =
            (0.52 + 0.48 * faceWidthFactor) *
            clamp(1 + floatHeightPx / 340, 0.9, 1.12) *
            phoneScale;
          const outerScaleY = clamp(0.92 - floatHeightPx / 300, 0.8, 1.06);
          const outerOpacity =
            lightFloorMix * (0.88 - Math.max(0, floatHeightPx) / 380);
          outerEl.style.transform = `translate3d(-50%, -50%, 0) scale(${outerScaleX.toFixed(3)}, ${outerScaleY.toFixed(3)})`;
          outerEl.style.opacity = clamp(outerOpacity, 0, 1).toFixed(3);
        }

        const darkEl = shadowObsidianRef.current;
        if (darkEl) {
          const darkScaleX = (0.48 + 0.52 * faceWidthFactor) * phoneScale;
          const darkScaleY = clamp(0.9 - floatHeightPx / 260, 0.78, 1.06);
          const darkOpacity =
            darkFloorMix * (0.78 + 0.22 * faceWidthFactor);
          darkEl.style.transform = `translate3d(-50%, -50%, 0) scale(${darkScaleX.toFixed(3)}, ${darkScaleY.toFixed(3)})`;
          darkEl.style.opacity = darkOpacity.toFixed(3);
        }
      }

      activeRenderer.render(webglScene, camera);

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

        const normScale = rawSize.y > 0 ? targetHeight / rawSize.y : 1;

        root.position.set(-rawCenter.x, -rawCenter.y, -rawCenter.z);
        modelPivot.scale.setScalar(normScale);
        modelPivot.add(root);

        let screenMesh: THREE.Mesh | null = null;
        const maxAnisotropy = Math.min(
          16,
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

          // Replace front display surface with sleek deep OLED bezel backing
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

        const screenMaterial = new THREE.MeshBasicMaterial({
          map: screenTexture,
          transparent: true,
          side: THREE.FrontSide,
          toneMapped: false,
        });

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

          const screenGeometry = new THREE.PlaneGeometry(
            alignedSize.x * 0.994,
            alignedSize.y * 0.994,
          );
          screenPlaneMesh = new THREE.Mesh(screenGeometry, screenMaterial);
          screenPlaneMesh.position.set(
            alignedCenter.x,
            alignedCenter.y,
            alignedScreenBox.max.z + 0.012,
          );
          phoneGroup.add(screenPlaneMesh);
        } else {
          // Fallback bounding calibration if screen mesh identifier is absent
          const fallbackW =
            targetHeight * (SCREEN_LOGICAL_W / SCREEN_LOGICAL_H) * 0.96;
          const fallbackH = targetHeight * 0.96;
          const screenGeometry = new THREE.PlaneGeometry(fallbackW, fallbackH);
          screenPlaneMesh = new THREE.Mesh(screenGeometry, screenMaterial);
          screenPlaneMesh.position.set(0, 0, 0.2);
          phoneGroup.add(screenPlaneMesh);
        }

        // Ensure texture reflects latest React state right as WebGL activates
        redrawScreen();

        modelLoaded = true;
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
      redrawScreenRef.current = null;
      unsubscribeImages();
      window.cancelAnimationFrame(fallbackScheduleId);
      if (rafId) {
        window.cancelAnimationFrame(rafId);
      }
      resizeObserver?.disconnect();
      domCanvas.removeEventListener("pointermove", handlePointerMove);
      domCanvas.removeEventListener("pointerleave", handlePointerLeave);
      domCanvas.removeEventListener("click", handleCanvasClick);
      domCanvas.removeEventListener("webglcontextlost", handleContextLost, false);
      dracoLoader?.dispose();
      disposeObject3D(webglScene, replacedMaterials);
      screenTexture.dispose();
      envRenderTarget?.dispose();
      roomEnvironment?.dispose();
      pmremGenerator?.dispose();
      activeRenderer.dispose();
      domCanvas.remove();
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

      {/* Tight Grounded Apple-Style Contact Shadow / Obsidian Floor Aura */}
      <div
        ref={shadowRef}
        aria-hidden="true"
        className={`pointer-events-none absolute ${
          compact ? "bottom-[11.2%]" : "bottom-[14.2%]"
        } left-1/2 h-0 w-0 transition-opacity duration-300 will-change-transform ${
          isWebGLActive ? "opacity-100" : "opacity-0"
        }`}
        style={{
          transform: "translate3d(-50%, 0, 0)",
        }}
      >
        {/* Tier 1: Subtle soft ambient contact falloff (0.06 outer) */}
        <div
          ref={shadowOuterRef}
          className="absolute left-0 top-0 rounded-full blur-[12px] will-change-transform"
          style={{
            width: compact ? "196px" : "236px",
            height: compact ? "20px" : "24px",
            transform: "translate3d(-50%, -50%, 0)",
            background:
              "radial-gradient(ellipse at center, rgba(13, 13, 16, 0.06) 0%, rgba(13, 13, 16, 0.024) 54%, rgba(13, 13, 16, 0) 78%)",
          }}
        />
        {/* Tier 2: Crisp tighter core occlusion directly under titanium chin (0.12 core) */}
        <div
          ref={shadowCoreRef}
          className="absolute left-0 top-0 rounded-full blur-[5px] will-change-transform"
          style={{
            width: compact ? "118px" : "146px",
            height: compact ? "10px" : "12px",
            transform: "translate3d(-50%, -50%, 0)",
            background:
              "radial-gradient(ellipse at center, rgba(13, 13, 16, 0.12) 0%, rgba(13, 13, 16, 0.045) 56%, rgba(13, 13, 16, 0) 80%)",
          }}
        />
        {/* Obsidian dark-studio ambient floor reflection aura */}
        <div
          ref={shadowObsidianRef}
          className="absolute left-0 top-0 rounded-full blur-[12px] will-change-transform"
          style={{
            width: compact ? "188px" : "224px",
            height: compact ? "20px" : "24px",
            opacity: 0,
            transform: "translate3d(-50%, -50%, 0)",
            background:
              "radial-gradient(ellipse at center, rgba(255, 255, 255, 0.08) 0%, rgba(94, 234, 212, 0.04) 46%, rgba(10, 10, 12, 0) 76%)",
          }}
        />
      </div>

      {/* WebGL 3D iPhone 15 Pro + 4x HiDPI CanvasTexture OLED Canvas Layer */}
      <div
        ref={webglMountRef}
        className={`pointer-events-none absolute inset-0 transition-opacity duration-500 ${
          isWebGLActive ? "opacity-100" : "opacity-0"
        }`}
      />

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
