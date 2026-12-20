// The Skills page: the list of skills, and one skill as a grid of its agents (like n8n) with the chat beside it.
// A box is one agent: its name and its model. Lines follow the links. Drag a box to move it, the wheel zooms, drag the ground to pan.
import { make, menu, choice, question } from "./menu.js";
import { credits } from "./credits.js";

type Post = (what: string, body: object) => Promise<any | null>;
type Listed = { name: string; file?: string; agents: number; branches: string[] };
type Agent = { id: string; title: string; model: string; x?: number; y?: number; state?: string; credits?: number; seconds?: number };
type Run = { id: string; state: string; waiting?: { agent: string; question: string; answers: string[] } | null } | null;
type Skill = { name: string; branch: string; branches: string[]; agents: Agent[]; links: [string, string][]; run: Run };

let post: Post, note: (t: string) => void, page: HTMLElement | null = null;
let at: { name: string; branch: string } | null = null, chosen = "", skill: Skill | null = null, talking = "", polling = 0;
const view = { x: 0, y: 0, z: 1 }, place = new Map<string, { x: number; y: number }>();
const BOX = 72, WIDE = 140, PX = 150, PY = 150, ROW = 210;
export const MODELS: [string, string][] = [["fable", "Fable 5.2"], ["opus", "Opus 5.5"], ["sonnet", "Sonnet 5.5"], ["haiku", "Haiku 5.5"]];
const modelName = (m: string) => MODELS.find(x => x[0] === m)?.[1] ?? (m ? m[0].toUpperCase() + m.slice(1) : "");
const SVG = "http://www.w3.org/2000/svg";
const svg = (tag: string, a: Record<string, string | number> = {}) => { const e = document.createElementNS(SVG, tag); for (const k in a) e.setAttribute(k, String(a[k])); return e; };
const ICONS: Record<string, string> = {
  analysis: "M7 3.5a3.5 3.5 0 1 0 0 7a3.5 3.5 0 1 0 0-7M9.6 9.6l3.9 3.9", script_writer: "m10.6 2.9 2.5 2.5L5.6 13H3v-2.6zM9 4.5l2.5 2.5",
  voice_writer: "M8 2.5a2 2 0 0 0-2 2v3a2 2 0 0 0 4 0v-3a2 2 0 0 0-2-2M4 7.5a4 4 0 0 0 8 0M8 11.5v2", allocator: "M4 4.5a1.5 1.5 0 1 0 0 .01M4 11.5a1.5 1.5 0 1 0 0 .01M5.2 5.4 13 11M5.2 10.6 13 5",
  effects: "M8 2v3M8 11v3M2 8h3M11 8h3M4 4l1.8 1.8M10.2 10.2 12 12M4 12l1.8-1.8M10.2 5.8 12 4", animator: "M2.5 3.5h11v9h-11zM6.5 6v4l3.5-2z",
  finisher: "M2.5 4h11v8h-11zM5 8.8h2M9 8.8h2M5 6.8h6", workflow_reviewer: "M3 4h6M3 8h6M3 12h4M10.5 11.5l1.5 1.5 2.5-3", final_reviewer: "M8 2.3l1.7 3.6 3.9.5-2.9 2.7.8 3.9L8 11.1 4.5 13l.8-3.9-2.9-2.7 3.9-.5z",
};
const ANY = "M3 3.5h10v9H3zM6 7h.01M10 7h.01M6 10h4";
const HUES = ["#d97757", "#5b9bd5", "#57b583", "#a68bfa", "#e6b34d", "#f07a9a", "#4fb6c2", "#c98bd9", "#8fa86a"];
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;

export function start(p: Post, n: (t: string) => void) {
  post = p; note = n; try { const s = JSON.parse(sessionStorage.getItem("skill") || "null"); if (s?.name) at = s; } catch { /* none */ }
}
/** the page inside the start page: the list, or the skill that was open */
export function draw(into: HTMLElement) { page = into; if (at) void open(at.name, at.branch); else void list(); }
/** leaving the Skills page: the chat panel goes back to the video's chat */
export function leave() {
  document.body.classList.remove("at-skill", "at-agent"); el("skillhead")?.remove(); const say = el("say"); if (say) say.dataset.placeholder = "Write to Claude"; clearInterval(polling); polling = 0;
  if (talking) { talking = ""; void post("skill/chat", {}); }
}
/** news from the app about a skill's run */
export function news(o: { name?: string }) { if (at && (!o.name || o.name === at.name)) void load(); }

// ---------- the list ----------
async function list() {
  leave(); at = null; skill = null; chosen = ""; place.clear(); sessionStorage.removeItem("skill"); if (!page) return;
  const box = make("div", "projects skills"), head = make("div", "head"), grid = make("div", "grid"), fresh = make("button", "new main"), top = make("div", "start");
  head.append(make("h1", "", "Skills")); fresh.innerHTML = `<svg viewBox="0 0 16 16"><path d="M8 3v10M3 8h10"/></svg>`; fresh.append(make("span", "", "New skill")); fresh.onclick = () => void create(); top.append(fresh);
  box.append(head, top, grid); page.replaceChildren(box);
  let L: Listed[] = []; try { const a = await (await fetch("/skills")).json(); L = Array.isArray(a) ? a : []; } catch { note("Skills cannot be read"); }
  grid.replaceChildren(...L.map(card)); if (!L.length) grid.append(make("div", "nothing", "None"));
}
function card(s: Listed) {
  const c = make("div", "card"), open_ = make("button", "open"), pic = make("div", "pic graph"), words = make("span", "words"), more = make("button", "more");
  c.dataset.name = s.name; pic.append(mini(s.agents)); words.append(make("span", "title", s.name)); open_.append(pic, words); open_.onclick = () => void open(s.name, "main");
  more.innerHTML = `<svg viewBox="0 0 16 16"><path d="M3.5 8h.01M8 8h.01M12.5 8h.01" stroke-width="2.4"/></svg>`; more.setAttribute("aria-label", `More for ${s.name}`); more.setAttribute("aria-haspopup", "true");
  more.onclick = e => { e.stopPropagation(); things(s, more); }; c.oncontextmenu = e => { e.preventDefault(); things(s, more); }; c.append(open_, more); return c;
}
/** a small drawing of the chain of agents, for the card */
function mini(n: number) {
  const k = Math.max(1, Math.min(n, 12)), per = Math.min(k, 5), rows = Math.ceil(k / per), s = svg("svg", { viewBox: `0 0 ${per * 30 + 10} ${rows * 30 + 10}`, class: "mini-g" });
  for (let i = 0; i < k; i++) { const r = Math.floor(i / per), c = i % per, x = 10 + c * 30, y = 10 + r * 30; if (i && c) s.append(svg("path", { d: `M${x - 18} ${y + 6}h18`, class: "l" })); s.append(svg("rect", { x, y, width: 12, height: 12, rx: 3.5, style: `stroke:${HUES[i % HUES.length]}` })); }
  return s;
}
function things(s: Listed, from: HTMLElement) {
  menu(from, 220, box => box.append(choice({ label: "Open", run: () => void open(s.name, "main") }), choice({ label: "Rename...", run: async () => { const t = await ask("Rename", "Rename", "Name", s.name); if (t && t !== s.name && await post("skill", { do: "rename", name: s.name, to: t })) void list(); } }),
    make("hr"), choice({ label: "Delete...", run: async () => { if (await question(`Delete "${s.name}"?`, "", "Delete") && await post("skill", { do: "delete", name: s.name })) void list(); } })));
}
function ask(title: string, yes: string, field: string, value = "") { const q = question(title, "", yes, field); const i = [...document.querySelectorAll<HTMLInputElement>("dialog input")].pop(); if (i && value) { i.value = value; i.select(); } return q; }
async function create() { const n = await ask("New skill", "Make", "Name"); if (!n) return; const a = await post("skill", { do: "new", name: n }); if (a) void open(a.name ?? n, "main"); }

// ---------- one skill ----------
async function open(name: string, branch: string) {
  const same = at?.name === name; at = { name, branch }; sessionStorage.setItem("skill", JSON.stringify(at)); if (!same) { chosen = ""; place.clear(); }
  if (!page) return; document.body.classList.add("at-skill");
  const box = make("div", "sk"), top = make("div", "sk-top"), back = make("button", "quiet sk-back"), title = make("b", "sk-name", name), branchB = make("button", "pick quiet sk-branch"), run = make("button", "main sk-run"), ground = make("div", "sk-ground"), world = make("div", "sk-world"), lines = svg("svg", { class: "sk-lines" });
  back.innerHTML = `<svg viewBox="0 0 16 16"><path d="M10 3 5 8l5 5"/></svg>`; back.setAttribute("aria-label", "Skills"); back.title = "Skills"; back.onclick = () => void list();
  branchB.innerHTML = `<svg viewBox="0 0 16 16"><path d="M5 3v10M5 9c0-3 6-2 6-5M11 3.5v.5"/><circle cx="5" cy="13" r="1.3"/><circle cx="5" cy="3" r="1.3"/><circle cx="11" cy="3" r="1.3"/></svg>`; branchB.append(make("span", "", branch)); branchB.onclick = () => branches(branchB);
  run.onclick = () => void (skill?.run && live(skill.run) ? stop() : start_());
  top.append(back, title, branchB, make("span", "sk-state"), run); lines.append(arrowhead()); world.append(lines); ground.append(world); box.append(top, ground); page.replaceChildren(box);
  pans(ground); const first = !skill || skill.name !== name; if (skill && !first && skill.agents.every(a => place.has(a.id))) paint(); await load(); if (first || !same) fit(); else apply(); talk(); head();
}
function arrowhead() { const d = svg("defs"), m = svg("marker", { id: "sk-arrow", viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse" }); m.append(svg("path", { d: "M1 1.5 9 5 1 8.5", class: "arrow" })); d.append(m); return d; }
async function load() {
  if (!at) return; let s: Skill | null = null;
  try { const r = await fetch(`/skill?name=${encodeURIComponent(at.name)}&branch=${encodeURIComponent(at.branch)}`); if (r.ok) s = await r.json(); else { note((await r.text()) || "Cannot be read"); } } catch { note("The app does not answer"); }
  if (!s || !at || s.name !== at.name) return; const was = skill?.run; skill = s; if (s.branch !== at.branch) { at.branch = s.branch; sessionStorage.setItem("skill", JSON.stringify(at)); }
  const given = s.agents.every(a => Number.isFinite(a.x) && Number.isFinite(a.y)) && new Set(s.agents.map(a => `${a.x},${a.y}`)).size === s.agents.length;
  if (given) for (const a of s.agents) place.set(a.id, { x: a.x!, y: a.y! });
  if (s.agents.some(a => !place.has(a.id))) layout();
  paint(); const on = live(s.run);
  if (on && !polling) polling = window.setInterval(() => void load(), 2000); if (!on && polling) { clearInterval(polling); polling = 0; }
  if (s.run?.waiting && !was?.waiting && chosen && document.getElementById("say")?.textContent === "") select("");
}
/** places for boxes that have none: columns by the order of the links, in rows that fit the window */
function layout() {
  const s = skill!, depth = new Map<string, number>(), ids = s.agents.map(a => a.id);
  for (const id of ids) depth.set(id, 0);
  for (let k = 0; k < ids.length; k++) for (const [a, b] of s.links) if (depth.has(a) && depth.has(b) && depth.get(b)! < depth.get(a)! + 1) depth.set(b, depth.get(a)! + 1);
  const cols: string[][] = []; for (const id of ids) (cols[depth.get(id)!] ??= []).push(id); const C = cols.filter(Boolean);
  const W = (document.querySelector<HTMLElement>(".sk-ground")?.clientWidth || 900) - 80, per0 = Math.max(2, Math.floor((W + PX - WIDE) / PX)), rows = Math.ceil(C.length / per0), per = Math.ceil(C.length / rows);
  let top = 0;
  for (let r = 0; r < rows; r++) {
    const part = C.slice(r * per, r * per + per), tall = Math.max(...part.map(c => c.length));
    part.forEach((c, i) => c.forEach((id, j) => { if (!place.has(id)) place.set(id, { x: i * PX, y: top + j * PY + (tall - c.length) * PY / 2 }); }));
    top += (tall - 1) * PY + ROW;
  }
}
const STATE: Record<string, string> = { waiting: "Waiting", working: "Working", done: "Done", failed: "Failed", skipped: "Skipped", stopped: "Stopped", "waiting for you": "Waiting for you" };
const live = (r: Run) => !!r && (r.state === "working" || r.state === "waiting for you");
const cls = (st: string) => st === "waiting for you" ? "asking" : st.replace(/\W+/g, "-");
function paint() {
  const world = document.querySelector<HTMLElement>(".sk-world"), s = skill; if (!world || !s) return;
  for (const n of [...world.querySelectorAll(".sk-node")]) n.remove();
  const waits = s.run?.waiting?.agent ?? "";
  s.agents.forEach((a, i) => {
    const p = place.get(a.id)!, n = make("div", "sk-node"), b = make("div", "sk-box"), st = a.id === waits ? "waiting for you" : a.state ?? "";
    n.dataset.id = a.id; n.style.left = `${p.x - (WIDE - BOX) / 2}px`; n.style.top = `${p.y}px`; n.style.setProperty("--hue", HUES[i % HUES.length]); if (st) n.classList.add(`st-${cls(st)}`); if (a.id === chosen) n.classList.add("sel");
    b.innerHTML = `<svg viewBox="0 0 16 16"><path d="${ICONS[a.id] ?? ANY}"/></svg>`; b.append(make("i", "port in"), make("i", "port out")); if (st) { const g = make("span", "badge"); g.title = STATE[st] ?? st; b.append(g); }
    n.append(b, make("div", "sk-title", a.title), make("div", "sk-model", modelName(a.model)));
    if ((a.credits ?? 0) > 0 || (a.seconds ?? 0) > 0) n.append(make("div", "sk-took", [a.credits ? credits(a.credits) : "", a.seconds ? `${Math.round(a.seconds)} s` : ""].filter(Boolean).join(" · ")));
    drags(n, a.id); world.append(n);
  });
  links(); const t = document.querySelector<HTMLElement>(".sk-state"); if (t) t.textContent = s.run ? STATE[s.run.state] ?? "" : "";
  const r = document.querySelector<HTMLElement>(".sk-run"); if (r) { const on = live(s.run); r.textContent = on ? "Stop" : "Run"; r.classList.toggle("main", !on); }
  const bb = document.querySelector(".sk-branch span"); if (bb) bb.textContent = s.branch;
}
/** a line with round corners through the points */
function rounded(P: [number, number][], r = 14) {
  let d = `M${P[0][0]} ${P[0][1]}`;
  for (let i = 1; i < P.length - 1; i++) {
    const [ax, ay] = P[i - 1], [bx, by] = P[i], [cx, cy] = P[i + 1], l1 = Math.hypot(bx - ax, by - ay), l2 = Math.hypot(cx - bx, cy - by), k = Math.min(r, l1 / 2, l2 / 2);
    d += ` L${bx - (bx - ax) / l1 * k} ${by - (by - ay) / l1 * k} Q${bx} ${by} ${bx + (cx - bx) / l2 * k} ${by + (cy - by) / l2 * k}`;
  }
  const [x, y] = P[P.length - 1]; return d + ` L${x} ${y}`;
}
function links() {
  const g = document.querySelector<SVGSVGElement>(".sk-lines"), s = skill; if (!g || !s) return;
  for (const p of [...g.querySelectorAll("path.edge")]) p.remove();
  for (const [a, b] of s.links) {
    const p = place.get(a), q = place.get(b); if (!p || !q) continue;
    const sx = p.x + BOX + 4, sy = p.y + BOX / 2, tx = q.x - 6, ty = q.y + BOX / 2; let d: string;
    const over = [...place.entries()].filter(([k, n]) => k !== a && k !== b && n.x > p.x + 10 && n.x < q.x - 10 && Math.abs(n.y + BOX / 2 - (sy + (ty - sy) * (n.x + BOX / 2 - sx) / (tx - sx))) < BOX / 2 + 16).map(([, n]) => n);
    if (tx - sx >= 24 && over.length) { const up = Math.min(p.y, q.y, ...over.map(n => n.y)) - 30; d = rounded([[sx, sy], [sx + 24, sy], [sx + 24, up], [tx - 24, up], [tx - 24, ty], [tx, ty]], 18); }
    else if (tx - sx >= 24) { const c = Math.max(36, (tx - sx) / 2); d = `M${sx} ${sy} C${sx + c} ${sy} ${tx - c} ${ty} ${tx} ${ty}`; }
    else { const below = q.y > p.y + BOX + 60, mid = below ? (p.y + BOX + 62 + q.y) / 2 + 4 : Math.max(p.y, q.y) + BOX + 80; d = rounded([[sx, sy], [sx + 24, sy], [sx + 24, mid], [tx - 24, mid], [tx - 24, ty], [tx, ty]]); }
    const e = svg("path", { d, class: "edge", "marker-end": "url(#sk-arrow)" }); const w = s.run?.waiting?.agent; if (s.agents.find(x => x.id === a)?.state === "working" || s.agents.find(x => x.id === b)?.state === "working" || w === b) e.classList.add("live"); g.append(e);
  }
}
// ---------- moving around ----------
function apply() {
  const w = document.querySelector<HTMLElement>(".sk-world"), g = document.querySelector<HTMLElement>(".sk-ground"); if (!w || !g) return;
  w.style.transform = `translate(${view.x}px, ${view.y}px) scale(${view.z})`; let k = 22 * view.z; while (k < 13) k *= 2; g.style.backgroundSize = `${k}px ${k}px`; g.style.backgroundPosition = `${view.x}px ${view.y}px`;
}
function fit() {
  const g = document.querySelector<HTMLElement>(".sk-ground"); if (!g || !place.size) { apply(); return; }
  const P = [...place.values()], x0 = Math.min(...P.map(p => p.x)) - (WIDE - BOX) / 2, x1 = Math.max(...P.map(p => p.x)) + BOX + (WIDE - BOX) / 2, y0 = Math.min(...P.map(p => p.y)), y1 = Math.max(...P.map(p => p.y)) + BOX + 60;
  const W = g.clientWidth, H = g.clientHeight; view.z = Math.max(0.35, Math.min(1.1, (W - 80) / (x1 - x0), (H - 80) / (y1 - y0))); view.x = (W - (x1 - x0) * view.z) / 2 - x0 * view.z; view.y = (H - (y1 - y0) * view.z) / 2 - y0 * view.z; apply();
}
function pans(g: HTMLElement) {
  let from: { x: number; y: number; vx: number; vy: number; moved: boolean } | null = null;
  g.onpointerdown = e => { if ((e.target as HTMLElement).closest(".sk-node")) return; try { g.setPointerCapture(e.pointerId); } catch { /* a pen that left */ } from = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y, moved: false }; g.classList.add("panning"); };
  g.onpointermove = e => { if (!from) return; const dx = e.clientX - from.x, dy = e.clientY - from.y; if (Math.abs(dx) + Math.abs(dy) > 3) from.moved = true; view.x = from.vx + dx; view.y = from.vy + dy; apply(); };
  g.onpointerup = g.onpointercancel = () => { if (from && !from.moved) select(""); from = null; g.classList.remove("panning"); };
  g.onwheel = e => { e.preventDefault(); const r = g.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top, z = Math.max(0.3, Math.min(2, view.z * Math.exp(-e.deltaY * 0.0015))); view.x = mx - (mx - view.x) * z / view.z; view.y = my - (my - view.y) * z / view.z; view.z = z; apply(); };
  new ResizeObserver(() => apply()).observe(g);
}
function drags(n: HTMLElement, id: string) {
  let from: { x: number; y: number; px: number; py: number; moved: boolean } | null = null;
  n.onpointerdown = e => { e.stopPropagation(); try { n.setPointerCapture(e.pointerId); } catch { /* a pen that left */ } const p = place.get(id)!; from = { x: e.clientX, y: e.clientY, px: p.x, py: p.y, moved: false }; };
  n.onpointermove = e => { if (!from) return; const dx = (e.clientX - from.x) / view.z, dy = (e.clientY - from.y) / view.z; if (Math.abs(dx) + Math.abs(dy) > 3) { from.moved = true; n.classList.add("moving"); } if (!from.moved) return; const p = { x: Math.round(from.px + dx), y: Math.round(from.py + dy) }; place.set(id, p); n.style.left = `${p.x - (WIDE - BOX) / 2}px`; n.style.top = `${p.y}px`; links(); };
  n.onpointerup = n.onpointercancel = () => { const f = from; from = null; n.classList.remove("moving"); if (!f) return; if (f.moved) void keep(); else select(id); };
}
/** the places of all boxes go into the skill file, so the grid stays as it was left */
async function keep() {
  if (!at || !skill) return; const s = skill, todo = s.agents.filter(a => { const p = place.get(a.id)!; return p.x !== a.x || p.y !== a.y; });
  for (const a of todo) { const p = place.get(a.id)!; a.x = p.x; a.y = p.y; await post("skill/agent", { name: at.name, branch: at.branch, agent: a.id, x: p.x, y: p.y }); }
}
// ---------- the chat beside it ----------
function select(id: string) {
  if (chosen === id && talking) return; chosen = id; for (const n of document.querySelectorAll<HTMLElement>(".sk-node")) n.classList.toggle("sel", n.dataset.id === id); talk(); head();
}
function talk() {
  if (!at) return; const k = `${at.name}/${at.branch}/${chosen}`; if (k === talking) return; talking = k;
  void post("skill/chat", { name: at.name, branch: at.branch, ...(chosen ? { agent: chosen } : {}) });
}
/** above the chat: the workflow's name, or the agent's name, its model and its skill text */
function head() {
  const aside = document.querySelector("aside > header"); if (!aside || !at) return; let h = el("skillhead"); if (!h) { h = make("div"); h.id = "skillhead"; aside.prepend(h); }
  const a = skill?.agents.find(x => x.id === chosen); document.body.classList.toggle("at-agent", !!a); h.replaceChildren();
  const say = el("say"); if (say) say.dataset.placeholder = a ? `Write to ${a.title}` : "Write to the workflow";
  if (!a) { h.append(make("b", "", "Workflow")); return; }
  const m = make("button", "pick quiet sk-modelpick"), t = make("button", "quiet sk-skill", "Skill"); m.append(make("span", "", modelName(a.model))); m.setAttribute("aria-haspopup", "true"); m.title = "Model";
  m.onclick = () => menu(m, 200, box => box.append(...MODELS.map(([v, n]) => choice({ label: n, on: v === a.model, run: async () => { if (at && await post("skill/agent", { name: at.name, branch: at.branch, agent: a.id, model: v })) { a.model = v; paint(); head(); } } }))));
  t.onclick = () => void text(a); h.append(make("b", "", a.title), m, t);
}
/** the agent's own skill: plain text, to read and change by hand */
async function text(a: Agent) {
  if (!at) return; const here = { ...at }; let s = "";
  try { const r = await fetch(`/skill/agent?name=${encodeURIComponent(here.name)}&branch=${encodeURIComponent(here.branch)}&agent=${encodeURIComponent(a.id)}`); if (!r.ok) { note((await r.text()) || "Cannot be read"); return; } s = (await r.json()).skill ?? ""; } catch { note("The app does not answer"); return; }
  const d = document.createElement("dialog"), f = document.createElement("form"), t = document.createElement("textarea"), row = make("div", "row"), no = make("button", "", "Cancel") as HTMLButtonElement, ok = make("button", "main", "Save") as HTMLButtonElement;
  d.className = "sk-text"; t.value = s; t.spellcheck = false; t.setAttribute("aria-label", "Skill"); no.type = "button"; row.append(no, ok); f.append(make("h2", "", `${a.title} · Skill${here.branch !== "main" ? ` · ${here.branch}` : ""}`), t, row); d.append(f); document.body.append(d);
  const end = () => { d.close(); d.remove(); }; no.onclick = end; d.oncancel = e => { if (t.value !== s) { e.preventDefault(); } else end(); };
  f.onsubmit = async e => { e.preventDefault(); ok.disabled = true; if (await post("skill/agent", { name: here.name, branch: here.branch, agent: a.id, skill: t.value })) end(); else ok.disabled = false; };
  d.showModal(); t.focus(); t.setSelectionRange(0, 0); t.scrollTop = 0;
}
// ---------- branches ----------
function branches(from: HTMLElement) {
  if (!at || !skill) return; const s = skill, here = at;
  menu(from, 240, box => {
    box.append(make("div", "caption", "Branch"), ...["main", ...s.branches.filter(b => b !== "main")].map(b => choice({ label: b, on: b === here.branch, run: () => void open(here.name, b) })), make("hr"),
      choice({ label: "New branch...", run: async () => { const n = await ask("New branch", "Make", "Name"); if (!n) return; const a = await post("skill/branch", { name: here.name, do: "new", branch: n }); if (a) void open(here.name, a.branch ?? n); } }));
    if (here.branch !== "main") box.append(choice({ label: "Up to main", run: async () => { if (await question(`Up "${here.branch}" to main?`, "", "Up to main") && await post("skill/branch", { name: here.name, do: "up", branch: here.branch })) void open(here.name, "main"); } }),
      choice({ label: "Delete branch...", run: async () => { if (await question(`Delete "${here.branch}"?`, "", "Delete") && await post("skill/branch", { name: here.name, do: "delete", branch: here.branch })) void open(here.name, "main"); } }));
  });
}
// ---------- a run ----------
async function stop() { if (at && await post("skill/stop", { name: at.name })) void load(); }
function start_() {
  if (!at) return; const here = { ...at }, d = document.createElement("dialog"), f = document.createElement("form"), row = make("div", "row"), no = make("button", "", "Cancel") as HTMLButtonElement, ok = make("button", "main", "Run") as HTMLButtonElement;
  const field = (label: string, what: string) => { const i = make("input") as HTMLInputElement, b = make("button", "", "Choose...") as HTMLButtonElement, w = make("div", "sk-path"); i.setAttribute("aria-label", label); i.dataset.what = what; i.value = localStorage.getItem(`run-${what}`) ?? ""; b.type = "button"; b.onclick = async () => { const a = await post("skill/pick", { what }); if (a?.path) { i.value = a.path; check(); } }; i.oninput = () => check(); w.append(i, b); f.append(make("div", "caption", label), w); return i; };
  d.className = "sk-rundlg"; f.append(make("h2", "", "Run")); const rec = field("Recording", "recording"), dir = field("Folder", "folder"); no.type = "button"; row.append(no, ok); f.append(row); d.append(f); document.body.append(d);
  const check = () => { ok.disabled = !rec.value.trim() || !dir.value.trim(); }; check();
  const end = () => { d.close(); d.remove(); }; no.onclick = end; d.oncancel = e => { e.preventDefault(); end(); };
  f.onsubmit = async e => { e.preventDefault(); const r = rec.value.trim().replace(/^"|"$/g, ""), o = dir.value.trim().replace(/^"|"$/g, ""); if (!r || !o) return; ok.disabled = true;
    const a = await post("skill/run", { name: here.name, branch: here.branch, recording: r, folder: o }); if (!a) { ok.disabled = false; return; } localStorage.setItem("run-recording", r); localStorage.setItem("run-folder", o); end(); select(""); void load(); };
  d.showModal(); rec.focus();
}
