// The page of a skill: its workflow is built here. Boxes are dragged, linked, added and deleted; what is chosen is edited below the drawing;
// beside it the chat with one agent. Every change is an op sent to the server, which gives back the skill as it is then.
import { make, menu, choice, question } from "./menu.js";
import { write } from "./chat.js";
import { Graph, insideOf, stackOf, stacksOf, stackRows, CARD, PILL, TALL, KINDS, MODELS, kindName, modelName, resOf, agentOf, makerOf, givesOf, readsOf, sample, legend } from "./graph.js";
import type { Skill, Agent, Res, Step, Wire, Rule, Kind, Off, Numbers } from "./graph.js";
import * as list from "./list.js";
import * as saving from "./saving.js";
import { credits } from "./credits.js";

type Post = (what: string, body: object) => Promise<any | null>;
/** changes that are on their way, in their order. redraw: the editor is drawn again from the answer; then: what happens once it is there; to: the new name, when it is a rename */
type Change = { name: string; branch: string; ops: any[]; redraw: boolean; then?: () => void; to?: string };
type Said = { who: string; text: string };
type Paper = { id: string; name: string; text: string };
type Proposal = { id: string; at: string; branch: string; about: string; kind: string; text: string; videos: { name: string; title: string }[]; change: { what: string; was: string; now: string }[]; can: { yes: boolean; try: boolean }; state: "new" | "yes" | "no" | "back"; trial: null | { state: "working" | "done" | "failed"; video: string; agent: string; credits: { before: number; after: number }; error: string; before: Paper[]; after: Paper[] } };
type Project = { name: string; proposals: Proposal[]; history: { at: string | number; did: string }[]; learner: { state: "rests" | "works"; credits: number } };
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
let post: Post, S: Skill | null = null, G: Graph, name = "", link: { kind: string; from: string } | null = null, legendBox: HTMLElement | null = null, chain: Promise<unknown> = Promise.resolve(), queue: Change[] = [], refused = false, talkAt = "", round = 0, tools: { id: string; about: string }[] = [], learner = false, P: Project | null = null;
export const shown = () => name;

// ---------- opening, and what the server says ----------
const branchKept = () => { try { return JSON.parse(sessionStorage.getItem("branches") || "{}"); } catch { return {}; } };
export async function open(n: string, branch?: string) {
  const other = n !== name || (branch && branch !== S?.branch); name = n; const b = branch ?? branchKept()[n] ?? "main", mine = ++round; if (other) { S = null; G.sel = ""; G.wire = null; learner = list.wish.learner === n; P = null; stopLink(); G.set(null); edit(); } else if (list.wish.learner === n) learner = true; list.wish.learner = "";
  let s: Skill; try {
    let r = await fetch(`/flow/skill?name=${encodeURIComponent(n)}&branch=${encodeURIComponent(b)}`); if (!r.ok && b !== "main") r = await fetch(`/flow/skill?name=${encodeURIComponent(n)}&branch=main`); if (mine !== round) return;
    if (!r.ok) { say((await r.text()) || "This project cannot be read"); return; } s = (await r.json()).skill; if (mine !== round) return;
  } catch { if (mine === round) say("The app does not answer"); return; }
  take(s, true); if (saving.lost()) queue.forEach(shownHere); sessionStorage.setItem("branches", JSON.stringify({ ...branchKept(), [n]: S!.branch })); if (other) G.home(); talkAt = ""; void talk(); void project();
  void fetch(`/flow/tools?name=${encodeURIComponent(n)}`).then(r => r.ok ? r.json() : null).then(a => { if (mine === round) tools = a?.tools ?? []; }).catch(() => {});      // the app's and the project's own
}
/** what the learner of this project proposes, and what was done with it */
async function project() { const n = name; let p: Project | null = null; try { const r = await fetch(`/flow/project?name=${encodeURIComponent(n)}`); if (r.ok) p = (await r.json()).project; } catch { /* the button stays without a count */ } if (n !== name) return; const same = JSON.stringify(p) === JSON.stringify(P); P = p; badge(); if (learner && !same) edit(); }
function badge() { const b = el("learner"), n = (P?.proposals ?? []).filter(x => x.state === "new").length; b.classList.toggle("sel", learner); b.classList.toggle("works", P?.learner.state === "works"); b.querySelector("small")!.textContent = n ? String(n) : ""; b.title = P?.learner.state === "works" ? "working" : ""; }
function learn() { learner = true; stopLink(); G.sel = ""; G.wire = null; say(""); G.paint(); edit(); buttons(); badge(); void talk(); }
function take(s: Skill, redraw: boolean) {
  S = s; G.set(s); const h = el<HTMLInputElement>("sname"); if (document.activeElement !== h) h.value = s.name; el("branch").querySelector("span")!.textContent = s.branch; el("up").hidden = s.branch === "main"; el("trustb").onclick = async () => { if (await list.trust(name)) { say(""); await open(name); } }; buttons(); if (redraw) edit(); el("trustb").hidden = !s.outside; if (s.outside) say("Not trusted yet: it does not run"); else if (s.trusted === false) say("Changed outside the app: it does not run");
}
/** sends changes, one after the other. redraw: the editor is drawn again from the answer (not while something is being typed) */
function ops(L: object[], redraw = true, then?: () => void) { if (S) save({ name: S.name, branch: S.branch, ops: structuredClone(L), redraw, then }); }
const here = (c: Change) => !!S && S.name === c.name && S.branch === c.branch, typing = () => { const t = document.activeElement as HTMLElement | null; return !!t && el("edit").contains(t) && (/INPUT|TEXTAREA/.test(t.tagName) || t.isContentEditable); };
function save(c: Change) {
  queue.push(c); if (saving.lost()) shownHere(c);
  chain = chain.then(async () => {
    const a = await saving.deliver({ name: c.name, branch: c.branch, ops: c.ops }), late = saving.lost(), mine = here(c); queue.shift();      // the first in the line is this one
    if (!a.ok) refused = true; else if (c.to) { const was = c.name; for (const x of queue) if (x.name === was) x.name = a.skill.name; if (mine) S!.name = a.skill.name; renamed(was, a.skill.name, mine); }
    if (!queue.length) { saving.done(!refused); refused = false; }
    if (!mine) return; if (!a.ok) { if (c.to) el<HTMLInputElement>("sname").value = c.name; await open(name, c.branch); say(a.why ?? "Not changed"); return; }
    if (!queue.length) take(a.skill, c.redraw && !(late && typing())); if (!queue.length || late) after(c);
  }).catch(e => { console.error(e); });
}
function after(c: Change) { const f = c.then; c.then = undefined; f?.(); }
/** while the app does not answer, a change is seen at once and the next one builds on it */
function shownHere(c: Change) { if (!here(c)) return; for (const o of c.ops) inPlace(S!, structuredClone(o)); G.set(S); if (c.redraw && !typing()) edit(); buttons(); after(c); }
function inPlace(s: Skill, o: any) {
  const none = { off_after: null, off: null, quiet: 0 }, a = agentOf(s, o.id), r = resOf(s, o.id);
  if (o.op === "agent.add") { if (!agentOf(s, o.agent.id)) s.agents.push({ model: "opus", ...none, ...o.agent }); } else if (o.op === "resource.add") { if (!resOf(s, o.resource.id)) s.resources.push({ asked_by: null, ...none, ...o.resource }); }
  else if (o.op === "agent.delete") { s.agents = s.agents.filter(x => x !== a); s.back = s.back.filter(b => b.from !== o.id && b.to !== o.id); }
  else if (o.op === "resource.delete") { const cut = (L: string[]) => L.filter(x => x !== o.id); s.resources = s.resources.filter(x => x !== r); for (const x of s.resources) if (x.asked_by === o.id) x.asked_by = null; for (const x of s.agents) { x.reads = cut(x.reads); x.always = cut(x.always); x.waits = cut(x.waits ?? []); for (const k of x.steps) { k.reads = cut(k.reads); k.gives = cut(k.gives); if (k.after === o.id) k.after = null; } } }
  else if (o.op === "agent.set" && a) { const { back, ...set } = o.set; Object.assign(a, set); if (back) s.back = [...s.back.filter(b => b.from !== a.id), ...back.map((to: string) => ({ from: a.id, to }))]; } else if (o.op === "resource.set" && r) Object.assign(r, o.set);
  else if (o.op === "move") Object.assign(a ?? r ?? {}, { x: o.x, y: o.y }); else if (o.op === "rule.set" && a?.rules[o.index]) Object.assign(a.rules[o.index], o.set); else if (o.op === "rule.delete" && a) a.rules.splice(o.index, 1); else if (o.op === "numbers") Object.assign(s.numbers, o.set);
}
/** the project has its new name */
function renamed(was: string, to: string, mine: boolean) {
  if (name === was) name = to; if (mine) { talkAt = ""; void talk(); if (!el("skillpage").hidden) { history.replaceState(null, "", `#skill/${encodeURIComponent(to)}`); dispatchEvent(new HashChangeEvent("hashchange")); } } void list.load();
}
let soon = 0;
/** the skill was changed somewhere else too (a chat, another window) */
export function news(n: string) { if (n !== name) return; void project(); clearTimeout(soon); soon = window.setTimeout(async () => { if (queue.length || !S) return; const r = await fetch(`/flow/skill?name=${encodeURIComponent(name)}&branch=${encodeURIComponent(S.branch)}`).catch(() => null); if (!r?.ok || queue.length || !S) return; const s = (await r.json()).skill; if (JSON.stringify(s) !== JSON.stringify(S)) take(s, !el("edit").contains(document.activeElement)); }, 250); }
const say = (t: string) => { const s = el("sstatus"); s.textContent = t; };

// ---------- changing the workflow ----------
const chosen = () => S && G.sel ? agentOf(S, G.sel) : undefined, chosenRes = () => S && G.sel ? resOf(S, G.sel) : undefined;
const steps = (a: Agent) => structuredClone(a.steps) as Step[], fresh = (base: string, L: { name: string }[]) => { let n = base, i = 2; while (L.some(x => x.name === n)) n = `${base} ${i++}`; return n; }, newId = (c: string) => `${c}${Date.now().toString(36)}${Math.floor(Math.random() * 36).toString(36)}`;
function choose(id: string) { learner = false; badge(); G.sel = id; G.wire = null; say(""); G.paint(); edit(); buttons(); void talk(); if (id) G.show(id); }
function buttons() {
  el("stackb").hidden = !S || !stacksOf(S).length;
  const r = chosenRes(), g = el<HTMLButtonElement>("gateb"); g.disabled = !r; g.classList.toggle("on", !!r?.gate); el<HTMLButtonElement>("del").disabled = !chosen() && !chosenRes() && !G.wire; el("linkb").classList.toggle("on", !!link);
}
function stopLink() { link = null; G.linking = false; G.linkFrom = ""; }
/** the ops that make a line, or why it cannot be */
function connect(from: string, to: string, kind: string): object[] | string {
  const s = S!, a = agentOf(s, from), b = agentOf(s, to), r = resOf(s, from), q = resOf(s, to); if (from === to) return "Not to itself";
  if (kind === "back") { const m = a ?? makerOf(s, from); if (!m) return "The source is a reviewer or what it gives"; if (!b || b === m) return "The target is another agent"; return [{ op: "agent.set", id: m.id, set: { back: [...new Set([...s.back.filter(x => x.from === m.id).map(x => x.to), b.id])], finds: m.finds ?? "send_back" } }]; }
  if (a && b) return "An agent links to a resource, not to an agent";
  if (a && q) { if (kind) return `"${kindName(kind)}" starts at a resource`; const m = makerOf(s, q.id); if (m) return `${q.name} is already made by ${m.name}`; return makes(a, q.id); }
  if (kind === "give") { if (!q || !r) return "From a resource to the resource you give"; const m = makerOf(s, q.id); if (m) return `${q.name} is made by ${m.name}`; return [{ op: "resource.set", id: q.id, set: { type: "variable", asked_by: r.id } }]; }
  if (!r || !b) return "The target is an agent"; const w = (b.waits ?? []).filter(x => x !== r.id);
  const all = b.steps.length > 0 && b.steps.every(k => k.reads.length);      // no step uses the agent's reads: the line goes to its first step
  return [{ op: "agent.set", id: b.id, set: { ...(all && !readsOf(b).includes(r.id) ? { steps: steps(b).map((k, i) => i ? k : { ...k, reads: [...k.reads, r.id] }) } : { reads: b.reads.includes(r.id) || readsOf(b).includes(r.id) ? b.reads : [...b.reads, r.id] }), waits: kind === "wait" ? [...w, r.id] : w, ...(kind === "crew" && b.kind !== "crew" ? { kind: "crew", model: b.model ?? "sonnet", crew: b.crew ?? { rule: "", size: "" } } : {}) } }];
}
function makes(a: Agent, id: string): object[] { const L = steps(a); if (!L.length) L.push({ works: ["new work"], gives: [], after: null, reads: [] }); ([...L].reverse().find(k => k.after !== id && !k.reads.includes(id)) ?? L[0]).gives.push(id); return [{ op: "resource.set", id, set: { type: "made", asked_by: null } }, { op: "agent.set", id: a.id, set: { steps: L } }]; }
const unmake = (id: string): object[] => { const m = makerOf(S!, id); return m ? [{ op: "agent.set", id: m.id, set: { steps: steps(m).map(k => ({ ...k, gives: k.gives.filter(g => g !== id) })) } }] : []; };
/** what is set on an agent when a line from this resource goes: out of its reads and out of the reads of its steps */
const without = (a: Agent, id: string) => ({ reads: a.reads.filter(x => x !== id), waits: (a.waits ?? []).filter(x => x !== id), ...(a.steps.some(k => k.reads.includes(id)) ? { steps: joined(steps(a).map(k => ({ ...k, reads: k.reads.filter(x => x !== id) }))) } : {}) });
/** steps that start at once after the first belong to the one before; one with its own reads or an approval before it stands alone */
const joined = (L: Step[]) => { const out: Step[] = []; for (const k of L) { const p = out[out.length - 1]; if (p && !k.after && !k.reads.length && !p.reads.length) { p.works.push(...k.works); p.gives.push(...k.gives); } else out.push({ ...k, after: out.length ? k.after : null }); } return out; };
function remove() {
  if (!S) return; const w = G.wire;
  if (w) {
    const a = agentOf(S, w.to), m = agentOf(S, w.from); G.wire = null;
    if (w.kind === "back" && m) ops([{ op: "agent.set", id: m.id, set: { back: S.back.filter(b => b.from === m.id && b.to !== w.to).map(b => b.to) } }]); else if (w.kind === "give") ops([{ op: "resource.set", id: w.to, set: { asked_by: null } }]);
    else if (a) ops([{ op: "agent.set", id: a.id, set: without(a, w.from) }]); else ops(unmake(w.to));
  } else if (chosen()) ops([{ op: "agent.delete", id: G.sel }]); else if (chosenRes()) ops([{ op: "resource.delete", id: G.sel }]); else return;
  choose("");
}
function press(id: string, wire: Wire | null) {      // a click on the drawing, without a drag
  if (!S) return;
  if (link) {
    if (!id) { stopLink(); say(""); G.paint(); buttons(); return; } const n = (agentOf(S, id) ?? resOf(S, id))!.name;
    if (!link.from) { link.from = G.linkFrom = id; say(`${kindName(link.kind)}: ${n} > click the target`); G.paint(); return; }
    const L = connect(link.from, id, link.kind); if (typeof L === "string") { say(L); link.from = G.linkFrom = ""; G.paint(); return; } stopLink(); ops(L); choose(id); return;
  }
  if (wire) { const n = (x: string) => (agentOf(S!, x) ?? resOf(S!, x))?.name ?? ""; choose(""); G.wire = wire; G.paint(); buttons(); say(`${n(wire.from)} > ${n(wire.to)}: ${kindName(wire.kind)}`); return; }
  choose(id);
}
const focusName = () => el<HTMLInputElement>("ename")?.select();

// ---------- the editor ----------
const tag = (id: string, x?: () => void) => { const r = resOf(S!, id), t = make("span", `tag ${r?.type ?? ""}`, r?.name ?? id); t.onclick = () => choose(id); if (x) t.append(cross(x)); return t; };
function cross(f: () => void) { const x = make("button", "x", "×"); x.title = "Remove"; x.setAttribute("aria-label", "Remove"); x.onclick = e => { e.stopPropagation(); f(); }; return x; }
function pick(L: [string, string][], now: string, f: (v: string) => void, cls = "", label = "") { const s = document.createElement("select"); s.className = cls; if (label) s.setAttribute("aria-label", label); for (const [v, t] of L) { const o = document.createElement("option"); o.value = v; o.textContent = t; o.selected = v === now; s.append(o); } s.onchange = () => f(s.value); return s; }
/** a field that is typed in: seen at once in the drawing, sent when the typing rests */
function typed<T extends HTMLElement>(e: T, live: () => void, send: () => void): T { let t = 0; const go = () => { if (!t) return; clearTimeout(t); t = 0; if (S) { live(); send(); } }; e.oninput = () => { live(); clearTimeout(t); t = window.setTimeout(go, 900); }; e.addEventListener("change", go); e.addEventListener("blur", go); return e; }
function field(value: string, live: (v: string) => void, send: () => void, id = "", rows = 0) { const i = document.createElement(rows ? "textarea" : "input") as HTMLInputElement; i.value = value; if (id) i.id = id; if (rows) (i as any).rows = rows; i.spellcheck = false; return typed(i, () => live(i.value), send); }
function kv(...L: ([string, ...(Node | string)[]] | null)[]) { const d = make("div", "kv"); for (const x of L) { if (!x) continue; const [k, ...v] = x, c = make("div"); c.append(...v); d.append(make("div", "", k), c); } return d; }
const group = (t: string, ...b: HTMLElement[]) => { const g = make("div", "grp", t); if (b.length) { const s = make("span", "bs"); s.append(...b); g.append(s); } return g; };
const button = (t: string, f: () => void, cls = "", id = "") => { const b = make("button", cls, t); if (id) b.id = id; b.onclick = f; return b; };

/** the number of videos in a row after which a thing switches itself off, and whether it is off */
function counter(x: { off_after: number | null; off: Off; quiet: number }, send: (n: number | null) => void, label: string) {
  const d = make("div", "count"), i = numeral(x.off_after, send, label, "never"); i.title = "Switches off after this many videos in a row without need"; d.append(i, x.off ? make("span", "offs", `off since ${x.off.since}${x.off.at ? ` · ${dayOf(x.off.at)}` : ""}`) : make("span", "faint", x.off_after ? `videos not needed · ${x.quiet} so far` : "videos not needed")); return d;
}
function numeral(value: number | null, send: (n: number | null) => void, label: string, none = "", part = false) { const i = document.createElement("input"); i.type = "number"; i.min = part ? "0" : "1"; i.step = part ? "any" : "1"; i.className = "num"; i.value = value === null ? "" : String(value); i.placeholder = none; i.setAttribute("aria-label", label); i.onchange = () => { const n = i.value.trim() ? Number(i.value) : null; if (n !== null && !(n > 0)) { i.value = value === null ? "" : String(value); return; } if (n === null && !none) { i.value = String(value); return; } send(n); }; i.onkeydown = e => { if (e.key === "Enter") i.blur(); }; return i; }

function edit() {
  const E = el("edit"), old = [...E.querySelectorAll<HTMLElement>(".cols > div")].map(d => d.scrollTop), was = E.dataset.of, a = chosen(), r = chosenRes(); E.dataset.of = learner ? "_learner" : G.sel; E.classList.toggle("small", !!r); E.replaceChildren(); el("build").classList.toggle("none", !S); if (!S) return;
  if (learner) proposals(E); else if (a) editAgent(E, a); else if (r) editRes(E, r); else if (stackOf(S, G.sel)) ofStack(E); else table(E); if (was === E.dataset.of) E.querySelectorAll<HTMLElement>(".cols > div").forEach((d, i) => { d.scrollTop = old[i] ?? 0; });
}
/** the agents of one work, one row each */
function ofStack(E: HTMLElement) { const k = stackOf(S!, G.sel)!, h = make("div", "head"), b = make("div", "body"); h.append(make("b", "cut", k.name), make("span", "faint", `${k.agents.length} agents`)); b.append(stackRows(k, choose)); E.append(h, b); }
/** every agent in one line: name, kind, input, works, output */
function table(E: HTMLElement) {
  const box = make("div", "tablebox"), t = make("table"), h = make("tr"), th = make("thead"), tb = make("tbody"); for (const x of ["Agent", "Kind", "Input", "Works", "Output"]) h.append(make("th", "", x)); th.append(h); t.append(th, tb); const n = (id: string) => resOf(S!, id)?.name ?? id;
  const N = S!.numbers, bar = make("div", "head nums"), num = (t: string, k: keyof Numbers, after = "", none = "") => { const l = make("label"); l.append(make("span", "", t), numeral(N[k], v => ops([{ op: "numbers", set: { [k]: v } }]), t, none, k !== "asks"), make("span", "faint", after)); bar.append(l); }; if (N) { num("Requests per step", "asks"); num("Warning above", "warn", "× expected"); num("Ceiling", "stop", "× expected"); num("Ceiling of a video", "video", "credits", "no limit"); E.append(bar); }
  for (const a of S!.agents) { const tr = make("tr"); tr.dataset.go = a.id; tr.onclick = () => choose(a.id); for (const x of [a.name, a.kind === "tool" ? "Tool" : modelName(a.model) + (a.kind === "crew" ? ", crew" : ""), [...readsOf(a).map(n), ...a.fixed.map(f => f.name)].join(", "), a.steps.flatMap(k => k.works).join(", "), givesOf(a).map(n).join(", ")]) { const d = make("td", "", x); d.title = x; tr.append(d); } tb.append(tr); } box.append(t); E.append(box);
}
function editAgent(E: HTMLElement, a0: Agent) {
  const id = a0.id, A = () => agentOf(S!, id)!, set = (s: object, redraw = true) => ops([{ op: "agent.set", id, set: s }], redraw), live = (f: (a: Agent) => void) => { const a = S && agentOf(S, id); if (a) { f(a); G.draw(); } }, own = givesOf(a0), gated = own.filter(g => resOf(S!, g)?.gate), back = S!.back.filter(b => b.from === id);
  const title = make("b", "cut", a0.name), head = make("div", "head"), test = button("Test this agent", () => tests(test, id), "pick", "testb"); { const k = G.stacked && stackOf(S!, id); if (k) head.append(button(`‹ ${k.name}`, () => choose(k.id), "quiet up")); } head.append(title, make("span", "sp"), test);
  // what it is
  const fixed = make("div"), always = make("div"), one = make("div"), two = make("div"), three = make("div"), cols = make("div", "cols"), rest = S!.resources.filter(r => !a0.always.includes(r.id) && !a0.reads.includes(r.id) && !own.includes(r.id));
  fixed.append(...a0.reads.map(r => tag(r, () => set({ reads: A().reads.filter(x => x !== r), waits: (A().waits ?? []).filter(x => x !== r) }))), ...a0.fixed.map((f, i) => { const t = make("span", "tag fixed", f.count > 1 ? `${f.name} (${f.count})` : f.name); t.append(cross(() => set({ fixed: A().fixed.filter((_, k) => k !== i) }))); return t; }), button("+ add files", () => void files(id, "fixed"), "tag add fixed", "addfix"));
  always.append(...a0.always.map(r => tag(r, () => set({ always: A().always.filter(x => x !== r) }))), pick([["", "+"], ...rest.map(r => [r.id, r.name] as [string, string])], "", v => { if (v) set({ always: [...A().always, v] }); }, "gsel", "Always gets"));
  one.append(kv(["Name", field(a0.name, v => { title.textContent = el("talkwho").textContent = v; live(a => { a.name = v; }); }, () => { const n = A().name.trim() || "Agent"; set({ name: n }, false); }, "ename")],
    ["Kind", pick([["one", "One model"], ["crew", "Crew of subagents"], ["tool", "Tool: code, no model"]], a0.kind, v => set({ kind: v, model: v === "tool" ? null : A().model ?? "opus", crew: v === "crew" ? A().crew ?? { rule: "", size: "" } : null }), "", "Kind")],
    a0.kind === "tool" ? null : ["Model", pick(MODELS, a0.model ?? "opus", v => set({ model: v }), "", "Model")],
    a0.kind === "tool" || a0.tool ? ["Code", tools.length ? pick([["", "none"], ...tools.map(t => [t.id, t.id.replaceAll("_", " ")] as [string, string]), ...(a0.tool && !tools.some(t => t.id === a0.tool) ? [[a0.tool, a0.tool] as [string, string]] : [])], a0.tool ?? "", v => set({ tool: v || null }), "", "Code") : field(a0.tool ?? "", v => { A().tool = v; }, () => set({ tool: A().tool || null }, false))] : null,
    a0.kind === "crew" ? ["Crew", field(a0.crew?.size ?? "", v => live(a => { a.crew = { ...a.crew, rule: a.crew?.rule ?? "", size: v }; }), () => set({ crew: A().crew }, false))] : null,
    a0.kind === "crew" ? ["Rules of assigning", field(a0.crew?.rule ?? "", v => { A().crew = { ...A().crew, size: A().crew?.size ?? "", rule: v }; }, () => set({ crew: A().crew }, false), "", 4)] : null,
    a0.kind === "crew" ? ["Jobs", field((a0.crew?.jobs ?? []).map(j => j.text ? `${j.name}: ${j.text}` : j.name).join("\n"), v => { A().crew = { rule: "", size: "", ...A().crew, jobs: v.split("\n").filter(l => l.trim()).map(l => { const [n, ...t] = l.split(":"); return { name: n.trim(), text: t.join(":").trim() }; }) }; }, () => set({ crew: A().crew }, false), "", 3)] : null,
    ["Reads", fixed], a0.named_in || readsOf(a0).length ? ["Works", pick([["", "In every video"], ...readsOf(a0).map(r => [r, `Only when named in ${resOf(S!, r)?.name ?? r}`] as [string, string])], a0.named_in ?? "", v => set({ named_in: v || null }), "", "Works")] : null, ["Always gets", always],
    ["When it breaks", pick([["retry_once", "Once more, then stop"], ["stop", "Stop at once"]], a0.breaks, v => set({ breaks: v }), "", "When it breaks")], ["After a note", make("div", "plain", "Keeps its work, changes what the note touches, waits for approval")],
    a0.finds || back.length ? ["When it finds a problem", pick([["send_back", "Sends it back by itself"], ["tell_me", "Tells me"]], a0.finds ?? "send_back", v => set({ finds: v }), "", "When it finds a problem")] : null, a0.finds ? ["Switches off after", counter(a0, v => set({ off_after: v }), "Switches off after")] : null));
  // its works, step by step
  const mod = (f: (L: Step[]) => void) => { const L = steps(A()); f(L); set({ steps: joined(L) }); }; let n = 0;
  two.append(group("Works", button("+ step", () => { const add = (after: string | null, reads: string[]) => mod(L => L.push({ works: ["new work"], gives: [], after, reads })); if (gated.length) { add(gated.find(g => !A().steps.some(k => k.after === g)) ?? gated[0], []); return; } menu(two.querySelector<HTMLElement>("#addstep")!, 220, box => box.append(make("div", "caption", "Starts when this is ready"), ...S!.resources.map(r => choice({ label: r.name, run: () => add(null, [r.id]) })))); }, "", "addstep"), button("+ work", () => mod(L => { if (L.length) L[L.length - 1].works.push("new work"); else L.push({ works: ["new work"], gives: [], after: null, reads: [] }); }), "", "addwork"))); (two.querySelector("#addstep") as HTMLButtonElement).hidden = !a0.steps.length;
  a0.steps.forEach((k, i) => {
    const d = make("div", "step"), gv = make("div", "gv"); if (k.after) d.append(make("div", "after", `after ${resOf(S!, k.after)?.name ?? ""} approved`));
    k.works.forEach((w, j) => { const l = make("div", "work"); l.append(make("span", "nr", String(++n)), field(w, v => live(a => { a.steps[i].works[j] = v; }), () => set({ steps: steps(A()) }, false)), cross(() => mod(L => { L[i].works.splice(j, 1); if (!L[i].works.length && !L[i].gives.length) L.splice(i, 1); }))); d.append(l); });
    gv.append(make("span", "faint", "gives"), ...k.gives.map(g => tag(g, () => mod(L => { L[i].gives = L[i].gives.filter(x => x !== g); }))), pick([["", "+"], ...own.filter(g => !k.gives.includes(g)).map(g => [g, resOf(S!, g)?.name ?? g] as [string, string]), ...S!.resources.filter(r => r.type === "made" && !makerOf(S!, r.id)).map(r => [r.id, r.name] as [string, string]), ["new", "New resource"]], "", v => { if (v) gives(id, i, v); }, "gsel", "Gives"));
    const free = gated.filter(g => !k.gives.includes(g)); if (i && free.length) gv.append(pick([["", "starts at once"], ...free.map(g => [g, `after ${resOf(S!, g)?.name} approved`] as [string, string])], k.after ?? "", v => mod(L => { L[i].after = v || null; }), "asel", "Starts")); const rd = make("div", "gv rd"), able = S!.resources.filter(r => !k.reads.includes(r.id) && !k.gives.includes(r.id));
    rd.append(make("span", "faint", "reads"), ...(k.reads.length ? k.reads.map(r => tag(r, () => mod(L => { L[i].reads = L[i].reads.filter(x => x !== r); }))) : [make("span", "same faint", "as the agent")]), pick([["", "+"], ...able.map(r => [r.id, r.name] as [string, string])], "", v => { if (v) mod(L => { L[i].reads.push(v); }); }, "gsel", "Reads of the step")); d.append(gv, rd); if (k.inside?.length) { const t = insideOf(k); t.prepend(make("div", "faint", "inside")); d.append(t); } two.append(d);
  });
  // what it knows
  const text = field(a0.instructions, v => { A().instructions = v; }, () => set({ instructions: A().instructions }, false), "instr", 7), inn = make("div", "in"), left = make("div"), right = make("div"), none = () => make("div", "faint", "none");
  left.append(group("Learnt rules")); if (!a0.rules.length) left.append(none()); for (const [reach, t] of REACH) { const L = a0.rules.map((x, i) => [x, i] as [Rule, number]).filter(([x]) => (x.reach || "always") === reach).reverse(); if (L.length) left.append(make("div", "sub", t), ...L.map(([x, i]) => ruleOf(id, x, i))); }
  right.append(group("Examples", button("+ add files", () => void files(id, "examples"), "", "addex")), ...(a0.examples.length ? a0.examples.map((x, i) => { const l = make("div", "li"), w = make("span", "grow cut", x); w.title = x; l.append(w, cross(() => set({ examples: A().examples.filter((_, k) => k !== i) }))); return l; }) : [none()]),
    group("Checks", button("+ check", () => { set({ checks: [...A().checks, "new check"] }); }, "", "addch")), ...(a0.checks.length ? a0.checks.map((x, i) => { const l = make("div", "li"), c = make("span", "chk grow", x); c.setAttribute("contenteditable", "plaintext-only"); c.setAttribute("role", "textbox"); typed(c, () => { A().checks[i] = c.textContent ?? ""; }, () => set({ checks: A().checks }, false)); l.append(c, cross(() => set({ checks: A().checks.filter((_, k) => k !== i) }))); return l; }) : [none()]));
  const asks = (f: (L: Kind[]) => void) => { const L = structuredClone(A().questions ?? []); f(L); return L; }, Q = a0.questions ?? []; if (a0.kind !== "tool") right.append(group("Questions to you", button("+ question", () => set({ questions: asks(L => L.push({ name: fresh("new question", L), about: "", off_after: null, off: null, quiet: 0 })) }), "", "addq")), ...(Q.length ? Q.map((q, i) => {
    const l = make("div", `qk${q.off ? " out" : ""}`), top = make("div", "qn"), part = (k: "name" | "about", hint: string) => { const f = field(q[k], v => { A().questions[i][k] = v; }, () => set({ questions: A().questions }, false)); f.placeholder = hint; f.setAttribute("aria-label", hint); return f; };
    top.append(part("name", "Name"), cross(() => set({ questions: asks(L => L.splice(i, 1)) }))); l.append(top, part("about", "About"), counter(q, v => set({ questions: asks(L => { L[i].off_after = v; }) }), "Switches off after")); return l; }) : [none()]));
  inn.append(left, right); three.append(group("Instructions"), text, inn); cols.append(one, two, three); E.append(head, cols);
}
// ---------- the learnt rules: how far each goes, and why ----------
const REACH: [Rule["reach"], string][] = [["always", "Always"], ["when", "Only when"], ["option", "Where it fits"]];
function ruleOf(id: string, x: Rule, i: number) {
  const l = make("div", "li rule"), w = make("div", "grow"), t = make("span", "chk", x.text), s = [dayOf(x.date), x.video].filter(Boolean).join(" · "), foot = make("div", "rf"), set = (v: Partial<Rule>, redraw = false) => ops([{ op: "rule.set", id, index: i, set: v }], redraw), words = (v: string, hint: string, send: (v: string) => void) => { const f = document.createElement("input"); f.value = v; f.placeholder = hint; f.className = "rw"; f.setAttribute("aria-label", hint.replace("...", "")); f.onchange = () => send(f.value.trim()); f.onkeydown = e => { if (e.key === "Enter") f.blur(); }; return f; };
  t.setAttribute("contenteditable", "plaintext-only"); t.setAttribute("role", "textbox"); typed(t, () => {}, () => { const v = t.textContent!.trim(); if (v && v !== x.text) set({ text: v }); });
  const when = words(x.when ?? "", "Only when...", v => { if (v) set({ reach: "when", when: v }, true); else when.value = x.when ?? ""; }), sel = pick(REACH, x.reach || "always", v => { if (v === "when" && !x.when) { when.hidden = false; when.focus(); } else set({ reach: v as Rule["reach"] }, true); }, "rsel", "How far it goes"); when.hidden = x.reach !== "when";
  foot.append(sel); if (s) { const m = make("small", "cut", s); m.title = s; foot.append(m); } w.append(t, when, words(x.reason ?? "", "because...", v => set({ reason: v })), foot); l.append(w, cross(() => ops([{ op: "rule.delete", id, index: i }]))); return l;
}

// ---------- the learner: what it proposes, from which videos, and what was done with it ----------
const STATES: Record<string, string> = { yes: "Yes", no: "No", back: "Taken back" };
function proposals(E: HTMLElement) {
  const head = make("div", "head"), cols = make("div", "cols learn"), a = make("div"), b = make("div"), L = P?.proposals ?? []; head.append(make("b", "", "Learner"), make("span", `lstate${P?.learner.state === "works" ? " on" : ""}`, P?.learner.state === "works" ? "working" : ""), make("span", "sp"), make("span", "faint", P?.learner.credits ? credits(P.learner.credits) : ""));
  a.append(...(L.length ? [...L.filter(x => x.state === "new"), ...L.filter(x => x.state !== "new")].map(proposal) : [make("div", "faint", "No proposals")])); b.append(group("History"), ...((P?.history ?? []).length ? P!.history.map(h => { const l = make("div", "hl"); l.append(make("small", "", dayOf(typeof h.at === "number" ? new Date(h.at * 1000).toISOString().slice(0, 10) : h.at.slice(0, 10))), make("span", "", h.did)); return l; }) : [make("div", "faint", "none")])); cols.append(a, b); E.append(head, cols);
}
function proposal(x: Proposal) {
  const d = make("div", `prop p-${x.state}`), top = make("div", "ptop"), n = (agentOf(S!, x.about) ?? resOf(S!, x.about)), t = x.trial, row = make("div", "acts"), doit = (what: string) => async () => { for (const b of row.querySelectorAll("button")) b.disabled = true; const a = await post("flow/proposal", { name: S!.name, id: x.id, do: what }); if (a && a.ok === false) say(a.why ?? "Not done"); if (a?.project) P = a.project; badge(); if (learner) edit(); };
  d.dataset.id = x.id; if (n) { const g = make("span", "tag", n.name); g.onclick = () => choose(n.id); top.append(g); } top.append(make("span", "kind", x.kind), ...(x.branch && x.branch !== "main" ? [make("span", "faint", x.branch)] : []), make("span", "sp"), make("small", "cut", x.videos.map(v => v.title).join(", "))); d.append(top, make("div", "ptext", x.text));
  if (x.change.length) { const c = make("div", "was"); for (const k of x.change) c.append(make("span", "faint", k.what), make("span", "old", k.was || "none"), make("span", "faint", "›"), make("span", "now", k.now || "none")); d.append(c); }
  if (t) d.append(trial(t));
  if (x.state === "new") { const busy = t?.state === "working"; if (x.can.yes) row.append(button("Yes", doit("yes"), "main")); if (x.can.try && t?.state !== "done") { const b = button("Try first", doit("try")) as HTMLButtonElement; b.disabled = busy; row.append(b); } row.append(button("No", doit("no"))); }
  else { row.append(make("span", `done-${x.state}`, STATES[x.state] ?? x.state)); if (x.state === "yes" && x.can.yes) row.append(button("Take back", doit("back"))); } d.append(row); return d;
}
/** the agent's own step on an old video, before and after; what is new in it is marked */
function trial(t: NonNullable<Proposal["trial"]>) {
  const d = make("div", "trial"), who = agentOf(S!, t.agent)?.name ?? "", cost = (n: number) => n ? ` · ${credits(n)}` : ""; d.append(make("div", "faint", `${t.state === "working" ? "Trying" : t.state === "failed" ? "The trial stopped" : "Tried"}: ${who}, ${t.video}`)); if (t.state === "failed" && t.error) d.append(make("div", "wrong", t.error)); if (t.state !== "done") return d;
  const two = make("div", "ba"), side = (name: string, L: Paper[], other: Paper[], n: number) => { const s = make("div"); s.append(make("div", "sub", name + cost(n))); for (const p of L) { const had = new Set((other.find(o => o.id === p.id)?.text ?? "").split("\n").map(l => l.trim())); if (L.length > 1) s.append(make("div", "faint", p.name)); s.append(...p.text.split("\n").map(l => make("div", `p${l.trim() && !had.has(l.trim()) ? " new" : ""}`, l))); } two.append(s); };
  side("Before", t.before, t.after, t.credits.before); side("After", t.after, t.before, t.credits.after); d.append(two); return d;
}
/** a day as the owner says it: 22 Dec */
const dayOf = (d: string) => /^\d{4}-\d\d-\d\d$/.test(d) ? new Date(`${d}T12:00`).toLocaleDateString("en-GB", { day: "numeric", month: "short" }) : d;
/** a step gives one more resource: one of the agent's others, a free one, or a new one beside it */
function gives(id: string, i: number, g: string) {
  const a = agentOf(S!, id)!, L = steps(a).map(k => ({ ...k, gives: k.gives.filter(x => x !== g) })), more: object[] = [];
  if (g === "new") { const b = G.BOX[G.boxOf(id)], r = { id: g = newId("r"), name: fresh("New resource", S!.resources), type: "made", kind: "text", gate: false, about: "", x: Math.round(b.x + b.w + 40), y: a.y }; while (Object.values(G.BOX).some(q => Math.abs(q.y - r.y) < (q.h + TALL) / 2 + 6 && q.x < r.x + PILL && q.x + q.w > r.x)) r.y += 20; more.push({ op: "resource.add", resource: r }); }
  if (L[i].after === g) L[i].after = null; L[i].gives.push(g); ops([...more, { op: "agent.set", id, set: { steps: L } }]);
}
async function files(id: string, to: "fixed" | "examples") { if (!S) return; const a = await post("flow/skill/pick", { name: S.name, branch: S.branch, id, to }); if (a?.skill) take(a.skill, true); }
function tests(from: HTMLElement, agent: string) {
  const L = list.videosOf(name).filter(v => v.state === "finished"); menu(from, 220, box => box.append(...(L.length ? L.map(v => choice({ label: v.title, about: v.branch !== "main" ? v.branch : "", run: () => void post("flow/skill/test", { name: S!.name, branch: S!.branch, agent, video: v.name }) })) : [make("p", "", "No finished videos")])));
}
function editRes(E: HTMLElement, r0: Res) {
  const id = r0.id, R = () => resOf(S!, id)!, set = (s: object, redraw = true) => ops([{ op: "resource.set", id, set: s }], redraw), title = make("b", "cut", r0.name), head = make("div", "head"), m = makerOf(S!, id), readers = S!.agents.filter(a => readsOf(a).includes(id)), by = make("div"), cols = make("div", "cols two"), a = make("div"), b = make("div"); head.append(title);
  a.append(kv(["Name", field(r0.name, v => { title.textContent = v; R().name = v; G.draw(); }, () => set({ name: R().name.trim() || "Resource" }, false), "ename")], ["Type", pick([["variable", "Variable: you give it"], ["made", "Made in the workflow"]], r0.type, v => ops([...(v === "variable" ? unmake(id) : []), { op: "resource.set", id, set: { type: v, ...(v === "made" ? { asked_by: null } : {}) } }]), "", "Type")],
    ["Kind", pick(["text", "list", "video", "sound", "change", "log"].map(x => [x, x]), r0.kind, v => set({ kind: v }), "", "Kind")], ["What it is", field(r0.about, v => { R().about = v; }, () => set({ about: R().about }, false))]));
  by.append(...readers.map(x => { const t = make("span", "tag", x.name); t.onclick = () => choose(x.id); t.append(cross(() => ops([{ op: "agent.set", id: x.id, set: without(x, id) }]))); return t; })); if (m?.steps.some(k => k.after === id)) { const t = make("span", "tag", `${m.name} (after approval)`); t.onclick = () => choose(m.id); by.append(t); }
  by.append(pick([["", "+"], ...S!.agents.filter(x => x !== m && !readers.includes(x)).map(x => [x.id, x.name] as [string, string])], "", v => { const L = v ? connect(id, v, "") : []; if (typeof L !== "string" && L.length) ops(L); }, "gsel", "Read by"));
  const on = make("div", "onoff"); for (const [v, t] of [[true, "On"], [false, "Off"]] as [boolean, string][]) on.append(button(t, () => set({ gate: v }), r0.gate === v ? "on" : ""));
  b.append(kv(["Made by", r0.type === "made" ? pick([["", "nobody"], ...S!.agents.map(x => [x.id, x.name] as [string, string])], m?.id ?? "", v => { const n = v && agentOf(S!, v); ops([...unmake(id), ...(n ? [...(n.reads.includes(id) ? [{ op: "agent.set", id: n.id, set: { reads: n.reads.filter(q => q !== id) } }] : []), ...makes(n, id)] : [])]); }, "", "Made by") : make("div", "plain", "you")],
    r0.type === "variable" ? ["Asked for by", pick([["", "you give it at the start"], ...S!.resources.filter(x => x.type === "made").map(x => [x.id, x.name] as [string, string])], r0.asked_by ?? "", v => set({ asked_by: v || null }), "", "Asked for by")] : null, ["Read by", by], ["Stops for approval", on], r0.gate || r0.asked_by ? [r0.gate ? "Stop goes after" : "Request goes after", counter(r0, v => set({ off_after: v }), "Switches off after")] : null));
  cols.append(a, b); E.append(head, cols);
}

// ---------- the chat: one per agent, and one for the whole workflow ----------
const talker = () => learner ? undefined : chosen() ?? (chosenRes() ? makerOf(S!, G.sel) : undefined);
const talkId = () => learner ? "_learner" : talker()?.id ?? "", talkName = () => learner ? "Learner" : talker()?.name;
const lineOf = (l: Said) => { const you = l.who === "you", d = make("div", `say${you ? " you" : ""}`), t = make("div", "t"); if (!you) d.append(make("div", "w", l.who)); write(t, l.text); d.append(t); return d; };
async function talk() {
  if (!S) return; const who = talkId(), k = `${S.name}/${S.branch}/${who}`; el("talkwho").textContent = talkName() ?? "Whole workflow"; el<HTMLTextAreaElement>("talksay").placeholder = `Write to ${learner ? "the learner" : talkName() ?? "the whole workflow"}`; if (k === talkAt) return; talkAt = k; el("talklines").replaceChildren();
  let L: Said[] = []; try { const r = await fetch(`/flow/skill/chat?name=${encodeURIComponent(S.name)}&branch=${encodeURIComponent(S.branch)}&agent=${encodeURIComponent(who)}`); if (r.ok) L = (await r.json()).lines ?? []; } catch { /* only what comes from now on */ }
  if (k === talkAt) { el("talklines").replaceChildren(...L.map(lineOf)); el("talklines").scrollTop = 1e6; }
}
/** a line of a chat came */
export function told(o: { name: string; branch?: string; agent: string | null; who: string; text: string }) { if (!S || o.name !== S.name || (o.branch && o.branch !== S.branch) || (o.agent ?? "") !== talkId()) return; const L = el("talklines"); L.append(lineOf(o)); L.scrollTop = 1e6; }
async function send() { const t = el<HTMLTextAreaElement>("talksay"), text = t.value.trim(); if (!text || !S) return; t.value = ""; if (!await post("flow/skill/chat", { name: S.name, branch: S.branch, agent: talkId() || null, text })) t.value = t.value || text; }

// ---------- branches, and the start ----------
function branches(from: HTMLElement) {
  if (!S) return; const s = S, all = list.skills().find(x => x.name === name)?.branches ?? ["main"], doit = async (what: string, b: string) => { const a = await post("flow/branch", { name: s.name, do: what, branch: b, ...(what === "new" ? { from: s.branch } : {}) }); if (!a) return; await list.load(); void open(name, what === "new" ? b : "main"); };
  menu(from, 220, box => { box.append(...all.map(b => choice({ label: b, on: b === s.branch, run: () => void open(name, b) })), make("hr"), choice({ label: "New branch...", run: async () => { const n = await question("New branch", "", "Make", "Name"); if (n) void doit("new", n); } })); if (s.branch !== "main") box.append(choice({ label: "Delete branch...", run: async () => { if (await question(`Delete "${s.branch}"?`, "", "Delete")) void doit("delete", s.branch); } })); });
}
export function start(p: Post) {
  post = p; saving.start(el("ssaved"), lost => { if (lost) queue.forEach(shownHere); else if (!S && name && !el("skillpage").hidden) void open(name); });
  addEventListener("beforeunload", e => { if (saving.lost() && queue.length) e.preventDefault(); });
  G = new Graph(el("sview"), el("smini"), true); G.onPick = press; G.onMoved = (id, x, y) => ops([{ op: "move", id, x, y }], false);
  { const b = make("button", "learner"); b.id = "learner"; b.append(make("i"), make("span", "", "Learner"), make("small")); b.onclick = learn; el("smini").append(b); }
  el("newskill").onclick = () => void list.newSkill(); el("newvideo").onclick = () => S && void list.newVideo(S.name, S.branch); el("branch").onclick = () => branches(el("branch"));
  el("up").onclick = async () => { if (!S) return; const a = await post("flow/branch", { name: S.name, do: "up", branch: S.branch }); if (a) { await list.load(); void open(name, "main"); } };
  const n = el<HTMLInputElement>("sname"); n.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); n.blur(); } }; n.onchange = () => { if (!S) return; const to = n.value.trim(), now = queue.filter(c => c.to && here(c)).pop()?.to ?? S.name; if (!to || to === now) { n.value = now; return; } save({ name: S.name, branch: S.branch, ops: [{ op: "rename", to }], redraw: true, to }); };
  el("addA").onclick = () => { if (!S) return; const id = newId("a"), p = G.free(CARD, 80); ops([{ op: "agent.add", agent: { id, name: fresh("New agent", S.agents), kind: "one", reads: [], waits: [], fixed: [], always: [], steps: [{ works: ["new work"], gives: [], after: null, reads: [] }], crew: null, tool: null, breaks: "retry_once", finds: null, instructions: "", examples: [], checks: [], rules: [], questions: [], ...p } }], true, () => { choose(id); focusName(); }); };
  el("addR").onclick = () => { if (!S) return; const id = newId("r"), p = G.free(PILL, TALL); ops([{ op: "resource.add", resource: { id, name: fresh("New resource", S.resources), type: "variable", kind: "text", gate: false, about: "", ...p } }], true, () => { choose(id); focusName(); }); };
  el("gateb").onclick = () => { const r = chosenRes(); if (r) ops([{ op: "resource.set", id: r.id, set: { gate: !r.gate } }]); }; el("del").onclick = remove;
  el("linkb").onclick = () => { if (link) { stopLink(); say(""); G.paint(); buttons(); return; } menu(el("linkb"), 250, box => { for (const [k, t] of KINDS) { const c = choice({ label: t, run: () => { stopLink(); link = { kind: k, from: "" }; G.linking = true; say(`${t}: click the source`); G.paint(); buttons(); } }); c.dataset.k = k; c.prepend(sample(k)); box.append(c); } }); };
  { const b = el("stackb"), show = () => { b.classList.toggle("on", G.stacked); b.setAttribute("aria-pressed", String(G.stacked)); }; G.stacked = localStorage.getItem("stacked") !== "0"; show(); b.onclick = () => { G.stacked = !G.stacked; localStorage.setItem("stacked", G.stacked ? "1" : "0"); show(); if (S && G.sel && !agentOf(S, G.sel) && !resOf(S, G.sel)) choose(""); else { G.paint(); edit(); } }; }
  el("legendb").onclick = () => { if (legendBox) { legendBox.remove(); legendBox = null; } else { legendBox = legend(); el("build").append(legendBox); } el("legendb").classList.toggle("on", !!legendBox); };
  el("talksend").onclick = () => void send(); el("talksay").onkeydown = e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); void send(); } };
  addEventListener("keydown", e => { if (el("skillpage").hidden) return; const t = e.target as HTMLElement, typing = /INPUT|TEXTAREA|SELECT/.test(t.tagName) || t.isContentEditable; if (e.key === "Escape" && link) { stopLink(); say(""); G.paint(); buttons(); } if (e.key === "Delete" && !typing && !t.closest("dialog, .menu")) remove(); });
}
