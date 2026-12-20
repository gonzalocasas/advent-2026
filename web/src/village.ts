// Lights, explode and camera presets for the baked village scene.
// The browser-side counterpart of the controls in village/study/viewer.py.
import { reactive } from "vue";
import type { Mesh, MeshStandardMaterial, Object3D } from "three";
import type { PluginViewer } from "@compas-dev/compas-threejs-ts";
import { clamp, dailyLight, finaleLight, scheduledLighting, type Mode } from "./lighting";

type Vec = [number, number, number];
export interface View {
  position: Vec;
  target: Vec;
}

/** scene.json, written by village/study/site_export.py. */
export interface SceneInfo {
  background: string;
  darkWindow: string;
  explodeSeconds: number;
  houses: Record<string, { reveal: number; position: number }>;
  windows: { guid: string; house: number; pixel: number }[];
  moving: { guid: string; offset: Vec }[];
  cameras: Record<string, View>;
  explodeCamera: View;
}

interface Window {
  guid: string;
  reveal: number;
  house: number;
  pixel: number;
  position: number;
  materials: MeshStandardMaterial[] | null;
  painted: string;
}

interface Moving {
  guid: string;
  offset: Vec;
  object: Object3D | null;
  base: Vec;
}

function ease(t: number): number {
  return t * t * (3 - 2 * t);
}

function hexRgb(hex: string): Vec {
  const n = parseInt(hex.slice(1), 16);
  return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
}

function materialsOf(object: Object3D): MeshStandardMaterial[] {
  const found: MeshStandardMaterial[] = [];
  object.traverse((child) => {
    const mesh = child as Mesh;
    if (!mesh.isMesh) return;
    for (const material of Array.isArray(mesh.material) ? mesh.material : [mesh.material]) {
      if ((material as MeshStandardMaterial).isMeshStandardMaterial) found.push(material as MeshStandardMaterial);
    }
  });
  return found;
}

/** What the panel shows and changes. */
export interface VillageState {
  day: number;
  mode: Mode;
  live: boolean;
  playing: boolean;
  exploded: boolean;
}

export class Village {
  readonly state: VillageState = reactive({ day: 0, mode: "daily", live: true, playing: false, exploded: false });
  readonly viewNames: string[];
  private viewer: PluginViewer | null = null;
  private readonly windows: Window[];
  private readonly moving: Moving[];
  private readonly dark: Vec;
  private started: number | null = null;
  private explodeAt = 0;
  private lastFrame = 0;
  private frame = 0;

  constructor(private readonly info: SceneInfo) {
    this.viewNames = Object.keys(info.cameras);
    this.dark = hexRgb(info.darkWindow);
    this.windows = info.windows.map((w) => ({
      ...w,
      reveal: info.houses[w.house].reveal,
      position: info.houses[w.house].position,
      materials: null,
      painted: "",
    }));
    this.moving = info.moving.map((m) => ({ ...m, object: null, base: [0, 0, 0] }));
  }

  /** Called from the plugin's setup, before any geometry arrives. */
  attach(viewer: PluginViewer): () => void {
    this.viewer = viewer;
    const loop = (now: number) => {
      this.frame = requestAnimationFrame(loop);
      this.tick(now / 1000);
    };
    this.frame = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(this.frame);
  }

  setView(name: string): void {
    this.camera(this.info.cameras[name]);
  }

  setDay(day: number): void {
    const keepPlaying = this.state.mode === "daily" && this.started !== null && day > 0;
    this.state.day = Math.max(0, Math.min(24, Math.round(day)));
    this.state.live = false;
    this.state.mode = "daily";
    this.started = keepPlaying ? performance.now() / 1000 : null;
    this.state.playing = this.started !== null;
    this.repaint();
  }

  play(mode: Mode): void {
    this.state.live = false;
    this.state.mode = mode;
    this.started = mode === "finale" || this.state.day > 0 ? performance.now() / 1000 : null;
    this.state.playing = this.started !== null;
    this.repaint();
  }

  pause(): void {
    this.state.live = false;
    this.started = null;
    this.state.playing = false;
  }

  followCalendar(): void {
    this.state.live = true;
    this.started = null;
    this.state.playing = false;
    this.repaint();
  }

  setExploded(value: boolean): void {
    this.state.exploded = value;
    if (value) this.camera(this.info.explodeCamera);
  }

  private camera(view: View): void {
    const [x, y, z] = view.position;
    const [tx, ty, tz] = view.target;
    this.viewer?.camera.set({ position: { x, y, z }, target: { x: tx, y: ty, z: tz } });
  }

  private repaint(): void {
    for (const w of this.windows) w.painted = "";
  }

  private tick(now: number): void {
    const dt = this.lastFrame ? Math.min(now - this.lastFrame, 0.1) : 0;
    this.lastFrame = now;
    this.stepExplode(dt);
    if (this.state.live) {
      const [day, mode, elapsed] = scheduledLighting(Date.now());
      this.state.day = day;
      this.state.mode = mode;
      this.paint(elapsed);
    } else {
      this.paint(this.started === null ? 0 : now - this.started);
    }
  }

  private paint(seconds: number): void {
    const { day, mode } = this.state;
    for (const w of this.windows) {
      if (!w.materials) {
        const object = this.viewer?.three.object(w.guid);
        if (!object) continue;
        w.materials = materialsOf(object);
      }
      const [level, r, g, b] =
        mode === "finale" ? finaleLight(w.position, w.pixel, seconds) : dailyLight(day, w.reveal, w.house, w.pixel, seconds);
      const key = `${level.toFixed(3)} ${r.toFixed(3)} ${g.toFixed(3)} ${b.toFixed(3)}`;
      if (key === w.painted) continue;
      w.painted = key;
      const weight = clamp(level);
      const [dr, dg, db] = this.dark;
      for (const material of w.materials) {
        material.color.setRGB(dr + (r - dr) * weight, dg + (g - dg) * weight, db + (b - db) * weight, "srgb");
        material.emissive.setRGB(r, g, b, "srgb");
        material.emissiveIntensity = level;
      }
    }
  }

  private stepExplode(dt: number): void {
    const target = this.state.exploded ? 1 : 0;
    const before = this.explodeAt;
    if (before !== target) {
      const step = dt / this.info.explodeSeconds;
      this.explodeAt = target > before ? Math.min(target, before + step) : Math.max(target, before - step);
    }
    const amount = ease(this.explodeAt);
    for (const m of this.moving) {
      if (!m.object) {
        const object = this.viewer?.three.object(m.guid);
        if (!object) continue;
        m.object = object;
        m.base = [object.position.x, object.position.y, object.position.z];
      }
      if (before === this.explodeAt && !this.explodeAt) continue;
      m.object.position.set(
        m.base[0] + m.offset[0] * amount,
        m.base[1] + m.offset[1] * amount,
        m.base[2] + m.offset[2] * amount,
      );
    }
  }
}
