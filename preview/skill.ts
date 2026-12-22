// The page of a skill: its workflow is built here. Boxes are dragged, linked, added and deleted; what is chosen is edited below the drawing;
// beside it the chat with one agent. Every change is an op sent to the server, which gives back the skill as it is then.
import { make, menu, choice, question } from "./menu.js";
import { write } from "./chat.js";
import { Graph, CARD, PILL, TALL, KINDS, MODELS, kindName, modelName, resOf, agentOf, makerOf, givesOf, sample, legend } from "./graph.js";
import type { Skill, Agent, Res, Step, Wire } from "./graph.js";
import * as list from "./list.js";

type Post = (what: string, body: object) => Promise<any | null>;
type Said = { who: string; text: string };
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
let post: Post, S: Skill | null = null, G: Graph, name = "", link: { kind: string; from: string } | null = null, legendBox: HTMLElement | null = null, chain: Promise<unknown> = Promise.resolve(), waits = 0, renaming = false, talkAt = "", round = 0, tools: { id: string; about: string }[] = [];
export const shown = () => name;

// ---------- opening, and what the server says ----------
const branchKept = () => { try { return JSON.parse(sessionStorage.getItem("branches") || "{}"); } catch { return {}; } };
export async function open(n: string, branch?: string) {
  const other = n !== name || (branch && branch !== S?.branch); name = n; const b = branch ?? branchKept()[n] ?? "main", mine = ++round; if (other) { S = null; G.sel = ""; G.wire = null; stopLink(); G.set(null); edit(); }
  let r = await fetch(`/flow/skill?name=${encodeURIComponent(n)}&branch=${encodeURIComponent(b)}`); if (!r.ok && b !== "main") r = await fetch(`/flow/skill?name=${encodeURIComponent(n)}&branch=main`); if (mine !== round) return;
  if (!r.ok) { say((await r.text()) || "This project cannot be read"); return; } take((await r.json()).skill, true); sessionStorage.setItem("branches", JSON.stringify({ ...branchKept(), [n]: S!.branch })); if (other) G.home(); talkAt = ""; void talk();
}
function take(s: Skill, redraw: boolean) {
  S = s; G.set(s); const h = el<HTMLInputElement>("sname"); if (document.activeElement !== h) h.value = s.name; el("branch").querySelector("span")!.textContent = s.branch; el("up").hidden = s.branch === "main"; buttons(); if (redraw) edit(); if (s.trusted === false) say("Changed outside the app: it does not run");
}
/** sends changes, one after the other. redraw: the editor is drawn again from the answer (not while something is being typed) */
function ops(L: object[], redraw = true, then?: () => void) {
  if (!S) return; const at = { name: S.name, branch: S.branch }; waits++;
  chain = chain.then(async () => {
    const a = await post("flow/skill", { ...at, ops: L }); waits--; if (!S || S.name !== at.name || S.branch !== at.branch) return;
    if (!a?.ok) { await open(name, at.branch); say(a?.why ?? "Not changed"); return; } if (!waits) { take(a.skill, redraw); then?.(); }
  });
}
let soon = 0;
/** the skill was changed somewhere else too (a chat, another window) */
export function news(n: string) { if (n !== name) return; clearTimeout(soon); soon = window.setTimeout(async () => { if (waits || !S) return; const r = await fetch(`/flow/skill?name=${encodeURIComponent(name)}&branch=${encodeURIComponent(S.branch)}`); if (!r.ok || waits || !S) return; const s = (await r.json()).skill; if (JSON.stringify(s) !== JSON.stringify(S)) take(s, !el("edit").contains(document.activeElement)); }, 250); }
const say = (t: string) => { const s = el("sstatus"); s.textContent = t; };

// ---------- changing the workflow ----------
const chosen = () => S && G.sel ? agentOf(S, G.sel) : undefined, chosenRes = () => S && G.sel ? resOf(S, G.sel) : undefined;
const steps = (a: Agent) => structuredClone(a.steps) as Step[], fresh = (base: string, L: { name: string }[]) => { let n = base, i = 2; while (L.some(x => x.name === n)) n = `${base} ${i++}`; return n; }, newId = (c: string) => `${c}${Date.now().toString(36)}${Math.floor(Math.random() * 36).toString(36)}`;
function choose(id: string) { G.sel = id; G.wire = null; say(""); G.paint(); edit(); buttons(); void talk(); if (id) G.show(id); }
function buttons() {
  const r = chosenRes(), g = el<HTMLButtonElement>("gateb"); g.disabled = !r; g.classList.toggle("on", !!r?.gate); el<HTMLButtonElement>("del").disabled = !G.sel && !G.wire; el("linkb").classList.toggle("on", !!link);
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
  return [{ op: "agent.set", id: b.id, set: { reads: b.reads.includes(r.id) ? b.reads : [...b.reads, r.id], waits: kind === "wait" ? [...w, r.id] : w, ...(kind === "crew" && b.kind !== "crew" ? { kind: "crew", model: b.model ?? "sonnet", crew: b.crew ?? { rule: "", size: "" } } : {}) } }];
}
function makes(a: Agent, id: string): object[] { const L = steps(a); if (!L.length) L.push({ works: ["new work"], gives: [], after: null }); ([...L].reverse().find(k => k.after !== id) ?? L[0]).gives.push(id); return [{ op: "resource.set", id, set: { type: "made", asked_by: null } }, { op: "agent.set", id: a.id, set: { steps: L } }]; }
const unmake = (id: string): object[] => { const m = makerOf(S!, id); return m ? [{ op: "agent.set", id: m.id, set: { steps: steps(m).map(k => ({ ...k, gives: k.gives.filter(g => g !== id) })) } }] : []; };
/** steps that start at once after the first belong to the one before */
const joined = (L: Step[]) => { const out: Step[] = []; for (const k of L) { const p = out[out.length - 1]; if (p && (!k.after || k.after === p.after)) { p.works.push(...k.works); p.gives.push(...k.gives); } else out.push({ ...k, after: out.length ? k.after : null }); } return out; };
function remove() {
  if (!S) return; const w = G.wire;
  if (w) {
    const a = agentOf(S, w.to), m = agentOf(S, w.from); G.wire = null;
    if (w.kind === "back" && m) ops([{ op: "agent.set", id: m.id, set: { back: S.back.filter(b => b.from === m.id && b.to !== w.to).map(b => b.to) } }]); else if (w.kind === "give") ops([{ op: "resource.set", id: w.to, set: { asked_by: null } }]);
    else if (a) ops([{ op: "agent.set", id: a.id, set: { reads: a.reads.filter(x => x !== w.from), waits: (a.waits ?? []).filter(x => x !== w.from) } }]); else ops(unmake(w.to));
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

function edit() {
  const E = el("edit"), old = [...E.querySelectorAll<HTMLElement>(".cols > div")].map(d => d.scrollTop), was = E.dataset.of, a = chosen(), r = chosenRes(); E.dataset.of = G.sel; E.classList.toggle("small", !!r); E.replaceChildren(); el("build").classList.toggle("none", !S); if (!S) return;
  if (a) editAgent(E, a); else if (r) editRes(E, r); else table(E); if (was === G.sel) E.querySelectorAll<HTMLElement>(".cols > div").forEach((d, i) => { d.scrollTop = old[i] ?? 0; });
}
/** every agent in one line: name, kind, input, works, output */
function table(E: HTMLElement) {
  const box = make("div", "tablebox"), t = make("table"), h = make("tr"), th = make("thead"), tb = make("tbody"); for (const x of ["Agent", "Kind", "Input", "Works", "Output"]) h.append(make("th", "", x)); th.append(h); t.append(th, tb); const n = (id: string) => resOf(S!, id)?.name ?? id;
  for (const a of S!.agents) { const tr = make("tr"); tr.dataset.go = a.id; tr.onclick = () => choose(a.id); for (const x of [a.name, a.kind === "tool" ? "Tool" : modelName(a.model) + (a.kind === "crew" ? ", crew" : ""), [...a.reads.map(n), ...a.fixed.map(f => f.name)].join(", "), a.steps.flatMap(k => k.works).join(", "), givesOf(a).map(n).join(", ")]) { const d = make("td", "", x); d.title = x; tr.append(d); } tb.append(tr); } box.append(t); E.append(box);
}
function editAgent(E: HTMLElement, a0: Agent) {
  const id = a0.id, A = () => agentOf(S!, id)!, set = (s: object, redraw = true) => ops([{ op: "agent.set", id, set: s }], redraw), live = (f: (a: Agent) => void) => { const a = S && agentOf(S, id); if (a) { f(a); G.draw(); } }, own = givesOf(a0), gated = own.filter(g => resOf(S!, g)?.gate), back = S!.back.filter(b => b.from === id);
  const title = make("b", "cut", a0.name), head = make("div", "head"), test = button("Test this agent", () => tests(test, id), "pick", "testb"); head.append(title, make("span", "sp"), test);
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
    ["Reads", fixed], ["Always gets", always],
    ["When it breaks", pick([["retry_once", "Once more, then stop"], ["stop", "Stop at once"]], a0.breaks, v => set({ breaks: v }), "", "When it breaks")], ["After a note", make("div", "plain", "Keeps its work, changes what the note touches, waits for approval")],
    a0.finds || back.length ? ["When it finds a problem", pick([["send_back", "Sends it back by itself"], ["tell_me", "Tells me"]], a0.finds ?? "send_back", v => set({ finds: v }), "", "When it finds a problem")] : null));
  // its works, step by step
  const mod = (f: (L: Step[]) => void) => { const L = steps(A()); f(L); set({ steps: joined(L) }); }; let n = 0;
  two.append(group("Works", button("+ step", () => mod(L => L.push({ works: ["new work"], gives: [], after: gated.find(g => !L.some(k => k.after === g)) ?? gated[0] })), "", "addstep"), button("+ work", () => mod(L => { if (L.length) L[L.length - 1].works.push("new work"); else L.push({ works: ["new work"], gives: [], after: null }); }), "", "addwork"))); (two.querySelector("#addstep") as HTMLButtonElement).hidden = !gated.length;
  a0.steps.forEach((k, i) => {
    const d = make("div", "step"), gv = make("div", "gv"); if (k.after) d.append(make("div", "after", `after ${resOf(S!, k.after)?.name ?? ""} approved`));
    k.works.forEach((w, j) => { const l = make("div", "work"); l.append(make("span", "nr", String(++n)), field(w, v => live(a => { a.steps[i].works[j] = v; }), () => set({ steps: steps(A()) }, false)), cross(() => mod(L => { L[i].works.splice(j, 1); if (!L[i].works.length && !L[i].gives.length) L.splice(i, 1); }))); d.append(l); });
    gv.append(make("span", "faint", "gives"), ...k.gives.map(g => tag(g, () => mod(L => { L[i].gives = L[i].gives.filter(x => x !== g); }))), pick([["", "+"], ...own.filter(g => !k.gives.includes(g)).map(g => [g, resOf(S!, g)?.name ?? g] as [string, string]), ...S!.resources.filter(r => r.type === "made" && !makerOf(S!, r.id)).map(r => [r.id, r.name] as [string, string]), ["new", "New resource"]], "", v => { if (v) gives(id, i, v); }, "gsel", "Gives"));
    const free = gated.filter(g => !k.gives.includes(g)); if (i && free.length) gv.append(pick([["", "starts at once"], ...free.map(g => [g, `after ${resOf(S!, g)?.name} approved`] as [string, string])], k.after ?? "", v => mod(L => { L[i].after = v || null; }), "asel", "Starts")); d.append(gv); two.append(d);
  });
  // what it knows
  const text = field(a0.instructions, v => { A().instructions = v; }, () => set({ instructions: A().instructions }, false), "instr", 7), inn = make("div", "in"), left = make("div"), right = make("div"), none = () => make("div", "faint", "none");
  left.append(group("Learnt rules"), ...(a0.rules.length ? a0.rules.map((x, i) => { const l = make("div", "li"), w = make("span", "grow", x.text), s = [dayOf(x.date), x.video].filter(Boolean).join(" · "); if (s) w.append(make("small", "", s)); l.append(w, cross(() => ops([{ op: "rule.delete", id, index: i }]))); return l; }).reverse() : [none()]));
  right.append(group("Examples", button("+ add files", () => void files(id, "examples"), "", "addex")), ...(a0.examples.length ? a0.examples.map((x, i) => { const l = make("div", "li"), w = make("span", "grow cut", x); w.title = x; l.append(w, cross(() => set({ examples: A().examples.filter((_, k) => k !== i) }))); return l; }) : [none()]),
    group("Checks", button("+ check", () => { set({ checks: [...A().checks, "new check"] }); }, "", "addch")), ...(a0.checks.length ? a0.checks.map((x, i) => { const l = make("div", "li"), c = make("span", "chk grow", x); c.setAttribute("contenteditable", "plaintext-only"); c.setAttribute("role", "textbox"); typed(c, () => { A().checks[i] = c.textContent ?? ""; }, () => set({ checks: A().checks }, false)); l.append(c, cross(() => set({ checks: A().checks.filter((_, k) => k !== i) }))); return l; }) : [none()]));
  inn.append(left, right); three.append(group("Instructions"), text, inn); cols.append(one, two, three); E.append(head, cols);
}
/** a day as the owner says it: 22 Dec */
const dayOf = (d: string) => /^\d{4}-\d\d-\d\d$/.test(d) ? new Date(`${d}T12:00`).toLocaleDateString("en-GB", { day: "numeric", month: "short" }) : d;
/** a step gives one more resource: one of the agent's others, a free one, or a new one beside it */
function gives(id: string, i: number, g: string) {
  const a = agentOf(S!, id)!, L = steps(a).map(k => ({ ...k, gives: k.gives.filter(x => x !== g) })), more: object[] = [];
  if (g === "new") { const b = G.BOX[id], r = { id: g = newId("r"), name: fresh("New resource", S!.resources), type: "made", kind: "text", gate: false, about: "", x: Math.round(b.x + b.w + 40), y: a.y }; while (Object.values(G.BOX).some(q => Math.abs(q.y - r.y) < (q.h + TALL) / 2 + 6 && q.x < r.x + PILL && q.x + q.w > r.x)) r.y += 20; more.push({ op: "resource.add", resource: r }); }
  if (L[i].after === g) L[i].after = null; L[i].gives.push(g); ops([...more, { op: "agent.set", id, set: { steps: L } }]);
}
async function files(id: string, to: "fixed" | "examples") { if (!S) return; const a = await post("flow/skill/pick", { name: S.name, branch: S.branch, id, to }); if (a?.skill) take(a.skill, true); }
function tests(from: HTMLElement, agent: string) {
  const L = list.videosOf(name).filter(v => v.state === "finished"); menu(from, 220, box => box.append(...(L.length ? L.map(v => choice({ label: v.title, about: v.branch !== "main" ? v.branch : "", run: () => void post("flow/skill/test", { name: S!.name, branch: S!.branch, agent, video: v.name }) })) : [make("p", "", "No finished videos")])));
}
function editRes(E: HTMLElement, r0: Res) {
  const id = r0.id, R = () => resOf(S!, id)!, set = (s: object, redraw = true) => ops([{ op: "resource.set", id, set: s }], redraw), title = make("b", "cut", r0.name), head = make("div", "head"), m = makerOf(S!, id), readers = S!.agents.filter(a => a.reads.includes(id)), by = make("div"), cols = make("div", "cols two"), a = make("div"), b = make("div"); head.append(title);
  a.append(kv(["Name", field(r0.name, v => { title.textContent = v; R().name = v; G.draw(); }, () => set({ name: R().name.trim() || "Resource" }, false), "ename")], ["Type", pick([["variable", "Variable: you give it"], ["made", "Made in the workflow"]], r0.type, v => ops([...(v === "variable" ? unmake(id) : []), { op: "resource.set", id, set: { type: v, ...(v === "made" ? { asked_by: null } : {}) } }]), "", "Type")],
    ["Kind", pick(["text", "list", "video", "sound", "change", "log"].map(x => [x, x]), r0.kind, v => set({ kind: v }), "", "Kind")], ["What it is", field(r0.about, v => { R().about = v; }, () => set({ about: R().about }, false))]));
  by.append(...readers.map(x => { const t = make("span", "tag", x.name); t.onclick = () => choose(x.id); t.append(cross(() => ops([{ op: "agent.set", id: x.id, set: { reads: x.reads.filter(q => q !== id), waits: (x.waits ?? []).filter(q => q !== id) } }]))); return t; })); if (m?.steps.some(k => k.after === id)) { const t = make("span", "tag", `${m.name} (after approval)`); t.onclick = () => choose(m.id); by.append(t); }
  by.append(pick([["", "+"], ...S!.agents.filter(x => x !== m && !readers.includes(x)).map(x => [x.id, x.name] as [string, string])], "", v => { const L = v ? connect(id, v, "") : []; if (typeof L !== "string" && L.length) ops(L); }, "gsel", "Read by"));
  const on = make("div", "onoff"); for (const [v, t] of [[true, "On"], [false, "Off"]] as [boolean, string][]) on.append(button(t, () => set({ gate: v }), r0.gate === v ? "on" : ""));
  b.append(kv(["Made by", r0.type === "made" ? pick([["", "nobody"], ...S!.agents.map(x => [x.id, x.name] as [string, string])], m?.id ?? "", v => { const n = v && agentOf(S!, v); ops([...unmake(id), ...(n ? [...(n.reads.includes(id) ? [{ op: "agent.set", id: n.id, set: { reads: n.reads.filter(q => q !== id) } }] : []), ...makes(n, id)] : [])]); }, "", "Made by") : make("div", "plain", "you")],
    r0.type === "variable" ? ["Asked for by", pick([["", "you give it at the start"], ...S!.resources.filter(x => x.type === "made").map(x => [x.id, x.name] as [string, string])], r0.asked_by ?? "", v => set({ asked_by: v || null }), "", "Asked for by")] : null, ["Read by", by], ["Stops for approval", on]));
  cols.append(a, b); E.append(head, cols);
}

// ---------- the chat: one per agent, and one for the whole workflow ----------
const talker = () => chosen() ?? (chosenRes() ? makerOf(S!, G.sel) : undefined);
const lineOf = (l: Said) => { const you = l.who === "you", d = make("div", `say${you ? " you" : ""}`), t = make("div", "t"); if (!you) d.append(make("div", "w", l.who)); write(t, l.text); d.append(t); return d; };
async function talk() {
  if (!S) return; const a = talker(), k = `${S.name}/${S.branch}/${a?.id ?? ""}`; el("talkwho").textContent = a?.name ?? "Whole workflow"; el<HTMLTextAreaElement>("talksay").placeholder = `Write to ${a?.name ?? "the whole workflow"}`; if (k === talkAt) return; talkAt = k; el("talklines").replaceChildren();
  let L: Said[] = []; try { const r = await fetch(`/flow/skill/chat?name=${encodeURIComponent(S.name)}&branch=${encodeURIComponent(S.branch)}&agent=${encodeURIComponent(a?.id ?? "")}`); if (r.ok) L = (await r.json()).lines ?? []; } catch { /* only what comes from now on */ }
  if (k === talkAt) { el("talklines").replaceChildren(...L.map(lineOf)); el("talklines").scrollTop = 1e6; }
}
/** a line of a chat came */
export function told(o: { name: string; branch?: string; agent: string | null; who: string; text: string }) { if (!S || o.name !== S.name || (o.branch && o.branch !== S.branch) || (o.agent ?? "") !== (talker()?.id ?? "")) return; const L = el("talklines"); L.append(lineOf(o)); L.scrollTop = 1e6; }
async function send() { const t = el<HTMLTextAreaElement>("talksay"), text = t.value.trim(); if (!text || !S) return; t.value = ""; if (!await post("flow/skill/chat", { name: S.name, branch: S.branch, agent: talker()?.id ?? null, text })) t.value = t.value || text; }

// ---------- branches, and the start ----------
function branches(from: HTMLElement) {
  if (!S) return; const s = S, all = list.skills().find(x => x.name === name)?.branches ?? ["main"], doit = async (what: string, b: string) => { const a = await post("flow/branch", { name: s.name, do: what, branch: b, ...(what === "new" ? { from: s.branch } : {}) }); if (!a) return; await list.load(); void open(name, what === "new" ? b : "main"); };
  menu(from, 220, box => { box.append(...all.map(b => choice({ label: b, on: b === s.branch, run: () => void open(name, b) })), make("hr"), choice({ label: "New branch...", run: async () => { const n = await question("New branch", "", "Make", "Name"); if (n) void doit("new", n); } })); if (s.branch !== "main") box.append(choice({ label: "Delete branch...", run: async () => { if (await question(`Delete "${s.branch}"?`, "", "Delete")) void doit("delete", s.branch); } })); });
}
export function start(p: Post) {
  post = p; void fetch("/flow/tools").then(r => r.ok ? r.json() : null).then(a => { tools = a?.tools ?? []; }).catch(() => {}); G = new Graph(el("sview"), el("smini"), true); G.onPick = press; G.onMoved = (id, x, y) => ops([{ op: "move", id, x, y }], false);
  el("newskill").onclick = () => void list.newSkill(); el("newvideo").onclick = () => S && void list.newVideo(S.name, S.branch); el("branch").onclick = () => branches(el("branch"));
  el("up").onclick = async () => { if (!S) return; const a = await post("flow/branch", { name: S.name, do: "up", branch: S.branch }); if (a) { await list.load(); void open(name, "main"); } };
  const n = el<HTMLInputElement>("sname"); n.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); n.blur(); } }; n.onchange = async () => { const to = n.value.trim(); if (renaming) return; if (!S || !to || to === S.name) { if (S) n.value = S.name; return; } renaming = true; await chain; renaming = false; if (!S) return; const was = S.name, a = await post("flow/skill", { name: was, branch: S.branch, ops: [{ op: "rename", to }] }); if (!a?.ok) { n.value = was; say(a?.why ?? "Not renamed"); return; } name = to; take(a.skill, true); talkAt = ""; void talk(); history.replaceState(null, "", `#skill/${encodeURIComponent(to)}`); dispatchEvent(new HashChangeEvent("hashchange")); void list.load(); };
  el("addA").onclick = () => { if (!S) return; const id = newId("a"), p = G.free(CARD, 80); ops([{ op: "agent.add", agent: { id, name: fresh("New agent", S.agents), kind: "one", model: "opus", reads: [], waits: [], fixed: [], always: [], steps: [{ works: ["new work"], gives: [], after: null }], crew: null, tool: null, breaks: "retry_once", finds: null, instructions: "", examples: [], checks: [], rules: [], ...p } }], true, () => { choose(id); focusName(); }); };
  el("addR").onclick = () => { if (!S) return; const id = newId("r"), p = G.free(PILL, TALL); ops([{ op: "resource.add", resource: { id, name: fresh("New resource", S.resources), type: "variable", kind: "text", gate: false, about: "", ...p } }], true, () => { choose(id); focusName(); }); };
  el("gateb").onclick = () => { const r = chosenRes(); if (r) ops([{ op: "resource.set", id: r.id, set: { gate: !r.gate } }]); }; el("del").onclick = remove;
  el("linkb").onclick = () => { if (link) { stopLink(); say(""); G.paint(); buttons(); return; } menu(el("linkb"), 250, box => { for (const [k, t] of KINDS) { const c = choice({ label: t, run: () => { stopLink(); link = { kind: k, from: "" }; G.linking = true; say(`${t}: click the source`); G.paint(); buttons(); } }); c.dataset.k = k; c.prepend(sample(k)); box.append(c); } }); };
  el("legendb").onclick = () => { if (legendBox) { legendBox.remove(); legendBox = null; } else { legendBox = legend(); el("build").append(legendBox); } el("legendb").classList.toggle("on", !!legendBox); };
  el("talksend").onclick = () => void send(); el("talksay").onkeydown = e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); void send(); } };
  addEventListener("keydown", e => { if (el("skillpage").hidden) return; const t = e.target as HTMLElement, typing = /INPUT|TEXTAREA|SELECT/.test(t.tagName) || t.isContentEditable; if (e.key === "Escape" && link) { stopLink(); say(""); G.paint(); buttons(); } if (e.key === "Delete" && !typing && !t.closest("dialog, .menu")) remove(); });
}
