// The place Usage: the credits of a month, by project, by video and by agent: one table that opens level by level.
import type { Given } from "./place.js";
import { line } from "./place.js";
import { make, menu, choice } from "./menu.js";
import { credits } from "./credits.js";
import { spentOf, expectedOf, overOf } from "./graph.js";
import type { Run, Skill } from "./graph.js";
import * as list from "./list.js";
type Video = { video: string; title: string; project: string; credits: number; all_time: number; expected: number | null; trashed: boolean };
type Agent = { project: string; agent: string; name: string; credits: number; all_time: number; expected: number | null };
type Answer = { month: string; credits: number; months: { month: string; credits: number }[]; projects: { project: string; credits: number }[]; videos: Video[]; agents: Agent[]; missing: string[] };
type Inside = { name: string; credits: number; expected: number | null; over: boolean }[];
type Line = { key: string; depth: number; name: string; tag?: string; month: number | null; of: number; all?: number; expected?: number | null; over?: boolean; opens?: boolean; go?: () => void };
const EVERY = 3000, ALL = "all", LOOSE = "Without a project";
let g: Given, U: Answer | null = null, month = "", by: "video" | "agent" = "video", lacks = false, asked = 0, last = 0, timer = 0;
const shown = new Set<string>(), inside = new Map<string, Inside | null>();      // what stands open; the agents of a video, asked for when it opens
const num = (n: number) => n > 0 && n < 1 ? "under 1" : Math.round(n).toLocaleString("en-US"), monthName = (m: string) => m === ALL ? "All months" : new Date(Number(m.slice(0, 4)), Number(m.slice(5)) - 1, 1).toLocaleDateString("en-GB", { month: "long", year: "numeric" });
export const title = () => "Usage";

function style() {
  if (document.getElementById("usagecss")) return; const s = make("style"); s.id = "usagecss"; s.textContent = `
.uses { container-type: inline-size; } .use { display: grid; grid-template-columns: minmax(160px, 1.3fr) 84px minmax(90px, 1fr) 42px 92px 92px 74px 50px; align-items: center; gap: 0 14px; height: 30px; padding: 0 10px 0 4px; border-radius: 6px; } .use[aria-expanded] { cursor: pointer; } .use:not(.heads, .whole):hover { background: var(--lift); }
.use.heads { position: sticky; top: -10px; z-index: 1; margin-top: -10px; height: 34px; border-radius: 0; background: var(--side); border-bottom: 1px solid var(--line); color: var(--soft); font-size: 12px; } .use.whole { height: 40px; border-radius: 0; border-bottom: 1px solid var(--line); margin-bottom: 4px; } .use.whole .n1 { font-size: 16px; font-weight: 650; }
.use .n { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; } .use .soft, .use .pc { color: var(--soft); } .use .uname { display: flex; align-items: center; gap: 8px; min-width: 0; padding-left: calc(var(--deep) * 22px); } .use .uname .ar { width: 20px; height: 26px; flex: none; padding: 0; border: 0; background: none; position: relative; } .use .uname .ar::before { content: ""; position: absolute; left: 7px; top: 8px; border: 5px solid transparent; border-left: 7px solid var(--soft); border-right: 0; } .use .uname .ar.open::before { transform: rotate(90deg); } .use .uname .no { width: 20px; flex: none; }
.use.d0 .uname .cut { font-weight: 600; font-size: 14px; } .use.d2 { height: 26px; color: var(--soft); } .use .utag { color: var(--faint); font-size: 11.5px; white-space: nowrap; } .use .part { display: block; height: 4px; border-radius: 2px; background: var(--line); overflow: hidden; } .use .part b { min-width: 1px; } .use .goto { padding: 1px 8px; border-radius: 6px; font-size: 12px; opacity: 0; } .use:hover .goto, .use:focus-within .goto { opacity: 1; }
.uses .lacks { margin: 14px 10px 6px 32px; color: var(--faint); font-size: 12.5px; } .uses .lacks p { margin: 0 0 3px; } .uses .lacks button { padding: 0 6px; font-size: 12px; } .usebar { display: flex; gap: 2px; } .placed #top .usebar button { height: 26px; padding: 0 10px; border-color: transparent; background: none; color: var(--soft); } .placed #top .usebar button.on { background: var(--lift); color: var(--text); }
@container (max-width: 880px) { .use { grid-template-columns: minmax(130px, 1.6fr) 74px minmax(50px, .7fr) 38px 74px 74px 64px; gap: 0 10px; } .use > :nth-child(8) { display: none; } } @container (max-width: 620px) { .use { grid-template-columns: minmax(110px, 1fr) 70px 38px 74px 70px; } .use > :nth-child(3), .use > :nth-child(7) { display: none; } }`;
  document.head.append(s);
}

// ---------- the lines ----------
function lines(u: Answer): Line[] {
  const out: Line[] = [];
  for (const p of u.projects) {
    const V = u.videos.filter(v => v.project === p.project), A = u.agents.filter(a => a.project === p.project), key = `p ${p.project}`; if (!p.credits && u.month !== ALL) continue;      // nothing of it in this month
    out.push({ key, depth: 0, name: p.project || LOOSE, month: p.credits, of: u.credits, all: V.reduce((n, v) => n + v.all_time, 0), opens: true, go: list.skills().some(s => s.name === p.project) ? () => list.go("skill", p.project) : undefined }); if (!shown.has(key)) continue;
    if (by === "agent") { for (const a of A) if (a.credits || u.month === ALL) out.push({ key: `a ${p.project} ${a.agent}`, depth: 1, name: a.name, month: a.credits, of: u.credits, all: a.all_time, expected: a.expected }); continue; }
    for (const v of V) {
      if (!v.credits && u.month !== ALL) continue; const k = `v ${v.video}${v.trashed ? " trashed" : ""}`, whole = v.credits === v.all_time;
      out.push({ key: k, depth: 1, name: v.title, tag: v.trashed ? "in the trash" : "", month: v.credits, of: u.credits, all: v.all_time, expected: v.expected, opens: !v.trashed, go: v.trashed ? undefined : () => list.go("video", `projects/${v.video}`) }); if (v.trashed || !shown.has(k)) continue;
      // a run keeps what its agents took in all: a share of the month only when the whole video lies in it
      for (const a of inside.get(v.video) ?? []) out.push({ key: `${k} ${a.name}`, depth: 2, name: a.name, month: whole ? a.credits : null, of: u.credits, all: a.credits, expected: a.expected, over: a.over });
    }
  }
  return out;
}
function flip(l: Line) { if (shown.has(l.key)) shown.delete(l.key); else { shown.add(l.key); if (l.key.startsWith("v ")) void look(l.key.slice(2)); } draw(); }
function row(l: Line): HTMLElement {
  const e = make("div", `use d${l.depth}`), who = make("span", "uname"), share = make("span"), pc = l.month === null || !l.of ? null : l.month / l.of * 100, on = shown.has(l.key), go = make("span"); e.dataset.key = l.key; who.style.setProperty("--deep", String(l.depth));
  if (l.opens) { const ar = make("button", `ar${on ? " open" : ""}`); ar.setAttribute("aria-label", l.name); ar.setAttribute("aria-expanded", String(on)); e.setAttribute("aria-expanded", String(on)); e.onclick = v => { if (!(v.target as HTMLElement).closest(".goto")) flip(l); }; who.append(ar); } else who.append(make("span", "no"));
  const name = make("span", "cut", l.name); name.title = l.name; who.append(name); if (l.utag) who.append(make("small", "utag", l.utag)); if (pc !== null) { const i = make("i", "part"), b = make("b"); b.style.width = `${pc}%`; i.append(b); share.append(i); }
  if (l.go) { const b = make("button", "goto", "Open"); b.onclick = l.go; go.append(b); } const x = l.expected, more = by === "video" && x && l.all !== undefined ? l.all - x : 0, much = l.over ?? (!!x && (l.all ?? 0) > 2 * x);      // the app warns above twice the expected
  e.append(who, make("span", "n n1", l.month === null ? "" : num(l.month)), share, make("span", "n pc", pc === null ? "" : pc > 0 && pc < 1 ? "<1%" : `${Math.round(pc)}%`), make("span", "n soft", l.all === undefined ? "" : num(l.all)), make("span", "n soft", x === undefined ? "" : x === null ? "not known" : num(x)), make("span", `n ${much && more > 0 ? "over-warn" : "soft"}`, more >= 1 ? `+${num(more)}` : ""), go); return e;
}
function draw() {
  if (!U) return; const u = U, L = lines(u), view = document.getElementById("place")?.querySelector<HTMLElement>(".body"), at = view?.scrollTop ?? 0, had = (document.activeElement as HTMLElement | null)?.closest<HTMLElement>(".use")?.dataset.key, host = make("div", "uses"), top = make("div", "use heads"), sum = make("div", "use whole d0"), cap = (t: string, n = true) => make("span", n ? "n" : "", t);
  if (!u.months.length) { line(g.box, "Nothing yet"); return; }
  const who = make("span", "uname"); who.style.setProperty("--deep", "0"); who.append(make("span", "no"), make("span", "", by === "video" ? "Project, video, agent" : "Project, agent"));
  top.append(who, cap("Credits"), cap("Share", false), cap(""), cap("All months"), cap(by === "video" ? "Expected" : "Exp. per video"), cap(by === "video" ? "Over" : ""), cap("")); if (by === "agent") (top.children[5] as HTMLElement).title = "Expected credits for one video";
  const all = make("span", "uname"); all.style.setProperty("--deep", "0"); all.append(make("span", "no"), make("span", "cut", monthName(u.month))); const total = cap(num(u.credits)); total.classList.add("n1"); total.title = credits(u.credits, "0 credits"); sum.append(all, total, cap("", false), cap(""), Object.assign(cap(num(u.months.reduce((n, m) => n + m.credits, 0))), { className: "n soft" }), cap(""), cap(""), cap(""));
  host.append(top, sum, ...L.map(row)); if (!L.length) host.append(make("p", "none", "No credits in this month"));
  if (u.missing.length) { const old = u.missing.find(m => /is not known: made/.test(m)), first = old ?? u.missing[0], rest = u.missing.filter(m => m !== first), box = make("div", "lacks"), p = make("p", "", first); box.append(p); if (rest.length) { const b = make("button", "quiet", lacks ? "Less" : `${rest.length} more`); b.setAttribute("aria-expanded", String(lacks)); b.onclick = () => { lacks = !lacks; draw(); }; p.append(" ", b); if (lacks) box.append(...rest.map(m => make("p", "", m))); } host.append(box); }
  g.box.replaceChildren(host); if (view) view.scrollTop = at; if (had) [...host.querySelectorAll<HTMLElement>(".use")].find(e => e.dataset.key === had)?.querySelector<HTMLElement>(".ar")?.focus();
}
function bar() {
  const seg = make("div", "usebar"), pick = make("button", "pick") as HTMLButtonElement; seg.setAttribute("role", "group"); seg.setAttribute("aria-label", "What a project opens to");
  for (const [k, t] of [["video", "By video"], ["agent", "By agent"]] as ["video" | "agent", string][]) { const b = make("button", by === k ? "on" : "", t); b.setAttribute("aria-pressed", String(by === k)); b.onclick = () => { by = k; bar(); draw(); }; seg.append(b); }
  pick.id = "usemonth"; pick.append(make("span", "", U ? monthName(U.month) : "")); pick.onclick = () => { if (!U) return; const M = U.months, now = U.month; menu(pick, 250, box => box.append(choice({ label: monthName(ALL), about: credits(M.reduce((n, m) => n + m.credits, 0), "0 credits"), on: now === ALL, run: () => to(ALL) }), ...M.map(m => choice({ label: monthName(m.month), about: credits(m.credits, "0 credits"), on: now === m.month, run: () => to(m.month) })))); }; g.tools.replaceChildren(pick, seg);
}
function to(m: string) { month = m; void load(); }

// ---------- what the app knows ----------
/** the agents of one video: its own run says what each took */
async function look(video: string) {
  const a: { skill: Skill; run: Run } | null = await g.get(`flow/video?name=${encodeURIComponent(`projects/${video}`)}`); if (!a?.run || !a.skill) { if (!inside.has(video)) { inside.set(video, null); draw(); } return; }
  inside.set(video, a.skill.agents.map(x => ({ name: x.name, credits: spentOf(a.run, x), expected: expectedOf(a.run, x), over: !!overOf(a.run, x) })).filter(x => x.credits > 0).sort((x, y) => y.credits - x.credits)); draw();
}
async function load() {
  const n = ++asked, mine = g; last = Date.now(); const a: Answer | null = await g.get(`desk/usage${month ? `?month=${month}` : ""}`); if (n !== asked || mine !== g) return; if (!a) { if (!U) line(g.box, "The app does not answer"); return; }
  U = a; bar(); draw(); for (const k of shown) if (k.startsWith("v ") && a.videos.some(v => !v.trashed && k === `v ${v.video}`)) void look(k.slice(2));
}
export async function open(given: Given) { g = given; U = null; style(); bar(); await load(); }
export function news(o: any) { if (!["list", "flow", "flow_skill", "desk"].includes(o.type) || timer) return; timer = window.setTimeout(() => { timer = 0; if (g.box.isConnected) void load(); }, Math.max(200, last + EVERY - Date.now())); }
