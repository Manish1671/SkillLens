import {
  AdditiveBlending,
  BoxGeometry,
  BufferGeometry,
  CanvasTexture,
  CircleGeometry,
  Color,
  CylinderGeometry,
  DirectionalLight,
  Float32BufferAttribute,
  Group,
  HemisphereLight,
  IcosahedronGeometry,
  InstancedBufferAttribute,
  InstancedMesh,
  type Material,
  MathUtils,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
  MeshLambertMaterial,
  Object3D,
  PCFShadowMap,
  PerspectiveCamera,
  PlaneGeometry,
  Quaternion,
  Raycaster,
  RingGeometry,
  Scene,
  ShadowMaterial,
  Vector2,
  Vector3,
  WebGLRenderer,
} from "three";

import { along, planCity, STEP, type City, type CityLine, type CityStation, type Spot } from "@/lib/city/layout";
import type { AreaKey, AreaLine } from "@/lib/types";

/** Where the camera looks from. `shift` moves the city inside the frame, to leave room for text. */
export type Shot = {
  x: number;
  y: number;
  z: number;
  distance: number;
  yaw: number;
  pitch: number;
  shiftX?: number;
  shiftY?: number;
};
export type Hit = { area: AreaKey; station: CityStation };
export type CityOptions = {
  lines: AreaLine[];
  score: number | null;
  night: boolean;
  /** No motion at all: draw only when something changes. */
  still: boolean;
  /** Raise the buildings from the ground on arrival. */
  grow: boolean;
  onHover?: (hit: Hit | null) => void;
  onFrame?: (scene: CityScene) => void;
};

const FLOOR = 0.13;
const TRACK_Y = 1.15;
const UP = new Vector3(0, 1, 0);
const DAY = {
  block: new Color("#f7f8fa"),
  open: new Color("#dfe3e9"),
  train: new Color("#ffffff"),
  tree: new Color("#8fc3a2"),
  river: new Color("#a9d3e6"),
  pillar: new Color("#cfd4dc"),
  sky: new Color("#ffffff"),
  ground: new Color("#c3cbd8"),
  sun: new Color("#fff0d9"),
  glass: new Color("#aebfd6"),
};
const NIGHT = {
  block: new Color("#46526e"),
  open: new Color("#566380"),
  train: new Color("#f3f5fb"),
  tree: new Color("#2f5c50"),
  river: new Color("#2a4a66"),
  pillar: new Color("#2a3140"),
  sky: new Color("#8791ab"),
  ground: new Color("#141926"),
  sun: new Color("#9db4ff"),
  glass: new Color("#4a5670"),
};

const ease = (value: number) => 1 - (1 - value) ** 3;
const spring = (value: number) => {
  if (value <= 0) return 0;
  if (value >= 1) return 1;
  const back = value - 1;
  return 1 + 2.1 * back ** 3 + 1.1 * back ** 2;
};
const damp = (from: number, to: number, speed: number, delta: number) =>
  MathUtils.lerp(from, to, 1 - Math.exp(-speed * delta));

function glowTexture() {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 64;
  const context = canvas.getContext("2d")!;
  const fade = context.createRadialGradient(32, 32, 0, 32, 32, 32);
  fade.addColorStop(0, "rgba(255,255,255,0.85)");
  fade.addColorStop(0.35, "rgba(255,255,255,0.28)");
  fade.addColorStop(1, "rgba(255,255,255,0)");
  context.fillStyle = fade;
  context.fillRect(0, 0, 64, 64);
  return new CanvasTexture(canvas);
}

/** A flat band with thickness that follows a route: tracks and the river. */
function ribbon(points: Spot[], half: number, top: number, thick: number) {
  const positions: number[] = [];
  const index: number[] = [];
  points.forEach((point, step) => {
    const a = points[Math.max(0, step - 1)];
    const b = points[Math.min(points.length - 1, step + 1)];
    const length = Math.hypot(b.x - a.x, b.z - a.z) || 1;
    const nx = (-(b.z - a.z) / length) * half;
    const nz = ((b.x - a.x) / length) * half;
    const left = [point.x + nx, point.z + nz];
    const right = [point.x - nx, point.z - nz];
    // Top edge twice and sides twice, so the faces keep hard edges.
    positions.push(
      left[0], top, left[1], right[0], top, right[1],
      left[0], top, left[1], left[0], top - thick, left[1],
      right[0], top, right[1], right[0], top - thick, right[1],
    );
    if (step === 0) return;
    const now = step * 6;
    const old = now - 6;
    index.push(old, now, old + 1, now, now + 1, old + 1);
    index.push(old + 2, old + 3, now + 2, now + 2, old + 3, now + 3);
    index.push(old + 4, now + 4, old + 5, now + 4, now + 5, old + 5);
  });
  const geometry = new BufferGeometry();
  geometry.setAttribute("position", new Float32BufferAttribute(positions, 3));
  geometry.setIndex(index);
  geometry.computeVertexNormals();
  return geometry;
}

type Train = { cars: Mesh[]; beam: Mesh; at: number; way: 1 | -1; line: CityLine };
type LineParts = {
  item: CityLine;
  tone: Color;
  group: Group;
  covered: Mesh<BufferGeometry, MeshLambertMaterial>;
  open: Mesh<BufferGeometry, MeshLambertMaterial>;
  houses: InstancedMesh<BoxGeometry, MeshLambertMaterial>;
  dim: { value: number };
  wantDim: number;
  pulse: Mesh<RingGeometry, MeshBasicMaterial> | null;
};

/**
 * The placement map as a small city. Every skill is a building as tall as its score, every area
 * a train line, and the tower in the middle has one lit floor for each point out of 100.
 */
export class CityScene {
  private renderer: WebGLRenderer;
  private scene = new Scene();
  private camera = new PerspectiveCamera(26, 1, 1, 400);
  private city: City;
  private hemi = new HemisphereLight(0xffffff, 0xffffff, 1);
  private sun = new DirectionalLight(0xffffff, 1);
  private shade = new ShadowMaterial({ opacity: 0.2, transparent: true, depthWrite: false });
  private uniforms = { uNight: { value: 0 } };
  private parts: LineParts[] = [];
  private trains: Train[] = [];
  private blocks!: InstancedMesh<BoxGeometry, MeshLambertMaterial>;
  private trees!: InstancedMesh;
  private floors!: InstancedMesh<BoxGeometry, MeshLambertMaterial>;
  private empty!: InstancedMesh<BoxGeometry, MeshBasicMaterial>;
  private glows: { material: MeshBasicMaterial; strength: number }[] = [];
  private painted: { material: MeshLambertMaterial; day: Color; night: Color }[] = [];
  private ring: Mesh<RingGeometry, MeshBasicMaterial>;
  private glow = glowTexture();
  private raycaster = new Raycaster();
  private pointer = new Vector2(0, 0);
  private lean = new Vector2(0, 0);
  private spin = 0;
  private spinWant = 0;
  private shot: Shot;
  private wanted: Shot;
  private night: number;
  private nightWant: number;
  private age: number;
  private frame = 0;
  private last = 0;
  private running = false;
  private hovered: string | null = null;
  private size = { width: 1, height: 1 };
  private slow = 0;
  private ratio = Math.min(window.devicePixelRatio || 1, 1.75);
  private helper = new Object3D();
  private scratch = new Vector3();

  constructor(
    canvas: HTMLCanvasElement,
    private options: CityOptions,
  ) {
    this.renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "high-performance" });
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = PCFShadowMap;
    this.renderer.shadowMap.autoUpdate = false;
    this.renderer.setPixelRatio(this.ratio);
    this.city = planCity(options.lines, options.score);
    this.night = this.nightWant = options.night ? 1 : 0;
    this.age = options.grow && !options.still ? 0 : 99;
    this.shot = { x: 0, y: 3, z: 0, distance: 150, yaw: -0.5, pitch: 0.75 };
    this.wanted = { ...this.shot };

    this.sun.position.set(-26, 42, 22);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(2048, 2048);
    this.sun.shadow.bias = -0.0008;
    this.sun.shadow.normalBias = 0.04;
    this.sun.shadow.radius = 5;
    Object.assign(this.sun.shadow.camera, { left: -46, right: 46, top: 34, bottom: -34, near: 1, far: 120 });
    const ground = new Mesh(new PlaneGeometry(260, 260), this.shade);
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    this.scene.add(this.hemi, this.sun, ground);

    this.addTown();
    this.city.lines.forEach((item) => this.addLine(item));
    this.addTower();
    this.ring = new Mesh(
      new RingGeometry(1.0, 1.28, 40),
      new MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false }),
    );
    this.ring.rotation.x = -Math.PI / 2;
    this.scene.add(this.ring);
    this.paint();
    this.raise();
  }

  /* ---------- building ---------- */

  private lambert(day: Color, night: Color) {
    const material = new MeshLambertMaterial({ color: day });
    this.painted.push({ material, day, night });
    return material;
  }

  /** Windows drawn in the shader from the position on the wall, so any building size works. */
  private withWindows(material: MeshLambertMaterial, dim?: { value: number }) {
    material.onBeforeCompile = (shader) => {
      shader.uniforms.uNight = this.uniforms.uNight;
      shader.uniforms.uDim = dim ?? { value: 0 };
      shader.vertexShader = shader.vertexShader
        .replace("#include <common>", "#include <common>\nattribute vec4 aLit; varying vec4 vLit; varying vec3 vSpot; varying vec3 vFace; varying float vSeed;")
        .replace(
          "#include <begin_vertex>",
          `#include <begin_vertex>
          vLit = aLit; vFace = normal; vSpot = (instanceMatrix * vec4(transformed, 1.0)).xyz;
          vSeed = instanceMatrix[3].x * 3.17 + instanceMatrix[3].z * 7.31;`,
        );
      shader.fragmentShader = shader.fragmentShader
        .replace("#include <common>", "#include <common>\nuniform float uNight; uniform float uDim; varying vec4 vLit; varying vec3 vSpot; varying vec3 vFace; varying float vSeed;")
        .replace(
          "#include <emissivemap_fragment>",
          `#include <emissivemap_fragment>
          float wall = step(abs(vFace.y), 0.5);
          vec2 grid = vec2((abs(vFace.x) > 0.5 ? vSpot.z : vSpot.x) * 2.7, vSpot.y * 2.3);
          vec2 cell = floor(grid); vec2 part = fract(grid);
          float pane = step(0.24, part.x) * step(part.x, 0.76) * step(0.24, part.y) * step(part.y, 0.72);
          float blur = smoothstep(0.3, 0.75, max(fwidth(grid.x), fwidth(grid.y)));
          pane = mix(pane, 0.25, blur) * wall;
          float roll = fract(sin(dot(cell, vec2(12.99, 78.23)) + vSeed) * 43758.55);
          float on = mix(step(roll, vLit.a), vLit.a * 0.8, blur);
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(dot(diffuseColor.rgb, vec3(0.33))) * mix(1.0, 0.7, uNight) + mix(0.12, 0.0, uNight), uDim * 0.8);
          diffuseColor.rgb *= 1.0 - pane * 0.16 * (1.0 - uNight);
          totalEmissiveRadiance += vLit.rgb * pane * on * uNight * 1.25 * (1.0 - uDim * 0.8);`,
        );
    };
    return material;
  }

  private addTown() {
    const { blocks, trees, river } = this.city;
    const geometry = new BoxGeometry(1, 1, 1).translate(0, 0.5, 0);
    const lit = new Float32Array(blocks.length * 4);
    blocks.forEach((_, index) => lit.set([1, 0.78, 0.45, 0.16 + ((index * 37) % 20) / 100], index * 4));
    geometry.setAttribute("aLit", new InstancedBufferAttribute(lit, 4));
    this.blocks = new InstancedMesh(geometry, this.withWindows(this.lambert(DAY.block, NIGHT.block)), blocks.length);
    this.blocks.castShadow = this.blocks.receiveShadow = true;
    this.trees = new InstancedMesh(new IcosahedronGeometry(0.36, 1), this.lambert(DAY.tree, NIGHT.tree), trees.length);
    this.trees.castShadow = true;
    const water = new Mesh(ribbon(river, 1.9, 0.02, 0.02), this.lambert(DAY.river, NIGHT.river));
    water.receiveShadow = true;
    this.blocks.frustumCulled = this.trees.frustumCulled = false;
    this.scene.add(this.blocks, this.trees, water);
  }

  private addLine(item: CityLine) {
    const css = getComputedStyle(document.documentElement);
    const [r, g, b] = css.getPropertyValue(`--${item.line.key}`).trim().split(/\s+/).map(Number);
    const tone = new Color().setRGB((r || 90) / 255, (g || 90) / 255, (b || 90) / 255, "srgb");
    // Amber turns to brown in shade, so it starts brighter here.
    if (item.line.key === "aptitude") tone.set("#ffb52e");
    const group = new Group();
    const dim = { value: 0 };
    const half = 0.24 + Math.min(1, item.line.weight / 0.4) * 0.3;

    const split = Math.round(item.covered / STEP);
    const track = (points: Spot[], faded: boolean) => {
      const material = new MeshLambertMaterial({
        color: tone, emissive: tone, emissiveIntensity: 0, transparent: true, opacity: faded ? 0.38 : 1,
      });
      const mesh = new Mesh(ribbon(points.length > 1 ? points : item.route.points.slice(0, 2), half, TRACK_Y, 0.24), material);
      mesh.castShadow = true;
      group.add(mesh);
      return mesh;
    };
    const covered = track(item.route.points.slice(0, split + 1), false);
    covered.visible = split > 0;
    const open = track(item.route.points.slice(split), true);

    const pillars: Spot[] = item.route.points.filter((_, index) => index % 10 === 4);
    const posts = new InstancedMesh(new CylinderGeometry(0.09, 0.13, TRACK_Y - 0.2, 6), this.lambert(DAY.pillar, NIGHT.pillar), pillars.length);
    pillars.forEach((spot, index) => posts.setMatrixAt(index, new Matrix4().makeTranslation(spot.x, (TRACK_Y - 0.2) / 2, spot.z)));
    group.add(posts);

    const count = item.stations.length;
    const geometry = new BoxGeometry(1, 1, 1).translate(0, 0.5, 0);
    const lit = new Float32Array(count * 4);
    item.stations.forEach((station, index) => {
      const share = station.score ?? (station.state === "done" ? 0.9 : 0);
      const light = tone.clone().lerp(new Color("#ffffff"), 0.35);
      lit.set([light.r, light.g, light.b, 0.25 + share * 0.7], index * 4);
    });
    geometry.setAttribute("aLit", new InstancedBufferAttribute(lit, 4));
    const houses = new InstancedMesh(geometry, this.withWindows(new MeshLambertMaterial(), dim), count);
    houses.castShadow = houses.receiveShadow = true;
    houses.frustumCulled = false;
    houses.userData.area = item.line.key;
    group.add(houses);

    // Platforms: white discs with a coloured rim, filled once the skill is done.
    const rims = new InstancedMesh(new CylinderGeometry(0.78, 0.78, 0.16, 28), new MeshLambertMaterial(), count);
    const tops = new InstancedMesh(new CylinderGeometry(0.52, 0.52, 0.2, 28), new MeshLambertMaterial({ emissive: 0xffffff, emissiveIntensity: 0.1 }), count);
    item.stations.forEach((station, index) => {
      const place = new Matrix4().makeTranslation(station.x, TRACK_Y + 0.08, station.z);
      rims.setMatrixAt(index, place);
      tops.setMatrixAt(index, place);
      rims.setColorAt(index, station.state === "open" ? new Color("#9aa3b2") : tone);
      tops.setColorAt(index, station.state === "done" ? tone.clone().lerp(new Color("#ffffff"), 0.12) : new Color("#ffffff"));
    });
    group.add(rims, tops);

    const glowMaterial = new MeshBasicMaterial({
      map: this.glow, color: tone, transparent: true, blending: AdditiveBlending, depthWrite: false, opacity: 0,
    });
    this.glows.push({ material: glowMaterial, strength: 0.75 });
    const lights = new InstancedMesh(new PlaneGeometry(1, 1).rotateX(-Math.PI / 2), glowMaterial, count);
    item.stations.forEach((station, index) => {
      const wide = station.state === "open" ? 0.001 : 7;
      lights.setMatrixAt(index, new Matrix4().compose(new Vector3(station.x, 0.06, station.z), new Quaternion(), new Vector3(wide, 1, wide)));
    });
    group.add(lights);

    let pulse: LineParts["pulse"] = null;
    if (item.next) {
      pulse = new Mesh(
        new RingGeometry(0.86, 1.02, 40),
        new MeshBasicMaterial({ color: tone, transparent: true, depthWrite: false }),
      );
      pulse.rotation.x = -Math.PI / 2;
      pulse.position.set(item.next.x, TRACK_Y + 0.1, item.next.z);
      group.add(pulse);
    }

    const total = item.route.length > 30 ? 2 : 1;
    for (let index = 0; index < total; index += 1) this.addTrain(item, tone, group, index);
    this.scene.add(group);
    this.parts.push({ item, tone, group, covered, open, houses, dim, wantDim: 0, pulse });
  }

  private addTrain(item: CityLine, tone: Color, group: Group, index: number) {
    const cars = [0, 1, 2].map(() => {
      const car = new Mesh(new BoxGeometry(0.62, 0.55, 1.25), this.lambert(DAY.train, NIGHT.train));
      const stripe = new Mesh(new BoxGeometry(0.66, 0.2, 1.27), new MeshBasicMaterial({ color: tone }));
      stripe.position.y = -0.04;
      car.add(stripe);
      car.castShadow = false;
      group.add(car);
      return car;
    });
    const material = new MeshBasicMaterial({
      map: this.glow, color: 0xffe2b0, transparent: true, blending: AdditiveBlending, depthWrite: false, opacity: 0,
    });
    this.glows.push({ material, strength: 0.8 });
    const beam = new Mesh(new PlaneGeometry(4.6, 6).rotateX(-Math.PI / 2), material);
    beam.position.set(0, -0.1, 1.4);
    cars[0].add(beam);
    this.trains.push({ cars, beam, at: index ? item.route.length * 0.72 : item.route.length * 0.12, way: index ? -1 : 1, line: item });
  }

  private addTower() {
    const { floors } = this.city;
    const lit = floors.filter(Boolean).length;
    this.floors = new InstancedMesh(new BoxGeometry(3.1, FLOOR * 0.78, 3.1), new MeshLambertMaterial({ emissive: 0xffffff }), Math.max(1, lit));
    this.floors.count = lit;
    this.floors.castShadow = true;
    this.floors.frustumCulled = false;
    const tones = new Map(this.parts.map((part) => [part.item.line.key, part.tone]));
    // Each floor glows in its own colour: the light is multiplied by the floor's colour.
    this.floors.material.onBeforeCompile = (shader) => {
      shader.fragmentShader = shader.fragmentShader.replace(
        "#include <emissivemap_fragment>",
        "#include <emissivemap_fragment>\ntotalEmissiveRadiance *= diffuseColor.rgb;",
      );
    };
    this.empty = new InstancedMesh(
      new BoxGeometry(3.1, FLOOR * 0.42, 3.1),
      new MeshBasicMaterial({ color: DAY.glass, transparent: true, opacity: 0.3, depthWrite: false }),
      Math.max(1, 100 - lit),
    );
    this.empty.count = 100 - lit;
    this.empty.frustumCulled = false;
    floors.forEach((key, index) => {
      if (key) this.floors.setColorAt(index, tones.get(key) ?? new Color("#888888"));
      else this.empty.setMatrixAt(index - lit, new Matrix4().makeTranslation(0, 1.1 + index * FLOOR, 0));
    });
    const base = new Mesh(new CylinderGeometry(3.4, 3.7, 1, 48), this.lambert(DAY.block, NIGHT.block));
    base.position.y = 0.5;
    base.castShadow = base.receiveShadow = true;
    const material = new MeshBasicMaterial({
      map: this.glow, color: 0xffdca8, transparent: true, blending: AdditiveBlending, depthWrite: false, opacity: 0,
    });
    this.glows.push({ material, strength: 0.6 });
    const halo = new Mesh(new CircleGeometry(11, 32).rotateX(-Math.PI / 2), material);
    halo.position.y = 0.05;
    this.scene.add(this.floors, this.empty, base, halo);
  }

  /* ---------- motion ---------- */

  /** Put every building at its height for the current moment of the opening. */
  private raise() {
    const helper = this.helper;
    const grown = (spot: Spot, base: number) => spring((this.age - base - Math.hypot(spot.x, spot.z) * 0.028) / 0.9);
    this.city.blocks.forEach((block, index) => {
      helper.position.set(block.x, 0, block.z);
      helper.scale.set(block.width, Math.max(0.001, block.height * grown(block, 0.1)), block.depth);
      helper.updateMatrix();
      this.blocks.setMatrixAt(index, helper.matrix);
    });
    this.city.trees.forEach((tree, index) => {
      const size = Math.max(0.001, grown(tree, 0.5) * (0.75 + ((index * 13) % 10) / 20));
      helper.position.set(tree.x, 0.3 * size, tree.z);
      helper.scale.setScalar(size);
      helper.updateMatrix();
      this.trees.setMatrixAt(index, helper.matrix);
    });
    for (const part of this.parts) {
      part.item.stations.forEach((station, index) => {
        helper.position.set(station.building.x, 0, station.building.z);
        helper.scale.set(1.75, Math.max(0.001, station.height * grown(station.building, 0.7)), 1.75);
        helper.updateMatrix();
        part.houses.setMatrixAt(index, helper.matrix);
      });
      part.houses.instanceMatrix.needsUpdate = true;
      const drawn = ease(MathUtils.clamp((this.age - 0.3) / 1.5, 0, 1));
      const steps = part.item.route.points.length - 1;
      const split = Math.round(part.item.covered / STEP);
      const reach = Math.round(drawn * steps);
      part.covered.geometry.setDrawRange(0, Math.min(reach, split) * 18);
      part.open.geometry.setDrawRange(0, Math.max(0, reach - split) * 18);
    }
    helper.scale.setScalar(1);
    for (let index = 0; index < this.floors.count; index += 1) {
      const share = MathUtils.clamp((this.age - 0.9 - index * 0.022) / 0.45, 0, 1);
      helper.position.set(0, 1.1 + index * FLOOR + (1 - ease(share)) * 7, 0);
      helper.scale.setScalar(share ? 1 : 0.001);
      helper.updateMatrix();
      this.floors.setMatrixAt(index, helper.matrix);
    }
    helper.scale.setScalar(1);
    this.blocks.instanceMatrix.needsUpdate = true;
    this.trees.instanceMatrix.needsUpdate = true;
    this.floors.instanceMatrix.needsUpdate = true;
    this.renderer.shadowMap.needsUpdate = true;
  }

  /** Blend every colour and light between day and night. */
  private paint() {
    const night = this.night;
    this.uniforms.uNight.value = night;
    for (const { material, day, night: dark } of this.painted) material.color.lerpColors(day, dark, night);
    this.hemi.color.lerpColors(DAY.sky, NIGHT.sky, night);
    this.hemi.groundColor.lerpColors(DAY.ground, NIGHT.ground, night);
    this.hemi.intensity = MathUtils.lerp(2.3, 1.9, night);
    this.sun.color.lerpColors(DAY.sun, NIGHT.sun, night);
    this.sun.intensity = MathUtils.lerp(2.3, 1.5, night);
    this.shade.opacity = MathUtils.lerp(0.17, 0.42, night);
    for (const { material, strength } of this.glows) material.opacity = strength * night;
    this.floors.material.emissiveIntensity = MathUtils.lerp(0.12, 0.75, night);
    this.empty.material.color.lerpColors(DAY.glass, NIGHT.glass, night);
    this.empty.material.opacity = MathUtils.lerp(0.4, 0.34, night);
    for (const part of this.parts) {
      part.covered.material.emissiveIntensity = MathUtils.lerp(0.05, 0.65, night);
      part.open.material.emissiveIntensity = MathUtils.lerp(0.05, 0.25, night);
      const pale = DAY.open.clone().lerp(NIGHT.open, night);
      part.item.stations.forEach((station, index) => {
        const colour =
          station.state === "open"
            ? pale
            : part.tone.clone().lerp(pale, station.state === "done" ? 0 : 0.3).multiplyScalar(MathUtils.lerp(1.1, 0.6, night));
        part.houses.setColorAt(index, colour);
      });
      if (part.houses.instanceColor) part.houses.instanceColor.needsUpdate = true;
    }
  }

  private moveTrains(delta: number) {
    const away = this.age < 2 ? 0 : 1;
    for (const train of this.trains) {
      const { route, stations } = train.line;
      const nearest = Math.min(...stations.map((station) => Math.abs(station.at - train.at)), 9);
      const speed = 0.7 + 4.6 * MathUtils.smoothstep(nearest, 0.05, 1.7);
      train.at += train.way * speed * delta * away;
      if (train.at > route.length - 4.4) train.way = -1;
      if (train.at < 2.8) train.way = 1;
      train.at = MathUtils.clamp(train.at, 2.6, route.length - 4.2);
      train.cars.forEach((car, index) => {
        const spot = along(route, train.at + (1 - index) * 1.36);
        car.position.set(spot.x, TRACK_Y + 0.32, spot.z);
        car.rotation.y = Math.atan2(spot.dx * train.way, spot.dz * train.way);
        car.visible = away === 1;
      });
      // The headlight belongs on whichever end is leading.
      const lead = train.way === 1 ? train.cars[0] : train.cars[2];
      if (train.beam.parent !== lead) lead.add(train.beam);
    }
  }

  private aim(delta: number) {
    const speed = this.options.still ? 1000 : 2.6;
    const { shot, wanted } = this;
    for (const key of ["x", "y", "z", "distance", "yaw", "pitch"] as const) shot[key] = damp(shot[key], wanted[key], speed, delta);
    shot.shiftX = damp(shot.shiftX ?? 0, wanted.shiftX ?? 0, speed, delta);
    shot.shiftY = damp(shot.shiftY ?? 0, wanted.shiftY ?? 0, speed, delta);
    this.lean.x = damp(this.lean.x, this.pointer.x, 3, delta);
    this.lean.y = damp(this.lean.y, this.pointer.y, 3, delta);
    this.spin = damp(this.spin, this.spinWant, 6, delta);
    const drift = this.options.still ? 0 : Math.sin(this.last / 9000) * 0.07;
    const opening = this.options.still ? 0 : (1 - ease(MathUtils.clamp(this.age / 2.6, 0, 1))) * 0.55;
    const yaw = shot.yaw + drift + opening + this.lean.x * 0.07 + this.spin;
    const pitch = MathUtils.clamp(shot.pitch + this.lean.y * 0.04, 0.16, 1.35);
    this.camera.position.set(
      shot.x + Math.sin(yaw) * Math.cos(pitch) * shot.distance,
      shot.y + Math.sin(pitch) * shot.distance,
      shot.z + Math.cos(yaw) * Math.cos(pitch) * shot.distance,
    );
    this.camera.up.copy(UP);
    this.camera.lookAt(shot.x, shot.y, shot.z);
    const { width, height } = this.size;
    this.camera.setViewOffset(width, height, -(shot.shiftX ?? 0) * width, -(shot.shiftY ?? 0) * height, width, height);
    this.camera.updateMatrixWorld();
  }

  private tick = (now: number) => {
    if (!this.running) return;
    this.frame = requestAnimationFrame(this.tick);
    const gap = this.last ? (now - this.last) / 1000 : 0.016;
    this.last = now;
    this.draw(Math.min(gap, 0.05), Math.min(gap, 1));
    // Lower the resolution on slow graphics cards instead of dropping frames.
    this.slow = gap > 0.03 && gap < 0.5 ? this.slow + 1 : Math.max(0, this.slow - 1);
    if (this.slow > 45 && this.ratio > 0.9) {
      this.slow = 0;
      this.ratio = Math.max(0.85, this.ratio * 0.8);
      this.renderer.setPixelRatio(this.ratio);
      this.renderer.setSize(this.size.width, this.size.height, false);
    }
  };

  private draw(delta: number, passed = delta) {
    if (this.age < 5) {
      this.age += passed;
      this.raise();
    }
    if (Math.abs(this.night - this.nightWant) > 0.002) {
      this.night = this.options.still ? this.nightWant : damp(this.night, this.nightWant, 3.2, delta);
      if (Math.abs(this.night - this.nightWant) <= 0.002) this.night = this.nightWant;
      this.paint();
    }
    this.moveTrains(this.options.still ? 0 : delta);
    const beat = (this.last / 1900) % 1;
    for (const part of this.parts) {
      part.dim.value = damp(part.dim.value, part.wantDim, this.options.still ? 1000 : 5, delta);
      const clear = 1 - part.dim.value * 0.82;
      part.covered.material.opacity = clear;
      part.open.material.opacity = 0.38 * clear;
      if (part.pulse) {
        part.pulse.visible = this.age > 2.2;
        part.pulse.scale.setScalar(this.options.still ? 1.2 : 1 + beat * 1.5);
        part.pulse.material.opacity = (this.options.still ? 0.8 : (1 - beat) * 0.9) * clear;
      }
    }
    this.ring.material.opacity = damp(this.ring.material.opacity, this.hovered ? 1 : 0, 12, delta);
    this.aim(delta);
    this.renderer.render(this.scene, this.camera);
    this.options.onFrame?.(this);
  }

  /* ---------- controls ---------- */

  start() {
    if (this.running) return;
    if (this.options.still) {
      this.draw(1);
      return;
    }
    this.running = true;
    this.last = 0;
    this.frame = requestAnimationFrame(this.tick);
  }

  stop() {
    this.running = false;
    cancelAnimationFrame(this.frame);
  }

  private refresh() {
    if (this.options.still) this.draw(1);
  }

  resize(width: number, height: number) {
    if (!width || !height) return;
    this.size = { width, height };
    this.camera.aspect = width / height;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(width, height, false);
    if (this.running) this.draw(0);
    else this.refresh();
  }

  setNight(night: boolean) {
    this.nightWant = night ? 1 : 0;
    this.refresh();
  }

  /** The whole city, or one line up close. */
  look(shot: Shot, instant = false) {
    this.wanted = { ...shot };
    if (instant) this.shot = { ...shot };
    this.refresh();
  }

  highlight(area: AreaKey | null) {
    for (const part of this.parts) part.wantDim = area && part.item.line.key !== area ? 1 : 0;
    this.refresh();
  }

  mark(area: AreaKey | null, stationKey?: string) {
    const station = this.parts.find((part) => part.item.line.key === area)?.item.stations.find((item) => item.key === stationKey);
    this.hovered = station ? station.key : null;
    if (station) this.ring.position.set(station.x, TRACK_Y + 0.22, station.z);
    this.refresh();
  }

  lines() {
    return this.city.lines;
  }

  spinBy(amount: number) {
    this.spinWant += amount;
    this.refresh();
  }

  settle() {
    this.spinWant = 0;
  }

  /** `x` and `y` run from -1 to 1 across the canvas. Null when the pointer has left. */
  point(x: number | null, y: number | null): Hit | null {
    if (x === null || y === null) {
      this.pointer.set(0, 0);
      return null;
    }
    this.pointer.set(x, y);
    this.raycaster.setFromCamera(this.pointer, this.camera);
    const hit = this.raycaster.intersectObjects(this.parts.map((part) => part.houses), false)[0];
    if (!hit || hit.instanceId === undefined) return null;
    const part = this.parts.find((item) => item.houses === hit.object)!;
    return { area: part.item.line.key, station: part.item.stations[hit.instanceId] };
  }

  /** Where a place in the city falls on the canvas, in pixels. */
  project(x: number, y: number, z: number) {
    const spot = this.scratch.set(x, y, z).project(this.camera);
    return { x: ((spot.x + 1) / 2) * this.size.width, y: ((1 - spot.y) / 2) * this.size.height, seen: spot.z < 1 };
  }

  dispose() {
    this.stop();
    this.scene.traverse((object) => {
      const mesh = object as Mesh;
      mesh.geometry?.dispose();
      const materials = (Array.isArray(mesh.material) ? mesh.material : [mesh.material]) as (Material | undefined)[];
      materials.forEach((material) => material?.dispose());
      if (object instanceof InstancedMesh) object.dispose();
    });
    this.glow.dispose();
    this.sun.shadow.map?.dispose();
    this.renderer.dispose();
  }
}
