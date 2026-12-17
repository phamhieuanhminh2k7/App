// The preview: plays a project from its plan (engine/plan.py), drawing every picture itself. Nothing is rendered.
// It draws the same things as engine/draw.py, in the same order. When a look changes there, it must change here too:
// the page's check() compares both.

// ---------- what the plan holds ----------
export type Color = [number, number, number];
export type Effect = { type: string; strength?: number; color?: Color; s: number; f: number };
type Change = { at: number; over: number; ease: "straight" | "smooth" | "pop"; set: Record<string, any> };
type Place = { x?: number; y?: number; on?: string; on_footage?: [number, number]; dx?: number; dy?: number };
type InOut = { how: string; length: number; from?: number };
export type Item = {
  id: string; kind: string; a: number; b: number; changes: Change[]; effects: Effect[]; parts?: Item[]; resource?: string; src?: [number, number];
  view?: number[][]; camera_part?: [number, number]; place?: Place; width?: number; height?: number; drift?: [number, number]; opacity?: number; rotation?: number; enter?: InOut; exit?: InOut;
  corners?: number; edge?: Color; edge_width?: number; shadow?: boolean; color?: Color; background?: any;
  box?: number[]; k?: number; at?: [number, number]; cover?: { area: number[]; color: Color }[]; around?: number[]; on?: string;
  pic?: { file: string; ax: number; ay: number; half: [number, number] | null }; size?: number; words?: string; pics?: string[]; ax?: number; ay?: number; tall?: number; lasts?: number;
  blur?: { resource: string; center: [number, number]; strength: number; of?: string; second?: number }; glows?: { at: number; over: number; file: string }[];
};
export type Track = { id: string; kind: string; zone: [number, number, number, number]; zone_name: string; items: Item[] };
type Media = { mark: string; w: number; h: number; fps: number; last: number };
export type Sounds = { id: string; kind: string; items: { id: string; a: number; b: number; resource: string; text: string }[] };
export type Plan = {
  sounds: Sounds[];
  title: string; W: number; H: number; fps: number; total: number; count: number; outside: { fill: string; of?: string; brightness?: number; color?: Color };
  media: Record<string, Media>; edges: Record<string, string>; tracks: Track[]; say: { a: number; b: number; id: string; text: string; words: [string, number][] }[]; pictures: string[];
};
type Ctx = CanvasRenderingContext2D;

const EPS = 1e-6;
const clamp = (u: number) => Math.min(1, Math.max(0, u));
const smooth = (u: number) => { u = clamp(u); return u * u * (3 - 2 * u); };
const pop = (u: number) => { u = clamp(u); const c = 1.9; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2; };
const EASE = { straight: clamp, smooth, pop };
const mix = (a: number, b: number, k: number) => a + (b - a) * k;
const css = (c: number[], alpha = 1) => `rgba(${c[0]},${c[1]},${c[2]},${alpha})`;
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;

export let plan: Plan, items: Map<string, Item>, parent: Map<string, Item>;
let zoneOf: Map<string, [number, number]>, version = 0;
const pictures = new Map<string, ImageBitmap>();

// ---------- footage frames: asked for a little ahead, the oldest forgotten ----------
const KEEP = 90;
const frames = new Map<string, ImageBitmap>(), asked = new Set<string>();
const frameNo = (rn: string, sec: number) => { const m = plan.media[rn]; return Math.min(m.last, Math.max(0, round(sec * m.fps))); };
const round = (x: number) => { const f = Math.floor(x), d = x - f; return d > 0.5 || (d === 0.5 && f % 2 === 1) ? f + 1 : f; };   // a half goes to the even number, as Python does
function ask(key: string): void {
  if (!version || frames.has(key) || asked.has(key) || asked.size >= 8) return;
  asked.add(key); const rn = key.split("/")[0], mark = plan.media[rn].mark;
  fetch(`/frame/${version}/${key}`).then(r => r.ok ? r.blob() : Promise.reject(r.status)).then(b => createImageBitmap(b)).then(im => {
    if (plan.media[rn]?.mark !== mark) { im.close(); return; }          // another file by now
    frames.set(key, im);
    for (const old of frames.keys()) { if (frames.size <= KEEP) break; if (!wanted.has(old)) { frames.get(old)!.close(); frames.delete(old); } }
  }).catch(() => { }).finally(() => asked.delete(key));
}
let wanted = new Set<string>();
function frame(rn: string, sec: number): ImageBitmap {
  const key = `${rn}/${frameNo(rn, sec)}`, im = frames.get(key);
  if (!im) throw new Error(`missing ${key}`);
  frames.delete(key); frames.set(key, im); return im;                 // used now: last to be forgotten
}

// ---------- times and values ----------
const on = (i: Item, t: number) => i.a - EPS <= t && t < i.b - EPS;
const share = (i: Item, t: number) => clamp((t - i.a) / Math.max(EPS, i.b - i.a));
const cam = (i: Item, t: number) => i.camera_part ? mix(i.camera_part[0], i.camera_part[1], share(i, t)) : share(i, t);   // half of a cut shot goes through half of the camera's move
const second = (i: Item, t: number) => i.src![0] + (i.src![1] - i.src![0]) * share(i, t);
function val(i: Item, prop: string, v: number, t: number): number {
  for (const c of i.changes) if (prop in c.set && t >= c.at - EPS) v = c.over ? mix(v, c.set[prop], EASE[c.ease]((t - c.at) / c.over)) : c.set[prop];
  return v;
}
const host = (i: Item) => i.place?.on ? items.get(i.place.on)! : null;
function grown(i: Item, t: number): number { const h = host(i); return val(i, "scale", 1, t) * (h ? grown(h, t) : 1); }
function faded(i: Item, t: number): number { const h = host(i); return val(i, "opacity", i.opacity ?? 1, t) * (h ? faded(h, t) / (h.opacity || 1) : 1); }
function sizeNow(i: Item, t: number): number {
  let k = 1;
  if (i.enter?.how === "pop") { const f = i.enter.from ?? 0; k *= f + (1 - f) * pop((t - i.a) / i.enter.length); }
  if (i.exit?.how === "shrink") k *= 1 - smooth((t - (i.b - i.exit.length)) / i.exit.length);
  if (i.drift) k *= mix(i.drift[0], i.drift[1], share(i, t));
  return k * grown(i, t);
}
function clearNow(i: Item, t: number): number {
  let k = faded(i, t);
  if (i.enter?.how === "fade") k *= smooth((t - i.a) / i.enter.length);
  if (i.exit?.how === "fade") k *= smooth((i.b - t) / i.exit.length);
  return clamp(k);
}
const effects = (i: Item, t: number, kinds: string[]) => i.effects.filter(e => kinds.includes(e.type) && e.s - EPS <= t && t < e.f - EPS);

// ---------- the camera ----------
function fit(w: number, h: number, cx: number, cy: number, zoom: number, zw: number, zh: number): [number, number, number, number] {
  let hh = Math.min(h, w * zh / zw) / zoom, ww = hh * zw / zh; hh = Math.min(hh, h); ww = Math.min(ww, w);
  return [Math.min(Math.max(cx - ww / 2, 0), w - ww), Math.min(Math.max(cy - hh / 2, 0), h - hh), ww, hh];
}
function camera(i: Item, t: number, zw: number, zh: number) {
  const m = plan.media[i.resource!], keys = i.view ?? [[0, m.w / 2, m.h / 2, 1]], u = cam(i, t), last = keys[keys.length - 1];
  let c = u >= last[0] ? last.slice(1) : keys[0].slice(1);
  for (let n = 0; n + 1 < keys.length; n++) { const p = keys[n], q = keys[n + 1]; if (p[0] <= u && u < q[0]) { const k = smooth((u - p[0]) / (q[0] - p[0])); c = [1, 2, 3].map(x => mix(p[x], q[x], k)); } }
  return fit(m.w, m.h, c[0], c[1], c[2], zw, zh);
}
function where(i: Item, t: number): [number, number] {
  if (i.at) return i.at;
  const [zw, zh] = zoneOf.get(i.id)!, p = i.place, h = host(i); let x = zw / 2, y = zh / 2;
  if (p) {
    if (h) [x, y] = where(h, t);
    else if (p.on_footage) { const [l, tp, w, hh] = camera(parent.get(i.id)!, t, zw, zh); x = (p.on_footage[0] - l) * zw / w; y = (p.on_footage[1] - tp) * zh / hh; }
    else { x = p.x!; y = p.y!; }
    const g = h ? grown(h, t) : 1; x += (p.dx ?? 0) * g; y += (p.dy ?? 0) * g;
  }
  return [val(i, "x", x, t), val(i, "y", y, t)];
}

// ---------- sheets to draw on, reused ----------
const sheets = new Map<string, Ctx>();
function sheet(name: string, w: number, h: number): Ctx {
  let c = sheets.get(name);
  if (!c) { c = document.createElement("canvas").getContext("2d")!; sheets.set(name, c); }
  if (c.canvas.width !== w || c.canvas.height !== h) { c.canvas.width = w; c.canvas.height = h; }
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = "source-over"; c.filter = "none"; c.clearRect(0, 0, w, h); c.imageSmoothingQuality = "high"; return c;
}
let depth = 0;                                                          // one set of sheets for each shot being drawn inside another
function cover(c: Ctx, color: string, w: number, h: number, how: GlobalCompositeOperation = "source-over", alpha = 1) {
  c.save(); c.globalAlpha = clamp(alpha); c.globalCompositeOperation = how; c.fillStyle = color; c.fillRect(0, 0, w, h); c.restore();
}

// ---------- effects ----------
const UNDER = ["dim", "edges", "rewind"], OVER = ["grey", "drained", "flash", "shake"];
function edges(c: Ctx, color: Color, k: number, w: number, h: number) {
  const mask = pictures.get(plan.edges[`${w}x${h}`])!, s = sheet("edges", w, h);
  s.drawImage(mask, 0, 0); s.globalCompositeOperation = "source-in"; s.fillStyle = css(color); s.fillRect(0, 0, w, h);
  c.save(); c.globalAlpha = clamp(k); c.drawImage(s.canvas, 0, 0); c.restore();
}
function copyOf(c: Ctx, w: number, h: number) { const s = sheet("copy", w, h); s.drawImage(c.canvas, 0, 0, w, h, 0, 0, w, h); return s.canvas; }
function apply(c: Ctx, i: Item, t: number, kinds: string[], w: number, h: number) {
  for (const e of effects(i, t, kinds)) {
    const left = 1 - (t - e.s) / (e.f - e.s), k = e.strength ?? ({ dim: 0.5, edges: 0.5, grey: 1, flash: 0.8, shake: 16 } as Record<string, number>)[e.type];
    if (e.type === "dim") cover(c, "#000", w, h, "source-over", k);
    else if (e.type === "edges") edges(c, e.color ?? [0, 0, 0], k, w, h);
    else if (e.type === "grey") cover(c, "#808080", w, h, "saturation", k);
    else if (e.type === "flash") cover(c, css(e.color ?? [255, 255, 255]), w, h, "source-over", k * left);
    else if (e.type === "drained") { cover(c, "#808080", w, h, "saturation", 0.4); cover(c, "#000", w, h, "source-over", 0.1); edges(c, [10, 30, 60], 0.5, w, h); }
    else if (e.type === "rewind") {
      cover(c, "#808080", w, h, "saturation"); cover(c, "#000", w, h, "source-over", 0.2); cover(c, "rgb(30,30,30)", w, h, "lighter");
      for (let n = 0; n < 5; n++) {
        const y = Math.trunc((Math.sin(t * 37 + n * 1.9) * 0.5 + 0.5) * (h - 40)), hh = Math.min(10 + 9 * n, h - y), d = Math.trunc(60 * Math.sin(t * 90 + n)), im = copyOf(c, w, h);
        for (const x of [d - w, d, d + w]) c.drawImage(im, 0, y, w, hh, x, y, w, hh);
      }
    } else if (e.type === "shake") {
      const dx = Math.trunc(k * left * Math.sin(t * 95)), dy = Math.trunc(k * left * Math.cos(t * 81)), im = copyOf(c, w, h);
      for (const x of [dx - w, dx, dx + w]) for (const y of [dy - h, dy, dy + h]) c.drawImage(im, x, y);
    }
  }
}

// ---------- one thing at a time ----------
function roundBox(c: Ctx, x: number, y: number, w: number, h: number, r: number) { c.beginPath(); c.roundRect(x, y, w, h, Math.max(0, Math.min(r, w / 2, h / 2))); }
/** a picture with round corners, a thin edge and a soft shadow. paint draws it at 0, 0 */
function card(c: Ctx, i: Item, x: number, y: number, w: number, h: number, r: number, alpha: number, paint: (c: Ctx) => void) {
  if (alpha <= 0.003) return;
  const e = i.edge ? Math.trunc(i.edge_width ?? 3) : 0;
  c.save(); c.globalAlpha = alpha; c.translate(x, y);
  if (i.shadow) { c.save(); c.shadowColor = "rgba(0,0,0,0.67)"; c.shadowBlur = 32; c.shadowOffsetY = 6; c.fillStyle = "#000"; roundBox(c, 0, 0, w, h, r); c.fill(); c.restore(); }
  if (e) { c.fillStyle = css(i.edge!); roundBox(c, -e, -e, w + 2 * e, h + 2 * e, r ? r + e : 0); c.fill(); }
  roundBox(c, 0, 0, w, h, r); c.clip(); paint(c); c.restore();
}
function cutout(c: Ctx, i: Item, t: number) {
  const b = i.box!, k = i.k! * sizeNow(i, t), w = Math.trunc((b[2] - b[0]) * k), h = Math.trunc((b[3] - b[1]) * k); if (w < 2 || h < 2) return;
  const [x, y] = where(i, t), im = frame(i.resource!, second(i, t)), kx = w / (b[2] - b[0]), ky = h / (b[3] - b[1]);
  card(c, i, Math.trunc(x - w / 2), Math.trunc(y - h / 2), w, h, Math.trunc((i.corners ?? 0) * k), clearNow(i, t), p => {
    p.drawImage(im, b[0], b[1], b[2] - b[0], b[3] - b[1], 0, 0, w, h);
    for (const v of i.cover ?? []) { p.fillStyle = css(v.color); p.fillRect((v.area[0] - b[0]) * kx, (v.area[1] - b[1]) * ky, (v.area[2] - v.area[0] + 1) * kx, (v.area[3] - v.area[1] + 1) * ky); }
    for (const e of effects(i, t, ["grey"])) cover(p, "#808080", w, h, "saturation", e.strength ?? 1);
  });
}
function image(c: Ctx, i: Item, t: number) {
  const n = i.pics!.length > 1 ? Math.min(i.pics!.length - 1, Math.max(0, Math.trunc(second(i, t) / i.lasts! * i.pics!.length))) : 0;
  const im = pictures.get(i.pics![n])!, s = i.height! * sizeNow(i, t) / i.tall!, alpha = clearNow(i, t), [x, y] = where(i, t), turn = val(i, "rotation", i.rotation ?? 0, t);
  if (im.width * s < 2 || im.height * s < 2 || alpha <= 0.003) return;
  c.save(); c.globalAlpha = alpha; c.translate(x, y); if (turn) c.rotate(-turn * Math.PI / 180);
  if (i.shadow) { c.shadowColor = "rgba(0,0,0,0.5)"; c.shadowBlur = 18; c.shadowOffsetX = 6; c.shadowOffsetY = 12; }
  c.drawImage(im, -i.ax! * s, -i.ay! * s, im.width * s, im.height * s); c.restore();
}
function text(c: Ctx, i: Item, t: number, zw: number, zh: number) {
  const k = sizeNow(i, t), p = i.pic!, im = pictures.get(p.file)!; if (k < 0.02) return;
  let [x, y] = where(i, t);
  if (p.half) { x = Math.min(Math.max(x, p.half[0] * k + 8), zw - p.half[0] * k - 8); y = Math.min(Math.max(y, p.half[1] * k + 8), zh - p.half[1] * k - 8); }
  c.save(); c.globalAlpha = clearNow(i, t); c.drawImage(im, Math.round(x - p.ax * k), Math.round(y - p.ay * k), im.width * k, im.height * k); c.restore();
}
function box(c: Ctx, i: Item, t: number, zw: number, zh: number) {
  const a = i.around!, o = i.on ? items.get(i.on)! : null; let kx: number, ky: number, x: number, y: number;
  if (o) { const b = o.box!; kx = ky = o.k! * sizeNow(o, t);[x, y] = where(o, t); x -= (b[2] - b[0]) * kx / 2 + b[0] * kx; y -= (b[3] - b[1]) * ky / 2 + b[1] * ky; }
  else { const [l, tp, w, h] = camera(parent.get(i.id)!, t, zw, zh); kx = zw / w; ky = zh / h; x = -l * kx; y = -tp * ky; }
  const g = 8 + (i.enter?.how === "pop" ? 16 * (1 - sizeNow(i, t)) : 0), lw = Math.trunc(i.edge_width ?? 7);
  c.save(); c.globalAlpha = clearNow(i, t); c.strokeStyle = css(i.color ?? [255, 255, 255]); c.lineWidth = lw;      // the line lies inside its box
  roundBox(c, x + a[0] * kx - g + lw / 2, y + a[1] * ky - g + lw / 2, (a[2] - a[0]) * kx + 2 * g - lw, (a[3] - a[1]) * ky + 2 * g - lw, (i.corners ?? 14) - lw / 2); c.stroke(); c.restore();
}
function smallClip(c: Ctx, i: Item, t: number) {
  let im: CanvasImageSource = frame(i.resource!, second(i, t)); const m = plan.media[i.resource!];
  if (i.effects.length) { const s = sheet(`clip${depth}`, m.w, m.h); s.drawImage(im, 0, 0); apply(s, i, t, [...UNDER, ...OVER], m.w, m.h); im = s.canvas; }
  const w = Math.trunc(i.width! * sizeNow(i, t)), h = Math.trunc(m.h * w / m.w), [x, y] = where(i, t);
  if (w > 2) card(c, i, Math.trunc(x - w / 2), Math.trunc(y - h / 2), w, h, Math.trunc(i.corners ?? 0), clearNow(i, t), p => p.drawImage(im, 0, 0, w, h));
}

// ---------- backgrounds, shots, whole pictures ----------
/** part of a picture, shrunk, blurred and stretched over w x h. The rim is painted too, so the blur has no dark edge */
function soft(c: Ctx, im: CanvasImageSource, l: number, tp: number, ww: number, hh: number, w: number, h: number, shrink: number, blur: number) {
  const m = Math.ceil(blur * 3), sw = Math.trunc(w / shrink), sh = Math.trunc(h / shrink), s = sheet(`soft${shrink}`, sw + 2 * m, sh + 2 * m);
  s.drawImage(im, l, tp, ww, hh, m, m, sw, sh); const s1 = s.canvas;
  for (const [x, y, w1, h1, X, Y, W1, H1] of [[m, m, sw, 1, m, 0, sw, m], [m, m + sh - 1, sw, 1, m, m + sh, sw, m], [m, 0, 1, sh + 2 * m, 0, 0, m, sh + 2 * m], [m + sw - 1, 0, 1, sh + 2 * m, m + sw, 0, m, sh + 2 * m]]) s.drawImage(s1, x, y, w1, h1, X, Y, W1, H1);
  const b = sheet(`blurred${shrink}`, sw + 2 * m, sh + 2 * m); b.filter = `blur(${blur}px)`; b.drawImage(s1, 0, 0); b.filter = "none";
  c.drawImage(b.canvas, m, m, sw, sh, 0, 0, w, h);
}
function background(c: Ctx, i: Item, t: number, w: number, h: number) {
  if (i.blur) {
    const m = plan.media[i.blur.resource], sec = i.blur.of ? second(items.get(i.blur.of)!, t) : i.blur.second!, [l, tp, ww, hh] = fit(m.w, m.h, i.blur.center[0], i.blur.center[1], 1.2 + 0.1 * cam(i, t), w, h);
    soft(c, frame(i.blur.resource, sec), l, tp, ww, hh, w, h, 8, 2); cover(c, "#000", w, h, "source-over", 1 - i.blur.strength);
  } else if (i.glows) { for (const g of i.glows) if (t >= g.at - EPS) { c.save(); c.globalAlpha = g.over ? clamp((t - g.at) / g.over) : 1; c.drawImage(pictures.get(g.file)!, 0, 0); c.restore(); } }
  else cover(c, css(i.background?.color ?? [0, 0, 0]), w, h);
}
function parts(c: Ctx, i: Item, t: number, w: number, h: number) {
  let under = false;
  for (const p of i.parts ?? []) {
    if (!under && (p.kind === "image" || p.kind === "text")) { apply(c, i, t, UNDER, w, h); under = true; }
    if (on(p, t)) draw(c, p, t, w, h);
  }
  if (!under) apply(c, i, t, UNDER, w, h);
  apply(c, i, t, OVER, w, h);
}
function draw(c: Ctx, p: Item, t: number, w: number, h: number) {
  if (p.kind === "cutout") cutout(c, p, t); else if (p.kind === "image") image(c, p, t); else if (p.kind === "text") text(c, p, t, w, h); else if (p.kind === "box") box(c, p, t, w, h);
}
function shot(c: Ctx, i: Item, t: number, w: number, h: number) {
  t = Math.min(Math.max(t, i.a), i.b - 2 * EPS);
  if (i.kind === "clip" && i.width) { cover(c, "#000", w, h); smallClip(c, i, t); }
  else if (i.kind === "clip") { const [l, tp, ww, hh] = camera(i, t, w, h); c.drawImage(frame(i.resource!, second(i, t)), l, tp, ww, hh, 0, 0, w, h); }
  else background(c, i, t, w, h);
  parts(c, i, t, w, h);
  if (i.enter?.how === "flash") cover(c, "#fff", w, h, "source-over", 0.9 * (1 - (t - i.a) / i.enter.length));
}
/** which shots are seen at t, and how far the second one has come in */
function current(tr: Track, t: number): [Item, Item | null, number] {
  const L = tr.items; let n = 0; while (n + 1 < L.length && L[n + 1].a <= t + EPS) n++;
  for (const m of [n, n + 1]) if (m > 0 && m < L.length) { const e = L[m].enter; if (e?.how === "dissolve" && Math.abs(t - L[m].a) < e.length / 2) return [L[m - 1], L[m], smooth((t - L[m].a) / e.length + 0.5)]; }
  return [L[n], null, 0];
}
function over(c: Ctx, i: Item, t: number, w: number, h: number) {
  if (["text", "image", "cutout"].includes(i.kind)) return draw(c, i, t, w, h);
  if (i.kind === "clip" && i.width) return smallClip(c, i, t);
  const s = sheet("over", w, h); depth++;
  if (i.kind === "fill") cover(s, css(i.color!), w, h);
  else if (i.kind === "clip") shot(s, i, t, w, h);
  else {
    const b = i.background, m = c.getTransform(); s.drawImage(c.canvas, m.e, m.f, w, h, 0, 0, w, h);
    if (b?.box) { s.fillStyle = css(b.color ?? [0, 0, 0], b.opacity ?? 1); roundBox(s, b.box[0], b.box[1], b.box[2], b.box[3], b.corners ?? 0); s.fill(); } else if (b) background(s, i, t, w, h);
    parts(s, i, t, w, h);
  }
  depth--; c.save(); c.globalAlpha = clearNow(i, t); c.drawImage(s.canvas, 0, 0); c.restore();
}
function drawAll(c: Ctx, t: number) {
  const { W, H, outside } = plan; cover(c, css(outside.color ?? [0, 0, 0]), W, H);
  for (const tr of plan.tracks) {
    const [x, y, w, h] = tr.zone;
    if (tr.kind === "shots") {
      if (!tr.items.length) continue;
      const [one, two, k] = current(tr, t), s = sheet("band", w, h); shot(s, one, t, w, h);
      if (two) { const s2 = sheet("band2", w, h); shot(s2, two, t, w, h); s.globalAlpha = k; s.drawImage(s2.canvas, 0, 0); s.globalAlpha = 1; } else cover(s, "#000", w, h, "source-over", 1 - clearNow(one, t));
      if (outside.fill === "blurred_copy" && tr.zone_name === outside.of && (w !== W || h !== H)) {
        const [l, tp, ww, hh] = fit(w, h, w / 2, h / 2, 1, W, H); soft(c, s.canvas, l, tp, ww, hh, W, H, 4, 5 * H / hh); cover(c, "#000", W, H, "source-over", 1 - (outside.brightness ?? 1));
      }
      c.drawImage(s.canvas, x, y);
    } else for (const i of tr.items) if (on(i, t)) { c.save(); c.translate(x, y); c.beginPath(); c.rect(0, 0, w, h); c.clip(); over(c, i, t, w, h); c.restore(); }
  }
}
/** every footage frame the picture at t needs */
function needs(t: number): string[] {
  const out: string[] = [], add = (rn: string, s: number) => out.push(`${rn}/${frameNo(rn, s)}`);
  const look = (i: Item, t: number) => {
    if (i.kind === "clip" || i.kind === "cutout") add(i.resource!, second(i, t));
    if (i.blur) add(i.blur.resource, i.blur.of ? second(items.get(i.blur.of)!, t) : i.blur.second!);
    for (const p of i.parts ?? []) if (on(p, t)) look(p, t);
  };
  for (const tr of plan.tracks) {
    if (tr.kind === "shots") { if (tr.items.length) { const [a, b] = current(tr, t); for (const i of [a, b]) if (i) look(i, Math.min(Math.max(t, i.a), i.b - 2 * EPS)); } }
    else for (const i of tr.items) if (on(i, t)) look(i, t);
  }
  return out;
}

// ---------- playing ----------
const screen = el<HTMLCanvasElement>("picture").getContext("2d")!;
let at = 0, playing = false, waiting = false, shown = -1, audio: AudioContext | null = null, track: AudioBuffer | null = null, trackOf = 0, voice: AudioBufferSourceNode | null = null, knob: GainNode | null = null, level = 1, from = 0, since = 0;
const clock = () => audio ? audio.currentTime : performance.now() / 1000;
function hush() { if (voice) { voice.onended = null; voice.stop(); voice.disconnect(); voice = null; } }
function run() {                                                         // from 'at' on, with the sound if it is there
  hush(); from = at; since = clock();
  if (audio && track && at < track.duration) { voice = audio.createBufferSource(); voice.buffer = track; if (!knob) { knob = audio.createGain(); knob.gain.value = level * level; knob.connect(audio.destination); } voice.connect(knob); voice.start(0, at); }
}
export function play(go: boolean) {
  if (go) { audio ??= new AudioContext(); void audio.resume(); if (at >= plan.total - 0.05) at = 0; }
  else if (playing && !waiting) at = Math.min(plan.total, from + clock() - since);
  playing = go; waiting = go; hush(); changed();       // it starts as soon as the first pictures are there
}
/** how loud the preview plays, 0 to 1. Only for listening here: the video itself is not changed */
export function loud(v: number) { level = Math.min(1, Math.max(0, v)); if (knob) knob.gain.value = level * level; }
export function jump(t: number) { at = Math.min(plan.total - 1 / plan.fps, Math.max(0, t)); shown = -1; hush(); waiting = playing; }
const ready = (n: number) => needs(n / plan.fps).every(k => frames.has(k));
function tick() {
  requestAnimationFrame(tick); if (!plan) return;
  if (playing && !waiting) { at = from + clock() - since; if (at >= plan.total) { at = plan.total - 1 / plan.fps; play(false); } }
  const n = Math.min(plan.count - 1, Math.floor(at * plan.fps + 1e-3)); wanted = new Set();
  for (let m = n; m < Math.min(plan.count, n + 60) && wanted.size < KEEP - 20; m++) for (const k of needs(m / plan.fps)) { wanted.add(k); ask(k); }
  if (ready(n)) {
    if (waiting && [1, 3, 6, 10].every(d => n + d >= plan.count || ready(n + d))) { waiting = false; run(); }
    if (n !== shown) { drawAll(screen, n / plan.fps); shown = n; changed(); }
  } else if (playing && !waiting) { waiting = true; hush(); }          // the footage is not there yet: hold, do not skip
}
/** who wants to know that the picture, the time or the playing changed */
const told: (() => void)[] = [];
export const onChange = (f: () => void) => { told.push(f); };
const changed = () => { for (const f of told) f(); };
export const now = () => ({ at: Math.max(0, shown < 0 ? at : shown / plan.fps), playing, waiting });
/** the shot seen at t */
export function shotAt(t: number): Item | null { const tr = plan.tracks.find(x => x.kind === "shots" && x.items.length); if (!tr) return null; const c = current(tr, t); return c[2] > 0.5 ? c[1] : c[0]; }
/** everything seen at t, the lowest first: each thing that can be changed by itself */
export function things(t: number): Item[] {
  const out: Item[] = []; if (!plan) return out;
  for (const tr of plan.tracks) { const s = tr.kind === "shots" && tr.items.length ? shotAt(t) : null, L = tr.kind === "shots" ? (s ? [s] : []) : tr.items.filter(i => on(i, t)); for (const i of L) out.push(i, ...(i.parts ?? []).filter(p => on(p, t))); }
  return out;
}
/** the part of the frame that holds the game: x, y, width, height */
export const mainZone = () => plan.tracks.find(t => t.kind === "shots")?.zone ?? [0, 0, plan.W, plan.H] as [number, number, number, number];
/** changes when the picture at t would look different */
export const signAt = (t: number) => `${t.toFixed(2)}${plan.W}${JSON.stringify(things(t).map(i => ({ ...i, parts: 0 })))}`;
/** a small picture of the video at t */
export async function small(t: number, w: number, h: number): Promise<ImageBitmap> {
  const p = plan, n = Math.min(p.count - 1, Math.floor(t * p.fps)), at = n / p.fps, mine = new Map<string, ImageBitmap>();
  try {
    await Promise.all([...new Set(needs(at))].map(async k => { mine.set(k, await createImageBitmap(await (await fetch(`/frame/${version}/${k}`)).blob())); }));
    if (p !== plan) throw new Error("an older version");
    const added = [...mine.keys()].filter(k => !frames.has(k)), c = sheet("small", p.W, p.H); for (const k of added) frames.set(k, mine.get(k)!);
    try { drawAll(c, at); } finally { for (const k of added) frames.delete(k); }
    const [x, y, zw, zh] = mainZone(); return await createImageBitmap(c.canvas, x, y, zw, zh, { resizeWidth: w, resizeHeight: h, resizeQuality: "high" });
  } finally { for (const im of mine.values()) im.close(); }
}
/** a piece of the picture as it is shown now, at most 'most' pixels long. around: an area to frame in yellow */
export function grab(a: [number, number, number, number], most: number, around?: [number, number, number, number]): string {
  const k = Math.min(2, most / Math.max(a[2], a[3])), c = sheet("grab", Math.max(1, Math.round(a[2] * k)), Math.max(1, Math.round(a[3] * k))); c.drawImage(screen.canvas, a[0], a[1], a[2], a[3], 0, 0, c.canvas.width, c.canvas.height);
  if (around) { c.strokeStyle = "#ffd84a"; c.lineWidth = 4; c.strokeRect((around[0] - a[0]) * k, (around[1] - a[1]) * k, around[2] * k, around[3] * k); } return c.canvas.toDataURL("image/jpeg", 0.9);
}

// ---------- what lies under the mouse ----------
/** where a thing is in the picture at t: x, y, width, height in the frame's pixels */
export function bounds(i: Item, t: number): [number, number, number, number] | null {
  const tr = plan.tracks.find(x => x.items.includes(parent.get(i.id) ?? i)); if (!tr || !on(i, t)) return null;
  const [zx, zy, zw, zh] = tr.zone; let w = zw, h = zh, x = 0, y = 0;
  if (i.kind === "image") { const im = pictures.get(i.pics![0])!, s = i.height! * sizeNow(i, t) / i.tall!, p = where(i, t); w = im.width * s; h = im.height * s; x = p[0] - i.ax! * s; y = p[1] - i.ay! * s; }
  else if (i.kind === "cutout") { const k = i.k! * sizeNow(i, t), p = where(i, t); w = (i.box![2] - i.box![0]) * k; h = (i.box![3] - i.box![1]) * k; x = p[0] - w / 2; y = p[1] - h / 2; }
  else if (i.kind === "text") { const k = sizeNow(i, t), f = i.pic!, im = pictures.get(f.file)!, pad = f.half ? 0 : Math.trunc((i.size ?? 50) * 0.8) + 30, p = where(i, t); w = (f.half ? 2 * f.half[0] : im.width - 2 * pad) * k; h = (f.half ? 2 * f.half[1] : im.height - 2 * pad) * k; x = f.half ? p[0] - w / 2 : p[0] + (pad - f.ax) * k; y = f.half ? p[1] - h / 2 : p[1] + (pad - f.ay) * k; }
  else if (i.kind === "clip" && i.width) { const m = plan.media[i.resource!], p = where(i, t); w = i.width * sizeNow(i, t); h = m.h * w / m.w; x = p[0] - w / 2; y = p[1] - h / 2; }
  else if (i.kind === "box") return null;
  return [zx + x, zy + y, w, h];
}
/** the topmost thing at a spot of the frame */
export function pick(px: number, py: number, t: number): Item | null {
  const hit = (i: Item) => { const b = bounds(i, t); return !!b && px >= b[0] && px <= b[0] + b[2] && py >= b[1] && py <= b[1] + b[3]; };
  for (const tr of [...plan.tracks].reverse()) {
    const L = tr.kind === "shots" ? [shotAt(t)].filter(x => x !== null && tr.items.includes(x)) as Item[] : [...tr.items].reverse().filter(i => on(i, t) && i.kind !== "fill");
    for (const i of L) { for (const p of [...(i.parts ?? [])].reverse()) if (on(p, t) && hit(p)) return p; if (hit(i) && !(i.kind === "scene" && tr.kind !== "shots" && !i.background)) return i; }
  }
  return null;
}

// ---------- the project, and its changes ----------
export async function load(v: number) {
  const p: Plan = await (await fetch("/plan")).json();
  await Promise.all(p.pictures.filter(f => !pictures.has(f)).map(async f => pictures.set(f, await createImageBitmap(await (await fetch(`/picture/${f}`)).blob()))));
  const all = new Map<string, Item>(), up = new Map<string, Item>(), zone = new Map<string, [number, number]>();
  for (const tr of p.tracks) for (const i of tr.items) for (const x of [i, ...(i.parts ?? [])]) { all.set(x.id, x); zone.set(x.id, [tr.zone[2], tr.zone[3]]); if (x !== i) up.set(x.id, i); }
  if (playing && !waiting) at = from + clock() - since;
  for (const [k, im] of frames) { const rn = k.split("/")[0]; if (p.media[rn]?.mark !== plan?.media[rn]?.mark) { im.close(); frames.delete(k); } }       // the footage itself is the same: its pictures stay
  hush(); plan = p; items = all; parent = up; zoneOf = zone; version = v; waiting = playing; at = Math.max(0, Math.min(at, p.total - 1 / p.fps)); shown = -1;
  if (screen.canvas.width !== p.W || screen.canvas.height !== p.H) { screen.canvas.width = p.W; screen.canvas.height = p.H; }
  screen.imageSmoothingQuality = "high"; document.title = p.title; changed();
}
/** the sound of version v is ready. Until then the one before is heard */
export async function listen(v: number) {
  if (trackOf === v) return; trackOf = v;
  const b = await (await fetch(`/sound/${v}`)).arrayBuffer(), a = await new OfflineAudioContext(2, 1, 48000).decodeAudioData(b); if (trackOf !== v) return;
  track = a; if (playing && !waiting) { at = from + clock() - since; run(); }
}
/** another video: nothing of the one before may stay */
export function forget() { if (plan) play(false); hush(); track = null; trackOf = 0; at = 0; version = 0; for (const im of frames.values()) im.close(); frames.clear(); }

/** compares the preview with the engine's own drawing at these seconds: average difference of 255, for each */
async function check(seconds: number[]): Promise<[number, number][]> {
  const out: [number, number][] = [], c = sheet("check", plan.W, plan.H), r = sheet("real", plan.W, plan.H);
  for (const sec of seconds) {
    const n = Math.floor(sec * plan.fps + 1e-3); play(false); jump(n / plan.fps + 1e-4); while (shown !== n) await new Promise(f => setTimeout(f, 20));
    c.drawImage(screen.canvas, 0, 0); r.drawImage(await createImageBitmap(await (await fetch(`/real/${n}`)).blob()), 0, 0);
    const a = c.getImageData(0, 0, plan.W, plan.H).data, b = r.getImageData(0, 0, plan.W, plan.H).data; let d = 0; for (let k = 0; k < a.length; k += 4) d += Math.abs(a[k] - b[k]) + Math.abs(a[k + 1] - b[k + 1]) + Math.abs(a[k + 2] - b[k + 2]);
    out.push([sec, Math.round(d / (a.length / 4 * 3) * 10) / 10]);
  }
  return out;
}
Object.assign(window, { preview: { check, jump, play, state: () => ({ at, playing, waiting, shown, version, sound: !!track, frames: frames.size }) } });
tick();
