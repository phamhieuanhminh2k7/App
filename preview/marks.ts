// Pointing at the video: click a thing, or draw a box on the picture. What was marked goes to Claude with the next message: the
// picture of it, the moment, and the names of the things inside, so "this" is never a guess.
import * as player from "./player.js";
import type { Item, Effect } from "./player.js";

export type Mark = { crop: string; whole: string; title: string; about: string; note: string };
type Area = [number, number, number, number];
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const name = (i: { id: string }) => i.id.replaceAll("_", " "), MOST = 6, NOTES = 20;
let guide = localStorage.getItem("guide") === "1";
let marks: Mark[] = [], hover: string | null = null, pulled: Area | null = null, shine = new Set<string>(), shineUntil = 0;

// ---------- in plain words ----------
const WHAT: Record<string, string> = { image: "Sticker", cutout: "Cut-out", box: "Frame", fill: "Colour over all", scene: "Scene", clip: "Footage" };
const MOVES: Record<string, string> = { pop: "pops", fade: "fades", shrink: "shrinks", dissolve: "melts", flash: "flashes" };
const EFFECT: Record<string, string> = { dim: "darker", edges: "coloured edges", grey: "grey", rewind: "rewind", drained: "drained colours", flash: "flash", shake: "shake" };
/** what a thing is called on the screen */
export function title(i: Item): string { return i.kind === "text" ? `Words "${(i.words ?? "").replaceAll("\n", " ")}"` : i.kind === "image" && (i.pics?.length ?? 0) > 1 ? `Animation: ${name(i)}` : i.kind === "clip" && i.width ? `Clip: ${name(i)}` : `${WHAT[i.kind] ?? i.kind}: ${name(i)}`; }
/** how it is animated */
export function motion(i: Item): string {
  const L: string[] = []; if (i.enter) L.push(`${MOVES[i.enter.how] ?? i.enter.how} in`); if (i.exit) L.push(`${MOVES[i.exit.how] ?? i.exit.how} out`); if (i.drift && i.drift[0] !== i.drift[1]) L.push("grows slowly");
  const set = new Set(i.changes.flatMap(c => Object.keys(c.set))); if (set.has("x") || set.has("y")) L.push("moves"); if (set.has("scale")) L.push("changes size"); if (set.has("rotation")) L.push("turns"); if (set.has("opacity")) L.push("changes strength");
  if (i.kind === "clip" && !i.width && (i.view?.length ?? 0) > 1) L.push("the camera moves"); return L.join(", ");
}
/** everything in the picture at t that can be changed by itself, the top one first */
type Thing = { key: string; item: Item; effect?: Effect; text: string };
function list(t: number): Thing[] {
  const out: Thing[] = []; for (const i of player.things(t).reverse()) {
    if (!(i.kind === "scene" && !player.parent.has(i.id) && i !== player.shotAt(t) && !i.background)) out.push({ key: i.id, item: i, text: title(i) + (motion(i) ? ` · ${motion(i)}` : "") });
    i.effects.forEach((e, n) => { if (e.s <= t + 1e-3 && t < e.f) out.push({ key: `${i.id}/${n}`, item: i, effect: e, text: `Effect: ${EFFECT[e.type] ?? e.type}` }); });
  } return out;
}
/** the same for Claude, with the names the functions use */
function exact(i: Item): string { const p = player.parent.get(i.id), m = motion(i); return `${i.id} (${i.kind}${i.resource ? ` ${i.resource}` : ""}${i.words ? ` "${i.words.replaceAll("\n", " / ")}"` : ""}, ${i.a.toFixed(2)}-${i.b.toFixed(2)} s${p ? `, on shot ${p.id}` : ""}${m ? `; ${m}` : ""}${i.effects.length ? `; effects: ${i.effects.map(e => e.type).join(", ")}` : ""})`; }
/** what is seen and heard at t */
export function moment(t: number): string {
  const s = player.shotAt(t), line = player.plan.say.find(l => l.a <= t && t < l.b), near = player.plan.sounds.filter(k => k.kind !== "voice").flatMap(k => k.items.filter(i => i.a <= t + (k.kind === "sound" ? 0.5 : 0) && i.b > t - (k.kind === "sound" ? 0.5 : 0)).map(i => `${i.id} (${k.kind} ${i.resource})`));
  const next = player.plan.say.find(l => l.a > t); let said = line ? "" : `nobody speaks${next ? `, the next line is ${next.id}` : ""}`;
  if (line) { const n = line.words.filter(w => w[1] <= t + 0.02).length - 1; said = `voice ${line.id}: "${line.words.map((w, k) => k === n ? `>>${w[0]}<<` : w[0]).join(" ")}" (>> << = the word at this moment)`; }
  return `${t.toFixed(2)} s${s ? `, shot ${exact(s)}` : ""}; ${said}${near.length ? `; heard: ${near.join(", ")}` : ""}`;
}

// ---------- making a mark ----------
const meet = (a: Area, b: Area) => Math.max(0, Math.min(a[0] + a[2], b[0] + b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[1] + a[3], b[1] + b[3]) - Math.max(a[1], b[1]));
function add(area: Area, things: Item[], head: string, extra = "") {
  const t = player.now().at, inside = things.filter(i => i !== player.shotAt(t)), shot = player.shotAt(t); const pics = marks.filter(m => m.crop); if (pics.length >= MOST) marks = marks.filter(m => m !== pics[0]); if (marks.length >= NOTES) return;
  marks.push({ crop: player.grab(area, 900), whole: player.grab([0, 0, player.plan.W, player.plan.H], 640, area), title: `${t.toFixed(1)} s  ${head}`,
    about: `marked at ${moment(t)}. ${extra}Area: x ${Math.round(area[0])}-${Math.round(area[0] + area[2])}, y ${Math.round(area[1])}-${Math.round(area[1] + area[3])} of the whole frame. ${inside.length ? `In it, the top one first: ${inside.map(exact).join("; ")}` : `In it: only ${shot ? `the footage or background of shot ${shot.id}` : "the background"}`}`, note: "" });
  show(); el<HTMLTextAreaElement>("say").focus();
}
const whole = (): Area => { const z = player.mainZone(); return [z[0], z[1], z[2], z[3]]; };
function markThing(x: Thing) {
  const t = player.now().at, b = player.bounds(x.item, t) ?? whole(), m = x.effect ? 0 : 14, l = Math.max(0, b[0] - m), p = Math.max(0, b[1] - m), r = Math.min(player.plan.W, b[0] + b[2] + m), d = Math.min(player.plan.H, b[1] + b[3] + m);
  add(r - l > 8 && d - p > 8 ? [l, p, r - l, d - p] : whole(), [x.item], x.effect ? x.text : title(x.item), `They pointed at ${x.effect ? `the effect '${x.effect.type}' of ${exact(x.item)}` : exact(x.item)}. `);
}
function markArea(a: Area) {
  const t = player.now().at, L = player.things(t).reverse().filter(i => { const b = player.bounds(i, t); return b && i !== player.shotAt(t) && !(i.kind === "scene" && !i.background) && meet(a, b) > 0.3 * Math.min(b[2] * b[3], a[2] * a[3]); });
  add(a, L, L.length ? L.slice(0, 2).map(title).join(", ") + (L.length > 2 ? ` and ${L.length - 2} more` : "") : "part of the picture");
}
/** a note at this moment, without a picture: for watching the video through and sending everything at once */
export function noteHere() {
  if (!player.plan) return; const { at: t, playing } = player.now(); if (marks.length >= NOTES) return; player.play(false);
  const m: Mark = { crop: "", whole: "", title: `${t.toFixed(1)} s`, about: `the moment ${moment(t)}`, note: "" }; marks.push(m); marks.sort((a, b) => parseFloat(a.title) - parseFloat(b.title)); show(m, playing);
}
export function setGuide(on: boolean) { guide = on; localStorage.setItem("guide", on ? "1" : ""); draw(); } export const guided = () => guide;
export const waiting = () => marks;
export function clear() { marks = []; show(); }
/** Esc: the marks go, but nothing that was written */
export function clearPlain() { if (marks.some(m => !m.note.trim())) { marks = marks.filter(m => m.note.trim()); show(); } }
let changed = () => {}; export const onMarks = (f: () => void) => { changed = f; };
/** now: the one to write about right away. goOn: the video was playing, so it goes on after Enter */
function show(now?: Mark, goOn = false) {
  changed(); let first: HTMLInputElement | null = null;
  const box = el("marks"); box.replaceChildren(); box.hidden = !marks.length;
  for (const m of marks) { const d = document.createElement("div"), im = document.createElement("img"), s = document.createElement("span"), x = document.createElement("button"); if (m.crop) im.src = m.crop; im.alt = ""; const b = document.createElement("b"), i = document.createElement("input"); b.textContent = m.title; i.value = m.note; i.maxLength = 1000; i.placeholder = m.crop ? "What about it? (or write below)" : "What should be different here?"; i.setAttribute("aria-label", `Note at ${m.title}`); s.append(b, i);
    i.oninput = () => { m.note = i.value; changed(); }; i.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); i.blur(); if (goOn && m === now) player.play(true); } else if (e.key === "Escape") { e.stopPropagation(); i.blur(); } }; if (m === now) first = i; x.textContent = "×"; x.title = "Not this one"; x.onclick = () => { marks = marks.filter(y => y !== m); show(); }; if (!m.crop) { const p = document.createElement("i"); p.textContent = "✎"; d.append(p); } else d.append(im); d.append(s, x); box.append(d); }
  (first as HTMLInputElement | null)?.focus();      // at once: the next key already belongs to the note
}

// ---------- over the picture: frames and names ----------
/** lights up what was just changed */
export function flash(ids: string[]) { shine = new Set(ids); shineUntil = performance.now() + 3500; draw(); setTimeout(draw, 3600); }
export function draw() {
  if (!player.plan) return; const cv = el<HTMLCanvasElement>("picture"), top = el("over"), k = cv.clientWidth / player.plan.W, { at: t, playing } = player.now(), L = list(t), lit = performance.now() < shineUntil;
  top.style.cssText = `left:${cv.offsetLeft}px;top:${cv.offsetTop}px;width:${cv.clientWidth}px;height:${cv.clientHeight}px`; const boxes: HTMLElement[] = [];
  const box = (a: Area, cls: string, text = "") => { const d = document.createElement("div"); d.className = cls; d.style.cssText = `left:${a[0] * k}px;top:${a[1] * k}px;width:${a[2] * k}px;height:${a[3] * k}px`; if (text) { const s = document.createElement("span"); s.textContent = text; if (a[1] * k < 24) s.className = "in"; d.append(s); } boxes.push(d); };
  if (!playing) for (const x of L) { const b = player.bounds(x.item, t); if (!b || x.effect) continue; const main = x.item === player.shotAt(t), on = hover === x.key; if (on && !pulled) box(b, "on", x.text); else if (!main && !pulled && x.item.kind !== "scene") box(b, lit && shine.has(x.key) ? "new" : "can"); }
  if (guide && player.plan.H > player.plan.W) { const { W, H } = player.plan; box([0, H * 0.8, W, H * 0.2], "guide", "Title and channel"); box([W * 0.87, H * 0.45, W * 0.13, H * 0.35], "guide"); box([0, 0, W, H * 0.065], "guide"); }
  if (pulled) box(pulled, "pull"); top.replaceChildren(...boxes);
  const row = el("things"), sign = `${playing} ${L.map(x => x.key + x.text).join("|")}`; if (row.dataset.sign !== sign) {
    row.dataset.sign = sign; row.replaceChildren(...L.map(x => { const b = document.createElement("button"); b.textContent = x.text; b.dataset.key = x.key; b.title = "Click to tell Claude about this one"; b.onmouseenter = () => { hover = x.key; draw(); }; b.onmouseleave = () => { hover = null; draw(); }; b.onclick = () => { player.play(false); markThing(x); }; return b; }));
  }
  for (const b of row.children) b.classList.toggle("on", (b as HTMLElement).dataset.key === hover);
}
export function start() {
  const cv = el<HTMLCanvasElement>("picture"); let from: [number, number] | null = null;
  const at = (e: PointerEvent): [number, number] => { const r = cv.getBoundingClientRect(), s = player.plan.W / r.width; return [Math.min(player.plan.W, Math.max(0, (e.clientX - r.left) * s)), Math.min(player.plan.H, Math.max(0, (e.clientY - r.top) * s))]; };
  cv.onpointerdown = e => { if (!player.plan || e.button) return; cv.setPointerCapture(e.pointerId); player.play(false); from = at(e); };
  cv.onpointermove = e => { if (!player.plan) return; const [x, y] = at(e); if (from) { const a: Area = [Math.min(x, from[0]), Math.min(y, from[1]), Math.abs(x - from[0]), Math.abs(y - from[1])]; pulled = pulled || Math.hypot(a[2], a[3]) > 14 ? a : null; } else hover = player.pick(x, y, player.now().at)?.id ?? null; draw(); };
  cv.onpointerup = e => { if (!from) return; const [x, y] = at(e), a = pulled, t = player.now().at; from = null; pulled = null; if (a) { if (a[2] > 10 && a[3] > 10) markArea(a); } else { const i = player.pick(x, y, t); if (i) markThing({ key: i.id, item: i, text: title(i) }); } draw(); };
  cv.onpointercancel = () => { from = null; pulled = null; draw(); }; cv.onpointerleave = () => { if (!from) { hover = null; draw(); } };
  new ResizeObserver(draw).observe(el("stage")); player.onChange(draw);
}
