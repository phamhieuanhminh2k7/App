// The place Notifications: everything that waits for the user across all videos, answered here. The list at the left, the open one in full at the right.
// The only route is desk/notifications (engine/DESK ROUTES.md): the phone's own inbox, so the words and the order of a block are the phone's (phone/h/app.js).
import type { Given } from "./place.js";
import { line } from "./place.js";
import { make } from "./menu.js";
import * as list from "./list.js";
type Item = { id: string; video: string; agent: string; kind: string; title: string; text: string; at: string; open: boolean; cost?: string; body?: string; choices?: string[]; guess?: string; answer?: string; aside?: boolean; counts?: boolean; file?: boolean };
type Data = { items: Item[]; videos: Record<string, { title: string; project: string; name: string; state: string }>; agents: Record<string, string> };
let g: Given, D: Data | null = null, everything = false, shown = "", sending = "", changing = "", soon = 0, drawnList = "", drawnItem = "", left: HTMLElement, right: HTMLElement;
/** answered while the app is open: they stay in sight under what waits, with what was chosen */
const settled = new Set<string>(), drafts = new Map<string, string>();
export const title = () => "Notifications";

const CSS = `#placebody:has(> .inbox) { padding: 0; overflow: hidden; } .inbox { height: 100%; display: grid; grid-template-columns: clamp(230px, 31%, 400px) minmax(0, 1fr); } .inbox:has(> .none) { display: block; padding: 10px; }
.inbox .il { overflow-y: auto; padding: 6px; border-right: 1px solid var(--line); scrollbar-width: thin; scrollbar-color: var(--line2) transparent; } .inbox .il .none { margin: 6px 8px; } .inbox .part { padding: 12px 8px 4px; font-size: 12px; color: var(--faint); }
.inbox .it { display: grid; grid-template-columns: 8px minmax(0, 1fr) auto; gap: 2px 9px; align-items: center; width: 100%; padding: 8px 9px; margin-bottom: 1px; border-color: transparent; border-radius: 6px; background: none; text-align: left; } .inbox .it:hover { background: var(--card); } .inbox .it.on { background: var(--lift); color: var(--text); } .inbox .it:focus-visible { outline-offset: -2px; }
.inbox .it small { font-size: 12px; color: var(--soft); } .inbox .it time, .inbox .ih time { font-size: 12px; color: var(--faint); font-variant-numeric: tabular-nums; white-space: nowrap; } .inbox .it time, .inbox .it em { justify-self: end; } .inbox .it b { grid-column: 2 / 4; font-weight: 600; } .inbox .it.quiet { padding: 5px 9px; } .inbox .it.quiet b { grid-column: 2; font-weight: 400; color: var(--soft); } .inbox .it.quiet small { color: var(--faint); } .inbox .it em { font-style: normal; font-size: 12px; color: var(--soft); max-width: 130px; }
.inbox .ir { min-height: 0; padding: 18px 24px; overflow-y: auto; display: flex; flex-direction: column; align-items: flex-start; scrollbar-width: thin; scrollbar-color: var(--line2) transparent; } .inbox .ir > * { width: 100%; max-width: 780px; flex: none; }
.inbox .ih { display: flex; align-items: center; gap: 8px; color: var(--soft); } .inbox .ih button { margin-left: auto; padding: 2px 8px; font-size: 12.5px; } .inbox h2 { margin: 8px 0 6px; font-size: 19px; font-weight: 650; line-height: 1.3; overflow-wrap: anywhere; } .inbox .says { color: var(--soft); font-size: 13.5px; line-height: 1.5; white-space: pre-wrap; overflow-wrap: anywhere; margin-bottom: 12px; }
.inbox .ir > .text { flex: 0 1 auto; min-height: 150px; overflow-y: auto; margin-bottom: 12px; padding: 12px 16px; background: var(--back); border: 1px solid var(--line); border-radius: 8px; font-size: 14px; line-height: 1.55; user-select: text; scrollbar-width: thin; scrollbar-color: var(--line2) transparent; } .inbox .text div { min-height: 11px; white-space: pre-wrap; overflow-wrap: anywhere; } .inbox .text .h { font-weight: 600; margin-top: 10px; } .inbox .text .h:first-child { margin-top: 0; } .inbox .text .b { padding-left: 14px; text-indent: -10px; } .inbox .text .b::before { content: "·"; display: inline-block; width: 10px; text-indent: 0; color: var(--faint); }
.inbox .price { color: var(--soft); margin-bottom: 12px; overflow-wrap: anywhere; } .inbox .answers { display: flex; flex-direction: column; gap: 6px; } .inbox .answers.two { flex-direction: row; } .inbox .answers button { display: flex; align-items: center; gap: 10px; min-height: 36px; padding: 6px 13px; text-align: left; overflow-wrap: anywhere; } .inbox .answers.two button { min-width: 130px; } .inbox .answers button span { flex: 1; min-width: 0; } .inbox .answers small { font-size: 12px; white-space: nowrap; }
.inbox kbd { font: inherit; font-size: 11px; font-weight: 400; padding: 0 5px; border: 1px solid currentColor; border-radius: 4px; opacity: .75; white-space: nowrap; } .inbox .words { display: flex; align-items: flex-end; gap: 6px; margin-top: 10px; } .inbox .words textarea { flex: 1; min-width: 0; height: 58px; resize: vertical; padding: 7px 10px; background: var(--back); border: 1px solid var(--line2); border-radius: 8px; font-size: 13.5px; } .inbox .words button { display: flex; align-items: center; gap: 10px; min-height: 36px; }
.inbox .chosen { display: flex; align-items: center; gap: 9px; color: var(--text); } .inbox .chosen svg { color: var(--good); }`;

// ---------- the same readings as on the phone ----------
/** can: it can still be answered; waits: it counts as waiting, as the server says with its one rule (engine/standing.py) */
const can = (i: Item) => i.open && i.kind !== "told", waits = (i: Item) => !!i.counts;
const made = (i: Item) => i.title.replace(/( v\d+)? wait(s|ed) for your approval$/, ""), low = (s: string) => s.charAt(0).toLowerCase() + s.slice(1);
const short = (i: Item) => i.kind === "approve" && !i.open ? made(i) : i.kind === "approve" && made(i) !== i.title ? `Approve ${low(made(i)).replace(/^the /, / v\d+ waits/.test(i.title) ? "the new " : "the ")}?` : i.title;
const said = (i: Item) => i.open && i.aside ? "Not yet" : i.answer && i.answer !== "Seen" ? i.answer : "";
const more = (i: Item) => { const t = String(i.text || "").trim(); const u = t.startsWith(i.title) ? t.slice(i.title.length).trim() : t; return u.charAt(0).toUpperCase() + u.slice(1); };
const ago = (t: string) => { const m = Math.max(0, Math.round((Date.now() - +new Date(t)) / 60000)); return m < 1 ? "now" : m < 60 ? `${m} min` : m < 1440 ? `${Math.floor(m / 60)} h` : `${Math.floor(m / 1440)} d`; };
const film = (i: Item) => D?.videos[i.video]?.title ?? "", who = (i: Item) => D?.agents[`${i.video}/${i.agent}`] || "Video", time = (i: Item) => { const t = make("time", "", ago(i.at)); t.title = new Date(i.at).toLocaleString("en-GB", { dateStyle: "medium", timeStyle: "short" }); return t; };

/** what the list has now, in its order: what waits, what was put off, what is settled */
function parts() {
  const L = [...D!.items].sort((a, b) => +new Date(b.at) - +new Date(a.at)), up = L.filter(waits), later = L.filter(i => can(i) && i.aside);
  return { up, later, down: L.filter(i => !can(i) && (everything || settled.has(i.id) || i.id === shown)) };
}
const order = () => { const p = parts(); return [...p.up, ...p.later, ...p.down]; }, now = () => D?.items.find(i => i.id === shown);

function draw() {
  if (!D) return; const p = parts(), L = order(); if (!now()) shown = p.up[0]?.id ?? L[0]?.id ?? "";
  if (!L.length) { drawnList = drawnItem = ""; line(g.box, "Nothing waits"); return; }
  if (left.parentNode !== g.box) g.box.replaceChildren(left, right);
  const row = (i: Item) => {
    const w = waits(i), b = make("button", `it${w ? "" : " quiet"}${i.id === shown ? " on" : ""}`), of = make("small", "cut", `${who(i)} · ${film(i)}`), t = make("b", "cut", short(i)); b.dataset.id = i.id; if (i.id === shown) b.setAttribute("aria-current", "true"); of.title = of.textContent!; t.title = short(i);
    b.append(make("span", `state ${w ? "waits" : can(i) ? "stopped" : "none"}`), of, time(i), make("span"), t); if (!w) b.append(make("em", "cut", can(i) ? "" : said(i))); else b.children[3].remove(), t.style.gridColumn = "2 / 4"; b.onclick = () => show(i.id); return b;
  };
  // drawn again only when something on it is different: the focus, the scrolling and a click that has begun stay
  const says = JSON.stringify([shown, everything, L.map(i => [i.id, short(i), said(i), waits(i), ago(i.at), who(i), film(i)])]);
  if (says !== drawnList) {
    drawnList = says; const on = left.contains(document.activeElement) ? (document.activeElement as HTMLElement).dataset.id : "", top = left.scrollTop;
    left.replaceChildren(...(p.up.length ? [] : [make("p", "none", "Nothing waits")]), ...p.up.map(row), ...(p.later.length ? [make("div", "part", "Not yet")] : []), ...p.later.map(row), ...(p.down.length ? [make("div", "part", "Earlier")] : []), ...p.down.map(row)); left.scrollTop = top; if (on) at(on)?.focus({ preventScroll: true });
  }
  item();
}
const at = (id: string) => [...left.querySelectorAll<HTMLElement>(".it")].find(b => b.dataset.id === id);
function show(id: string) { if (id !== changing) changing = ""; shown = id; draw(); right.scrollTop = 0; at(id)?.scrollIntoView({ block: "nearest" }); }

/** the open one: who, which video, the title, the agent's words, the text, what a wrong yes costs, the answers */
function item() {
  const i = now(); if (!i) { right.replaceChildren(); drawnItem = ""; return; } const says = JSON.stringify([i, who(i), film(i), sending, changing]); if (says === drawnItem) return;
  const same = right.dataset.id === i.id, top = same ? right.querySelector(".text")?.scrollTop ?? 0 : 0, f0 = right.querySelector("textarea"), wrote = same && !!f0 && document.activeElement === f0 ? [f0.selectionStart, f0.selectionEnd] : null; drawnItem = says; right.dataset.id = i.id;
  const head = make("div", "ih"), go = make("button", "quiet", "Open the video"), v = D!.videos[i.video], words = more(i), P: HTMLElement[] = [head, make("h2", "", short(i))]; go.onclick = () => list.go("video", v.name); head.append(make("span", "cut", `${who(i)} · ${film(i)}`), time(i)); if (v) head.append(go);
  if (words) P.push(make("div", "says", words));
  if (i.body) {
    const t = make("div", "text"); t.tabIndex = 0; t.setAttribute("role", "region"); t.setAttribute("aria-label", made(i));
    t.append(...i.body.trim().split("\n").map(l => { const h = /^(#+)\s+(.*)/.exec(l), b = /^\s*[-*]\s+(.*)/.exec(l); return make("div", h ? "h" : b ? "b" : "", (h ? h[2] : b ? b[1] : l).replace(/\*\*/g, "")); })); P.push(t);
  }
  if (can(i) && i.cost) P.push(make("div", "price", i.cost));
  if (can(i)) P.push(...answers(i)); else if (said(i)) { const c = make("div", "chosen"); c.innerHTML = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3.300 8.500l3 3 6.400-7"/></svg>'; c.append(make("span", "", said(i))); P.push(c); }
  right.replaceChildren(...P); const t = right.querySelector(".text"); if (t) t.scrollTop = top; const f = right.querySelector("textarea"); if (f && wrote) { f.focus(); f.setSelectionRange(wrote[0], wrote[1]); } keys();
}
function answers(i: Item): HTMLElement[] {
  const box = make("div", "answers"), C = i.choices ?? [], button = (text: string, main: boolean, f: () => void, about = "") => { const b = make("button", main ? "main" : "") as HTMLButtonElement; b.append(make("span", "", text)); if (about) b.append(make("small", "", about)); b.disabled = !!sending; b.onclick = f; return b; };
  if (i.kind === "approve") { box.classList.add("two"); box.append(button("Approve", changing !== i.id, () => void send(i, "approve"))); if (changing !== i.id) { if (!i.aside) box.append(button("Not yet", false, () => { changing = i.id; item(); right.querySelector("textarea")?.focus(); })); return [box]; }
    const w = make("div", "words"), f = make("textarea") as HTMLTextAreaElement, later = make("div", "answers"); f.placeholder = `Write to ${who(i)}`; f.setAttribute("aria-label", "What should change?"); f.value = drafts.get(i.id) ?? ""; f.disabled = !!sending; f.oninput = () => { drafts.set(i.id, f.value); keys(); };
    w.append(f, button("Send", false, () => { if (f.value.trim()) void send(i, "not_yet", { text: f.value.trim() }); })); later.style.marginTop = "6px"; later.append(button("Not yet, without a note", false, () => void send(i, "not_yet"))); return [box, w, later]; }
  if (i.file) { const v = D!.videos[i.video]; box.append(button("Open the video", true, () => { if (v) list.go("video", v.name); }), ...C.map(c => button(c, false, () => void send(i, "answer", { choice: c })))); return [box]; }
  if (C.length === 2 && C.join("").length < 26) box.classList.add("two");
  box.append(...C.map((c, n) => button(c, c === i.guess || !i.guess && !n && i.kind === "permission", () => void send(i, "answer", { choice: c }), c === i.guess ? "its guess" : ""))); if (i.kind !== "question" && i.kind !== "give") return [box];
  const w = make("div", "words"), f = make("textarea") as HTMLTextAreaElement, b = button("Send", false, () => { if (f.value.trim()) void send(i, "answer", { text: f.value.trim() }); }); f.placeholder = i.kind === "give" ? "Write it" : C.length ? "Another answer" : "Answer"; f.setAttribute("aria-label", f.placeholder); f.value = drafts.get(i.id) ?? ""; f.disabled = !!sending; f.oninput = () => { drafts.set(i.id, f.value); keys(); }; w.append(f, b);
  return i.kind === "give" ? [w, ...(C.length ? [box] : [])].map((e, n) => { if (n) e.style.marginTop = "6px"; return e; }) : C.length ? [box, w] : [w];
}
/** the answer that Ctrl Enter gives: his own words when he wrote some, else the main one. Its key stands on it */
function main() { const f = right.querySelector<HTMLTextAreaElement>(".words textarea"); return f?.value.trim() ? right.querySelector<HTMLButtonElement>(".words button") : right.querySelector<HTMLButtonElement>(".answers .main"); }
function keys() { right.querySelectorAll("kbd").forEach(k => k.remove()); const s = right.querySelector<HTMLButtonElement>(".words button"), f = right.querySelector("textarea"); if (s) { s.disabled = !!sending || !f!.value.trim(); s.classList.toggle("main", !s.disabled && !right.querySelector(".answers .main")); } main()?.append(make("kbd", "", "Ctrl Enter")); }

async function send(i: Item, what: "approve" | "answer" | "not_yet", more: { choice?: string; text?: string } = {}) {
  if (sending) return; sending = i.id; item(); const mine = g, a = await g.post("desk/notifications", { id: i.id, do: what, ...more }); sending = "";
  if (a) { drafts.delete(i.id); settled.add(i.id); changing = ""; } if (g !== mine) return;
  const L = parts().up, n = L.findIndex(x => x.id === i.id), next = [...L.slice(n + 1), ...L.slice(0, Math.max(0, n))], moved = shown !== i.id;
  await load(); if (g !== mine) return; drawnItem = ""; if (a && !moved && shown === i.id) { const up = parts().up.filter(x => x.id !== i.id); show((next.find(x => up.some(u => u.id === x.id)) ?? up[0] ?? i).id); } else draw();
  const f = document.activeElement; if (f === document.body || a && !moved && left.contains(f)) at(shown)?.focus({ preventScroll: true });
}

let asked = 0, had = 0;
async function load() { const mine = g, n = ++asked, a = await g.get("desk/notifications"); if (g !== mine || n < had) return; if (a?.items) { had = n; D = a; draw(); } else if (!D) line(g.box, "The app does not answer"); }
function filter() {
  const f = make("div", "levels"); f.setAttribute("role", "group"); f.style.cssText = "margin:0;width:150px"; for (const [t, v] of [["Waiting", false], ["All", true]] as [string, boolean][]) { const b = make("button", v === everything ? "on" : "", t); b.setAttribute("aria-pressed", String(v === everything)); b.onclick = () => { everything = v; const i = now(); if (!v && i && !can(i) && !settled.has(i.id)) shown = ""; filter(); draw(); }; f.append(b); } const was = g.tools.contains(document.activeElement); g.tools.replaceChildren(f); if (was) f.querySelector<HTMLElement>(".on")!.focus();
}
function pressed(e: KeyboardEvent) {
  const t = e.target as HTMLElement; if (!g.box.contains(t) && t !== document.body || document.querySelector("dialog[open], .menu") || e.isComposing) return;
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
    e.preventDefault(); if (e.repeat) return; const on = left.contains(t) ? t.closest<HTMLElement>(".it")?.dataset.id : ""; if (on && on !== shown) show(on); else main()?.click();      // never an answer to one that is not the one in sight
  } else if ((e.key === "ArrowDown" || e.key === "ArrowUp") && !e.ctrlKey && !e.altKey && !e.shiftKey && !t.closest("textarea, .text")) {
    const L = [...left.querySelectorAll<HTMLElement>(".it")]; if (!L.length || !left.isConnected) return; e.preventDefault(); const n = L.indexOf(t), from = n < 0 ? L.findIndex(b => b.dataset.id === shown) : n; L[Math.max(0, Math.min(L.length - 1, from + (e.key === "ArrowDown" ? 1 : -1)))].focus();
  }
}
export async function open(given: Given) {
  if (!document.getElementById("inboxstyle")) { const s = make("style"); s.id = "inboxstyle"; s.textContent = CSS; document.head.append(s); }
  g = given; g.box.className = "inbox"; left = make("div", "il"); right = make("div", "ir"); drawnList = drawnItem = shown = ""; sending = changing = ""; D = null; clearTimeout(soon); soon = 0; filter();
  const keysOf = (e: KeyboardEvent) => { if (g !== given || !given.box.isConnected) removeEventListener("keydown", keysOf); else pressed(e); }; addEventListener("keydown", keysOf);
  const clock = window.setInterval(() => { if (g !== given || !given.box.isConnected) clearInterval(clock); else void load(); }, 30000);
  await load(); if (g === given && (document.activeElement === document.body || document.activeElement?.id === "tonotifications")) at(shown)?.focus({ preventScroll: true });
}
// asked again twice a minute as well: the times grow old, and a "Not yet" on the phone is told to nobody
/** the engine says that something moved: asked again, at most twice a second, also while it never rests */
export function news(o: any) { if (!["list", "flow", "desk", "flow_skill"].includes(o.type) || soon) return; soon = window.setTimeout(() => { soon = 0; if (g.box.isConnected) void load(); }, 500); }
