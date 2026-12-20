// The skill canvas: a skill drawn as boxes joined by lines, read left to right, in lanes (how it is made, what it keeps, what every video needs,
// making one video). The boxes, their states and the lines come from the server (graph(name), from skills/CANVAS.json and real checks): this page draws
// whatever it gets, lets the owner pan and zoom, and opens a box's panel at the side. The owner plugs; the app wires.
import { make } from "./menu.js";

type Post = (what: string, body: object) => Promise<any | null>;
export type Box = { id: string; lane: string; kind: "plug" | "step" | "result" | "out" | "each_other_job" | "stop"; group: string; label: string; line: string; state: string; panel: string; compulsory: string; missing: string[]; drop: boolean; can_without: boolean; faint?: boolean; changed?: string; fallback?: string; jobs?: { label: string; who: string }[]; count?: number;
  /** a box of the skill's own workflow: its job, the model it runs with now, a draft model, the newest try-out, a stop's question */
  job?: string | null; model?: string | null; draft?: string | null; who?: string; tryout?: string; asks?: string; stop_kind?: string; queue?: string; run?: string };
export type Graph = { name: string; title: string; about: string; draft: boolean; built: boolean; lanes: { id: string; title: string; note: string; wide?: boolean }[]; states: Record<string, string>; boxes: Box[]; lines: [string, string][]; words: string; missing: { id: string; label: string }[]; build: { ok: boolean; missing: { id: string; label: string }[] }; run: { ok: boolean; missing: { id: string; label: string }[] }; follow: { ok: boolean }; creating: string | null; body: any; allowance: any; version?: number; last_change?: string };
export type Ctx = { post: Post; note: (t: string) => void; name: string; back: () => void; panel: (b: Box, g: Graph, again: () => void) => HTMLElement; top: (g: Graph, again: () => void, open: (id: string) => void) => HTMLElement[]; renamed: (n: string) => void; list: () => void };

const W = 220, H = 78, GX = 70, GY = 14, LANE_GAP = 46, PAD = 26;
const STATE_WORDS: Record<string, string> = { plugged: "Plugged in", ready: "Ready", needs: "Needs something", unbuilt: "Not built yet", working: "Working", failed: "Failed", limit: "Waiting for a limit", optional: "Optional", without: "Runs without it", add: "Add", waiting: "Waiting for you" };
const MODEL_WORDS: Record<string, string> = { haiku: "Haiku", sonnet: "Sonnet", opus: "Opus", fable: "Fable" };
let view = { x: 0, y: 0, z: 1, fitted: "" }, opened: string | null = null, timer = 0;

export async function load(name: string): Promise<Graph | null> {
  try { const r = await fetch(`/skillgraph?name=${encodeURIComponent(name)}`); if (!r.ok) return null; return await r.json(); } catch { return null; }
}
/** the whole canvas page of one skill */
export function page(c: Ctx): HTMLElement {
  const root = make("div", "skc"); root.dataset.name = c.name; let g: Graph | null = null;
  const again = async () => { const n = await load(c.name); if (!root.isConnected && g) return; if (!n) { root.replaceChildren(make("p", "fsaid warn-t", "This skill could not be read.")); return; } g = n; paint(); };
  const open = (id: string) => { opened = id; paint(); };
  function paint() {
    if (!g) return; const keep = root.querySelector<HTMLElement>(".skc-side")?.scrollTop ?? 0;
    root.replaceChildren(...c.top(g, again, open), bar(g, open), space(g, open, again, c));
    const side = root.querySelector<HTMLElement>(".skc-side"); if (side) side.scrollTop = keep;
    clearInterval(timer); if (g.creating === "working" || g.boxes.some(b => b.state === "working")) timer = window.setInterval(() => { if (!root.isConnected) { clearInterval(timer); return; } void again(); }, 2500);
  }
  root.addEventListener("canvas-again", () => void again());
  if (view.fitted !== c.name) { opened = null; } void again(); return root;
}
/** the bar at the top: where the skill stands, and what is not plugged in (each opens its plug) */
function bar(g: Graph, open: (id: string) => void) {
  const b = make("div", `skc-bar ${g.missing.length ? "warn" : "good"}`); b.setAttribute("role", "status"); b.append(make("b", "", g.words.split(":")[0].replace(/\.$/, "")));
  if (g.missing.length) { const ul = make("div", "skc-miss"); for (const m of g.missing) { const x = make("button", "skc-chip", m.label) as HTMLButtonElement; x.type = "button"; x.onclick = () => open(m.id); ul.append(x); } b.append(ul); }
  return b;
}
/** the lines drawn: a service is not wired by lines (a tag on every box that uses it says it); a plug repeated per item goes to its first box only */
/** the lines drawn: only between boxes of one lane, and from a box of steps into the next lane of steps (Pieces -> Making one video), once.
 * A plug from another lane (a service, a resource, an input) draws no line: a tag on every box that uses it says it, and lights it */
export function drawn(g: Graph): [string, string][] {
  const by = new Map(g.boxes.map(b => [b.id, b])), D = depths(g), out: [string, string][] = [];
  const inLane = new Set(g.lines.filter(([a, t]) => by.get(a)?.lane === by.get(t)?.lane && by.get(a)?.kind !== "plug").map(([a]) => a));
  const crossed = new Set<string>();
  for (const [a, t] of g.lines) { const A = by.get(a), T = by.get(t); if (!A || !T) continue;
    if (A.kind === "plug") { if (A.lane === T.lane && (D.get(t) ?? 0) === 1) out.push([a, t]); continue; }      // a plug: a line only to its neighbour; else a tag
    if (A.lane === T.lane) { out.push([a, t]); continue; }
    if (!inLane.has(a) && !crossed.has(a)) { crossed.add(a); out.push([a, t]); } }                              // the end of a lane goes on into the next one, once
  return out;
}
/** the plugs that feed a box without a line: drawn as tags on it */
export function tagsOf(g: Graph, id: string, by: Map<string, Box>, lines: [string, string][]): Box[] {
  const drawnSet = new Set(lines.map(l => l.join("|")));
  return g.lines.filter(([a, t]) => t === id && by.get(a)?.kind === "plug" && !drawnSet.has(`${a}|${t}`)).map(([a]) => by.get(a)!);
}
const short = (b: Box) => b.label.replace(/^(the|a|an) /i, "").replace(/ (models?|service)$/i, "").split(/[ ,(]/).slice(0, 2).join(" ");
function depths(g: Graph) {
  const D = new Map<string, number>(g.boxes.map(b => [b.id, b.kind === "plug" ? 0 : 1])), lane = new Map(g.boxes.map(b => [b.id, b.lane])), L = g.lines.filter(([a, t]) => lane.get(a) === lane.get(t));
  for (let i = 0; i < 30; i++) { let moved = false; for (const [a, t] of L) { const v = (D.get(a) ?? 0) + 1; if (D.has(t) && v > D.get(t)! && v < 40) { D.set(t, v); moved = true; } } if (!moved) break; }
  return D;
}
/** where every box goes: lanes are bands from top to bottom, columns by how far along the lines a box is */
function layout(g: Graph, room: number) {
  // the first lane is a band along the top; lanes of plugs only stack in the left column under it; the other lanes run to their right.
  // A lane longer than the room wraps onto more rows (its plugs stay in the first column): the page scrolls down, nothing shrinks
  const D = depths(g), P = new Map<string, { x: number; y: number; h: number }>(), lanes: { id: string; title: string; note: string; x: number; y: number; w: number; h: number }[] = [];
  const used = g.lanes.filter(ln => g.boxes.some(b => b.lane === ln.id)), plugsOnly = (id: string) => g.boxes.filter(b => b.lane === id).every(b => b.kind === "plug");
  const hOf = (b: Box) => H + (b.jobs?.length ? 10 + Math.min(6, b.jobs.length) * 17 : 0) + (b.tryout ? 17 : 0);
  const place = (ln: { id: string; title: string; note: string }, x0: number, y0: number, shift: number, w0: number) => {
    const L = g.boxes.filter(b => b.lane === ln.id), cols = new Map<number, Box[]>(); for (const b of L) { const d = Math.max(0, (D.get(b.id) ?? 0) - shift); cols.set(d, [...(cols.get(d) ?? []), b]); }
    const hasPlugs = (cols.get(0) ?? []).some(b => b.kind === "plug"), first = hasPlugs ? 1 : 0, per = Math.max(1, Math.floor((w0 - 28 - first * (W + GX) + GX) / (W + GX)));
    const keys = [...cols.keys()].sort((a, b) => a - b), top = y0 + 30; let far = 0, plugH = 0, rowTop = top, rowH = 0, k = 0;
    if (hasPlugs) { let yy = top; for (const b of cols.get(0)!) { P.set(b.id, { x: x0 + 14, y: yy, h: hOf(b) }); yy += hOf(b) + GY; } plugH = yy - top; far = x0 + 14 + W; }
    for (const d of keys) {
      if (hasPlugs && d === 0) continue; if (k > 0 && k % per === 0) { rowTop += rowH + 26; rowH = 0; }
      const x = x0 + 14 + (first + k % per) * (W + GX); let yy = rowTop; for (const b of cols.get(d)!) { P.set(b.id, { x, y: yy, h: hOf(b) }); yy += hOf(b) + GY; } rowH = Math.max(rowH, yy - rowTop); far = Math.max(far, x + W); k++;
    }
    const r = { ...ln, x: x0, y: y0, w: far + 14 - x0, h: Math.max(plugH, rowTop - top + rowH) + 26 }; lanes.push(r); return r;
  };
  const full = Math.max(room, 2 * (W + GX) + 2 * PAD);
  let y = PAD; const first = used[0]; if (first) { const r = place(first, PAD, y, 0, full - 2 * PAD); y += r.h + LANE_GAP; }
  const left = used.slice(1).filter(l => plugsOnly(l.id)), right = used.slice(1).filter(l => !plugsOnly(l.id)); let yl = y, yr = y;
  for (const l of left) { const r = place(l, PAD, yl, 0, W + 28); yl += r.h + LANE_GAP; }
  const rx = left.length ? PAD + W + 28 + 30 : PAD;
  for (const l of right) { const minD = Math.min(...g.boxes.filter(b => b.lane === l.id).map(b => D.get(b.id) ?? 0)); const r = place(l, rx, yr, minD, full - PAD - rx); yr += r.h + LANE_GAP; }
  const wide = Math.max(...lanes.map(l => l.x + l.w), 400) + PAD;
  for (const l of lanes) if (!left.some(x => x.id === l.id)) l.w = wide - PAD - l.x;
  return { P, lanes, wide, high: Math.max(yl, yr) - LANE_GAP + PAD };
}
function space(g: Graph, open: (id: string) => void, again: () => void, c: Ctx) {
  const wrap = make("div", "skc-wrap"), area = make("div", "skc-area"), inner = make("div", "skc-in"), { P, lanes, wide, high } = layout(g, Math.max(700, (document.querySelector<HTMLElement>("#home .page")?.clientWidth ?? 1400) - 90));
  inner.style.width = `${wide}px`; inner.style.height = `${high}px`;
  for (const l of lanes) { const band = make("div", "skc-lane"); band.style.left = `${l.x}px`; band.style.top = `${l.y}px`; band.style.height = `${l.h}px`; band.style.width = `${l.w}px`; const t = make("div", "skc-lane-t"); t.append(make("b", "", l.title), make("small", "", l.note)); band.append(t); inner.append(band); }
  const NS = "http://www.w3.org/2000/svg", svg = document.createElementNS(NS, "svg"); svg.setAttribute("class", "skc-lines"); svg.setAttribute("width", String(wide)); svg.setAttribute("height", String(high)); svg.setAttribute("aria-hidden", "true");
  svg.innerHTML = `<defs><marker id="skc-h" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z"/></marker><marker id="skc-hl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="lit" d="M0 0L10 5L0 10z"/></marker></defs>`;
  const byId = new Map(g.boxes.map(b => [b.id, b]));
  const LINES = drawn(g);
  for (const [a, t] of LINES) {
    const A = P.get(a), B = P.get(t); if (!A || !B) continue; const x1 = A.x + W, y1 = A.y + H / 2, x2 = B.x - 2, y2 = B.y + H / 2, m = Math.max(28, (x2 - x1) / 2);
    const p = document.createElementNS(NS, "path"), sa = byId.get(a)!.state, lit = sa === "plugged" || sa === "ready";
    p.setAttribute("d", x2 > x1 ? `M${x1} ${y1} C${x1 + m} ${y1} ${x2 - m} ${y2} ${x2} ${y2}` : `M${x1} ${y1} C${x1 + 60} ${y1} ${x2 - 60} ${y2} ${x2} ${y2}`);
    p.setAttribute("class", `edge${lit ? " lit" : ""}${sa === "needs" ? " bad" : ""}`); p.setAttribute("marker-end", `url(#${lit ? "skc-hl" : "skc-h"})`); p.dataset.from = a; p.dataset.to = t; svg.append(p);
  }
  inner.append(svg);
  for (const b of g.boxes) {
    const p = P.get(b.id); if (!p) continue; const e = make("button", `skc-box k-${b.kind} st-${b.state}${b.faint ? " faint" : ""}${opened === b.id ? " on" : ""}${b.compulsory === "optional" ? " opt" : ""}`) as HTMLButtonElement;
    e.type = "button"; e.dataset.id = b.id; e.style.left = `${p.x}px`; e.style.top = `${p.y}px`; e.style.width = `${W}px`; e.style.height = `${p.h}px`;
    const top = make("span", "skc-top"); top.append(make("i", "skc-dot"), make("b", "", b.label)); if (b.changed) { const m = make("span", "skc-new", "new"); m.title = b.changed; top.append(m); }
    if (b.model) { const m = make("span", `skc-model${b.draft ? " draft" : ""}`, (MODEL_WORDS[b.model] ?? b.model) + (b.draft ? ` / draft ${MODEL_WORDS[b.draft] ?? b.draft}` : "")); m.title = b.draft ? `Runs with ${MODEL_WORDS[b.model]}; ${MODEL_WORDS[b.draft] ?? b.draft} is a draft until a whole video proves it` : `Runs with ${MODEL_WORDS[b.model] ?? b.model}`; top.append(m); }
    else if (b.kind === "stop") top.append(make("span", "skc-model you", "You"));
    e.append(top, make("span", "skc-line", (b.model ? b.line.replace(/^[^;]*; /, "") : b.line) || STATE_WORDS[b.state] || ""));
    if (b.tryout) e.append(make("span", "skc-try", b.tryout));
    const svc = tagsOf(g, b.id, byId, LINES);
    if (svc.length) { const u = make("span", "skc-uses"); for (const s of svc.slice(0, 5)) { const t = make("span", `st-${s.state}`, short(s)); t.dataset.src = s.id; t.title = `Uses ${s.label}: ${s.line}`; u.append(t); } if (svc.length > 5) u.append(make("span", "", `+${svc.length - 5}`)); e.append(u); }
    e.onmouseenter = () => lightUp(inner, b.id, true); e.onmouseleave = () => lightUp(inner, b.id, false);
    if (b.jobs?.length) { const j = make("span", "skc-jobs"); for (const x of b.jobs.slice(0, 6)) j.append(make("span", "", `${x.label}${x.who ? ` (${x.who}, a guess)` : ""}`)); e.append(j); }
    e.title = `${b.label}\n${g.states[b.state] ?? STATE_WORDS[b.state] ?? b.state}${b.line ? `: ${b.line}` : ""}${b.missing.length ? `\nMissing: ${b.missing.join("; ")}` : ""}${b.changed ? `\n${b.changed}` : ""}`;
    e.setAttribute("aria-label", e.title.replaceAll("\n", ". ")); e.onclick = ev => { ev.stopPropagation(); if (moved) return; open(b.id); };
    if (b.drop && g.boxes.some(x => x.id === b.id)) dropOn(e, b, g, c, again);
    inner.append(e);
  }
  area.append(inner); wrap.append(area);
  // pan and zoom
  const apply = () => { inner.style.transform = `translate(${view.x}px, ${view.y}px) scale(${view.z})`; wrap.style.height = `${Math.ceil(high * view.z) + 12}px`; zl.textContent = `${Math.round(view.z * 100)}%`; };
  let moved = false, from: { x: number; y: number; vx: number; vy: number } | null = null;
  area.onpointerdown = e => { if ((e.target as HTMLElement).closest(".skc-box") && e.button !== 1) { from = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y }; moved = false; return; } from = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y }; moved = false; area.setPointerCapture(e.pointerId); area.classList.add("grab"); };
  area.onpointermove = e => { if (!from) return; const dx = e.clientX - from.x, dy = e.clientY - from.y; if (Math.abs(dx) + Math.abs(dy) > 4) moved = true; if (!moved) return; view.x = from.vx + dx; view.y = from.vy + dy; apply(); };
  area.onpointerup = () => { from = null; area.classList.remove("grab"); setTimeout(() => moved = false, 0); };
  area.onwheel = e => { if (!e.ctrlKey) return; e.preventDefault(); const r = area.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top, z = Math.min(1.6, Math.max(0.3, view.z * (e.deltaY < 0 ? 1.1 : 1 / 1.1))); view.x = mx - (mx - view.x) * z / view.z; view.y = my - (my - view.y) * z / view.z; view.z = z; apply(); };
  const tools = make("div", "skc-tools"), zl = make("span", "skc-z"), b = (t: string, l: string, f: () => void) => { const x = make("button", "quiet", t) as HTMLButtonElement; x.type = "button"; x.setAttribute("aria-label", l); x.title = l; x.onclick = f; return x; };
  const fit = (all = false) => { const r = area.getBoundingClientRect(); if (!r.width) return; view.z = Math.min(1, Math.max(all ? 0.3 : 0.62, all ? Math.min(r.width / wide, r.height / high) : r.width / wide)); view.x = Math.max(0, (r.width - wide * view.z) / 2); view.y = 0; apply(); };
  tools.append(b("−", "Zoom out", () => { view.z = Math.max(0.3, view.z / 1.2); apply(); }), zl, b("+", "Zoom in", () => { view.z = Math.min(1.6, view.z * 1.2); apply(); }), b("Fit", "Show all of it", () => fit(true)));
  const legend = make("div", "skc-legend"); for (const s of ["plugged", "needs", "unbuilt", "working", "failed", "optional", "without", ...(g.boxes.some(x => x.state === "waiting") ? ["waiting"] : [])]) legend.append(make("span", `st-${s}`, g.states[s] ?? STATE_WORDS[s]));
  wrap.append(tools, legend);
  // the side panel of the box that is open
  const ob = opened ? g.boxes.find(x => x.id === opened) : null;
  if (ob) { const side = make("aside", "skc-side"); side.setAttribute("aria-label", ob.label); const x = b("×", "Close", () => { opened = null; wrap.querySelector(".skc-side")?.remove(); wrap.querySelectorAll(".skc-box.on").forEach(e => e.classList.remove("on")); }); x.classList.add("x"); const h = make("div", "cs-top"); h.append(make("h2", "", ob.label), x); side.append(h, c.panel(ob, g, again)); wrap.append(side); }
  wrap.style.height = `${Math.ceil(high * view.z) + 12}px`; if (view.fitted !== g.name) { view.fitted = g.name; view.z = 1; view.x = 0; view.y = 0; } apply();
  return wrap;
}
/** a plug and the boxes that use it light up together */
function lightUp(inner: HTMLElement, id: string, on: boolean) {
  const me = inner.querySelector<HTMLElement>(`.skc-box[data-id="${CSS.escape(id)}"]`); if (!me) return; me.classList.toggle("hl", on);
  for (const t of inner.querySelectorAll<HTMLElement>(`.skc-uses [data-src="${CSS.escape(id)}"]`)) { t.classList.toggle("hl", on); t.closest(".skc-box")?.classList.toggle("hl", on); }
  for (const t of me.querySelectorAll<HTMLElement>(".skc-uses [data-src]")) inner.querySelector(`.skc-box[data-id="${CSS.escape(t.dataset.src!)}"]`)?.classList.toggle("hl", on);
}
const KIND_OF = (b: Box, f: File) => { const t = f.type.split("/")[0], id = b.id.toLowerCase(); if (t === "audio") return id.includes("music") ? "music" : "sound"; if (t === "image") return id.includes("watermark") ? "watermark" : "picture"; if (t === "video") return id.includes("music") ? "music" : "clip"; return ""; };
/** a file dropped from Windows on a resource plug is given to the skill */
function dropOn(e: HTMLElement, b: Box, g: Graph, c: Ctx, again: () => void) {
  e.ondragover = ev => { if (ev.dataTransfer?.types.includes("Files")) { ev.preventDefault(); e.classList.add("drop"); } };
  e.ondragleave = () => e.classList.remove("drop");
  e.ondrop = async ev => {
    ev.preventDefault(); e.classList.remove("drop"); const files = [...ev.dataTransfer?.files ?? []]; if (g.draft) { c.note("Build the skill first: then it can keep files."); return; }
    for (const f of files) {
      const kind = KIND_OF(b, f); if (!kind) { c.note(`${f.name} is not a sound, picture or clip.`); continue; }
      const r = await fetch("/canvas_drop", { method: "POST", headers: { "Content-Type": "application/octet-stream", "X-Name": encodeURIComponent(f.name), "X-Skill": encodeURIComponent(g.name), "X-Kind": kind }, body: f });
      c.note(r.ok ? `Kept ${f.name} in the skill's resources.` : `${f.name} was not kept: ${await r.text()}`);
    }
    again();
  };
}
