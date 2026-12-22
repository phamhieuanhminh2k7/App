// The strip under the preview: the whole video as one film, from its start to its end. Drag the white line to any moment.
import * as player from "./player.js";

const TOP = 20, TALL = 32, SIDE = 12;                                      // room for the time above, the film, the margin left and right
let c: CanvasRenderingContext2D, dirty = true, drag = false, over: number | null = null, lit: [number, number][] = [], litAt = 0, round = 0;
type Small = { sign: string; pic: ImageBitmap };
let film: (Small | null)[] = [];

const wide = () => c.canvas.clientWidth, X = (t: number) => SIDE + t / Math.max(0.01, player.plan.total) * (wide() - 2 * SIDE), T = (x: number) => Math.min(1, Math.max(0, (x - SIDE) / Math.max(1, wide() - 2 * SIDE))) * player.plan.total;
const clock = (x: number) => { const t = Math.round(x * 10) / 10; return `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`; };
export const redraw = () => { dirty = true; };
let ink: Record<string, string> = {};                                     // the colours of the theme
const paint = () => { const st = getComputedStyle(document.documentElement); ink = Object.fromEntries(["film", "time", "hover", "tip", "tip-text", "head", "head-text"].map(k => [k, st.getPropertyValue(`--strip-${k}`).trim()])); dirty = true; };

/** makes the small pictures of the film, one after the other, only where something changed */
export async function fill() {
  const mine = ++round, [, , zw, zh] = player.mainZone(), w = TALL * zw / zh, n = Math.max(1, Math.round((wide() - 2 * SIDE) / w)); dirty = true;
  if (film.length !== n) { for (const f of film) f?.pic.close(); film = Array(n).fill(null); }
  for (let k = 0; k < n; k++) {
    while (mine === round && player.now().playing) await new Promise(f => setTimeout(f, 400));      // never in the way of playing
    if (mine !== round) return;
    const t = (k + 0.5) / n * player.plan.total, sign = player.signAt(t); if (film[k]?.sign === sign) continue;
    try { const pic = await player.small(t, Math.round(w * devicePixelRatio), Math.round(TALL * devicePixelRatio)); if (mine !== round) { pic.close(); return; } film[k]?.pic.close(); film[k] = { sign, pic }; dirty = true; } catch { /* the next version of the video draws it again */ }
  }
}
export function clear() { round++; for (const f of film) f?.pic.close(); film = []; lit = []; dirty = true; }
/** shows for a moment where something was just changed */
export function flash(L: [number, number][]) { lit = L; litAt = performance.now(); dirty = true; }

function draw() {
  requestAnimationFrame(draw); if (!player.plan) return;
  const glow = lit.length ? 1 - (performance.now() - litAt) / 3500 : 0; if (!dirty && glow <= 0 && !player.now().playing) return; dirty = false; if (glow <= 0) lit = [];
  const r = devicePixelRatio, w = wide(), h = c.canvas.clientHeight, full = w - 2 * SIDE; if (c.canvas.width !== Math.round(w * r) || c.canvas.height !== Math.round(h * r)) { c.canvas.width = Math.round(w * r); c.canvas.height = Math.round(h * r); }
  c.setTransform(r, 0, 0, r, 0, 0); c.clearRect(0, 0, w, h); c.font = "12px 'Segoe UI', sans-serif"; c.textBaseline = "middle"; c.textAlign = "center";
  c.save(); c.beginPath(); c.roundRect(SIDE, TOP, full, TALL, 7); c.fillStyle = ink.film; c.fill(); c.clip();
  film.forEach((f, k) => { if (f) c.drawImage(f.pic, SIDE + k * full / film.length, TOP, full / film.length + 0.5, TALL); });
  for (const [a, b] of lit) { c.fillStyle = `rgba(255,216,74,${0.6 * Math.max(0, glow)})`; c.fillRect(X(a), TOP, Math.max(4, X(b) - X(a)), TALL); }
  c.restore();
  const t = player.now().at, x = X(t), every = [5, 10, 15, 30, 60, 120, 300].find(s => s / player.plan.total * full >= 62) ?? 600; c.fillStyle = ink.time; for (let s = 0; s <= player.plan.total; s += every) c.fillText(clock(s), Math.min(w - SIDE - 10, Math.max(SIDE + 10, X(s))), TOP + TALL + 10);
  if (over !== null && !drag) { c.fillStyle = ink.hover; c.fillRect(X(over) - 0.5, TOP, 1, TALL); label(over, ink.tip, ink["tip-text"]); }
  c.fillStyle = ink.head; c.beginPath(); c.roundRect(x - 2, TOP - 4, 4, TALL + 6, 2); c.fill(); if (over === null || drag) label(t, ink.head, ink["head-text"]);
}
/** the moment, in seconds and in minutes */
function label(t: number, back: string, front: string) { const s = `${t.toFixed(1)} s${t >= 60 ? `  (${clock(t)})` : ""}`, w = c.measureText(s).width + 14, x = Math.min(wide() - w - 2, Math.max(2, X(t) - w / 2)); c.fillStyle = back; c.beginPath(); c.roundRect(x, 0, w, 17, 4); c.fill(); c.fillStyle = front; c.fillText(s, x + w / 2, 9); }

export function start(canvas: HTMLCanvasElement) {
  c = canvas.getContext("2d")!; const at = (e: PointerEvent) => T(e.clientX - canvas.getBoundingClientRect().left); let goes = false;
  canvas.onpointerdown = e => { if (!player.plan || e.button) return; canvas.setPointerCapture(e.pointerId); goes = player.now().playing; if (goes) player.play(false); drag = true; player.jump(at(e)); dirty = true; };
  canvas.onpointermove = e => { if (!player.plan) return; over = at(e); if (drag) player.jump(over); dirty = true; };
  canvas.onpointerup = canvas.onpointercancel = () => { if (drag && goes) player.play(true); drag = false; dirty = true; }; canvas.onpointerleave = () => { over = null; dirty = true; };
  let later = 0; new ResizeObserver(() => { dirty = true; clearTimeout(later); later = window.setTimeout(() => { if (player.plan) void fill(); }, 300); }).observe(canvas); player.onChange(redraw); paint(); addEventListener("theme", paint); draw();
}
