// The place Activity: what ran, what stopped and why, the newest first, a day at a time. A stop has its reason in words, its one button and its raw reason behind "Details".
import type { Given } from "./place.js";
import { line } from "./place.js";
import { make, menu, choice } from "./menu.js";
import * as list from "./list.js";
type Todo = { do: "go_on" | "again" | "open"; label: string; post?: string; body?: object; open?: { place: string; id: string } };
type Item = { id: string; at?: string; video: string; title: string; project: string; agent: string; agent_name: string; kind: string; text: string; what_to_do: Todo | null; detail: string };
type Answer = { items: Item[]; more: boolean; problems: Item[] };
const RED = ["failed", "file_failed", "stuck"], HALT = ["stopped", "parked"], EVERY = 1500;      // at most one question to the server in so many thousandths: a run at work tells of itself many times a second
let g: Given, A: Answer | null = null, stops = false, pages = 1, one = { id: "", title: "" }, asked = 0, last = 0, timer = 0, busy = false, again = false;
let rows = new Map<string, { sign: string; e: HTMLElement }>(); const wide = new Set<string>(), videos = new Map<string, string>();
const bad = (x: Item) => RED.includes(x.kind) || HALT.includes(x.kind);
export const title = () => "Activity";

function style() {
  if (document.getElementById("activitycss")) return; const s = make("style"); s.id = "activitycss"; s.textContent = `
.actlist { container-type: inline-size; } .actlist h3 { position: sticky; top: -10px; z-index: 1; margin: 0; padding: 12px 10px 5px; background: var(--side); border-bottom: 1px solid var(--line); font-size: 12px; font-weight: 600; color: var(--soft); } .actlist h3:first-child { margin-top: -10px; }
.act { display: grid; grid-template-columns: 38px 8px minmax(0, 190px) minmax(0, 130px) minmax(0, 1fr) auto; align-items: center; gap: 0 12px; min-height: 28px; padding: 2px 6px 2px 10px; border-radius: 6px; } .act[data-video] { cursor: pointer; } .act[data-video]:hover { background: var(--lift); }
.act time { color: var(--faint); font-size: 12px; font-variant-numeric: tabular-nums; } .act .vname { justify-self: start; max-width: 100%; padding: 0; border: 0; background: none; text-align: left; } .act button.vname:hover { background: none; } .act .aname { color: var(--soft); } .act .says { color: var(--soft); } .act.same .vname, .act.same .aname.again { color: var(--faint); }
.act.stop .says { overflow-wrap: anywhere; } .act.due .says { color: var(--text); } .act.red .says { color: var(--bad); } .act.stop { padding-top: 4px; padding-bottom: 4px; } .act .dos { display: flex; gap: 4px; justify-content: flex-end; } .act .dos button { padding: 1px 10px; border-radius: 6px; font-size: 12px; white-space: nowrap; } .act .state.stopped { border-color: var(--soft); background: var(--soft); }
.act pre { grid-column: 5 / -1; margin: 4px 0 4px; padding: 7px 10px; background: var(--back); border-radius: 6px; font: 12px/1.45 Consolas, monospace; color: var(--soft); white-space: pre-wrap; overflow-wrap: anywhere; max-height: 180px; overflow: auto; cursor: text; user-select: text; }
.actlist .older { margin: 10px; padding: 0; font-size: 12px; } .actbar { display: flex; gap: 2px; } .placed #top .actbar button { height: 26px; padding: 0 10px; border-color: transparent; background: none; color: var(--soft); } .placed #top .actbar button.on { background: var(--lift); color: var(--text); } #actvideo { max-width: 240px; }
@container (max-width: 900px) { .act { grid-template-columns: 38px 8px minmax(0, 150px) minmax(0, 1fr) auto; } .act .aname { display: none; } .act pre { grid-column: 4 / -1; } } @container (max-width: 560px) { .act { grid-template-columns: 38px 8px minmax(0, 1fr) auto; } .act .vname { grid-column: 3 / -1; } .act .says { grid-column: 3; } .act pre { grid-column: 3 / -1; } }`;
  document.head.append(s);
}
const pad = (n: number) => String(n).padStart(2, "0"), dayKey = (d: Date) => `${d.getFullYear()}-${d.getMonth()}-${d.getDate()}`;
function dayName(d: Date) {
  const n = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(d).setHours(0, 0, 0, 0)) / 864e5), t = d.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long", ...(d.getFullYear() === new Date().getFullYear() ? {} : { year: "numeric" }) });
  return n === 0 ? `Today, ${t}` : n === 1 ? `Yesterday, ${t}` : t;
}

// ---------- one row ----------
async function act(w: Todo, b: HTMLButtonElement) {
  if (w.open) { const { place, id } = w.open; if (place === "video") list.go("video", `projects/${id}`); else if (place === "project") list.go("skill", id); else location.hash = place === "trash" ? "home//trash" : place === "settings" && id ? `settings/${id}` : place; return; }
  if (!w.post) return; b.disabled = true; const a = await g.post(w.post, w.body ?? {}); if (a && a.ok === false && a.why) g.note(String(a.why)); await load(); b.disabled = false;
}
/** a failure stays red until it is settled: then its mark alone tells of it */
function row(x: Item, same: boolean, sameAgent: boolean): HTMLElement {
  const sign = JSON.stringify([x, same, sameAgent, wide.has(x.id)]), had = rows.get(x.id); if (had?.sign === sign) return had.e;
  const e = make("div", `act${bad(x) ? " stop" : ""}${RED.includes(x.kind) && (x.what_to_do || !x.at) ? " red" : x.what_to_do ? " due" : ""}${same ? " same" : ""}`), t = make("time"), name = make(x.video ? "button" : "span", "vname cut", x.title), who = make("span", `aname cut${sameAgent ? " again" : ""}`, x.agent_name), says = make("span", `says${bad(x) ? "" : " cut"}`, x.text), dos = make("span", "dos"), w = x.what_to_do;
  e.dataset.id = x.id; e.dataset.kind = x.kind; if (x.at) { const d = new Date(x.at); t.textContent = `${pad(d.getHours())}:${pad(d.getMinutes())}`; t.title = d.toLocaleString("en-GB"); } name.title = x.title; if (!bad(x)) says.title = x.text;
  if (x.video) { e.dataset.video = x.video; e.onclick = v => { if (!(v.target as HTMLElement).closest(".dos, pre") && !getSelection()?.toString()) list.go("video", `projects/${x.video}`); }; }
  if (w) { const b = make("button", "", w.label) as HTMLButtonElement; b.onclick = () => void act(w, b); dos.append(b); }
  if (x.detail) { const b = make("button", "quiet", "Details"), on = wide.has(x.id); b.setAttribute("aria-expanded", String(on)); b.onclick = () => { if (on) wide.delete(x.id); else wide.add(x.id); draw(); g.box.querySelector<HTMLElement>(`[data-id="${x.id}"] .dos .quiet`)?.focus(); }; dos.append(b); }
  e.append(t, make("span", `state ${RED.includes(x.kind) ? "failed" : HALT.includes(x.kind) ? "stopped" : x.kind === "ready" ? "finished" : "none"}`), name, who, says, dos); if (x.detail && wide.has(x.id)) e.append(make("pre", "", x.detail)); rows.set(x.id, { sign, e }); return e;
}

// ---------- the page ----------
/** puts the rows in their order and moves none that already stands right: a button under the mouse stays there while new rows come above it */
function lay(host: HTMLElement, L: HTMLElement[]) { const keep = new Set(L); for (const c of [...host.children]) if (!keep.has(c as HTMLElement)) c.remove(); L.forEach((e, i) => { if (host.children[i] !== e) host.insertBefore(e, host.children[i] ?? null); }); }
const older = make("button", "older quiet", "Show older"), heads = new Map<string, HTMLElement>(), head = (key: string, text: string) => { let h = heads.get(key); if (!h) heads.set(key, h = make("h3")); if (h.textContent !== text) h.textContent = text; return h; };
function draw() {
  if (!A) return; const P = A.problems, I = A.items, L: HTMLElement[] = []; let day = "", was: Item | null = null;
  if (P.length) { L.push(head("now", "Cannot run now")); for (const x of P) L.push(row(x, false, false)); }
  for (const x of I) { const d = new Date(x.at!), k = dayKey(d); if (k !== day) { day = k; was = null; L.push(head(k, dayName(d))); } L.push(row(x, !!x.video && was?.video === x.video, !!was && was.video === x.video && was.agent === x.agent)); was = x; }
  if (!L.length) { line(g.box, stops ? "No stops" : "Nothing yet"); return; } if (A.more) L.push(older);
  let host = g.box.querySelector<HTMLElement>(".actlist"); if (!host) { host = make("div", "actlist"); g.box.replaceChildren(host); }
  // read further down: what stands under the eye stays there when new rows come above it
  const view = document.getElementById("place")?.querySelector<HTMLElement>(".body"), top = view?.getBoundingClientRect().top ?? 0, eye = view && view.scrollTop > 4 ? [...host.querySelectorAll<HTMLElement>(".act")].find(e => e.getBoundingClientRect().bottom > top + 30) : undefined, before = eye?.getBoundingClientRect().top ?? 0;
  if (view) view.style.overflowAnchor = "none"; lay(host, L); if (view && eye?.isConnected) { const z = view.offsetHeight ? view.getBoundingClientRect().height / view.offsetHeight : 1; view.scrollTop += (eye.getBoundingClientRect().top - before) / (z || 1); }
}
function bar() {
  const seg = make("div", "actbar"), b = (t: string, on: boolean, f: () => void) => { const e = make("button", on ? "on" : "", t); e.setAttribute("aria-pressed", String(on)); e.onclick = f; return e; }, pick = make("button", "pick") as HTMLButtonElement; seg.setAttribute("role", "group"); seg.setAttribute("aria-label", "Which lines");
  seg.append(b("All", !stops, () => only(one.id, one.title, false)), b("Stops and failures", stops, () => only(one.id, one.title, true))); pick.id = "actvideo"; pick.append(make("span", "", one.id ? one.title : "All videos"));
  pick.onclick = () => menu(pick, 280, box => box.append(choice({ label: "All videos", on: !one.id, run: () => only("", "") }), ...[...videos].map(([id, t]) => choice({ label: t, on: one.id === id, run: () => only(id, t) })))); g.tools.replaceChildren(seg, pick);
}
function only(id: string, t: string, halted = stops) { one = { id, title: t }; stops = halted; pages = 1; bar(); void load(); }
/** as many pages as he has opened, each from where the one before it ends: an older stop that was settled meanwhile is read anew too */
async function read(): Promise<Answer | null> {
  let all: Answer | null = null; const q = `${one.id ? `video=${encodeURIComponent(one.id)}&` : ""}${stops ? "kind=stops&" : ""}`;
  for (let n = 0; n < pages && (!all || all.more); n++) { const a: Answer | null = await g.get(`desk/activity?${q}${all ? `before=${encodeURIComponent(all.items.at(-1)!.at!)}` : ""}`); if (!a) return n ? all : null; all = all ? { ...all, items: [...all.items, ...a.items], more: a.more } : a; }
  return all;
}
older.onclick = async () => { (older as HTMLButtonElement).disabled = true; pages++; await load(); (older as HTMLButtonElement).disabled = false; };
async function load() {
  const n = ++asked, mine = g; busy = true; last = Date.now(); const a = await read(); if (n !== asked || mine !== g) return; busy = false;
  if (!a) { if (one.id && !list.videoOf(`projects/${one.id}`)) { only("", ""); return; } if (!A) line(g.box, "The app does not answer"); return; }
  A = a; if (!one.id && !stops) videos.clear(); for (const x of [...a.problems, ...a.items]) if (x.video && !videos.has(x.video)) videos.set(x.video, x.title); const ids = new Set([...a.problems, ...a.items].map(x => x.id)); for (const k of rows.keys()) if (!ids.has(k)) rows.delete(k); draw(); if (again) { again = false; soon(); }
}
function soon() { if (busy) { again = true; return; } if (timer) return; timer = window.setTimeout(() => { timer = 0; if (g.box.isConnected) void load(); }, Math.max(150, last + EVERY - Date.now())); }
export async function open(given: Given) { g = given; A = null; pages = 1; rows = new Map(); heads.clear(); again = false; style(); bar(); await load(); }
export function news(o: any) { if (["list", "flow", "flow_skill", "desk", "making"].includes(o.type)) soon(); }
