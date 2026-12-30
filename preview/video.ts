// The page of a video: its skill's workflow runs here. The materials and the details of what is chosen on the left, the picture in the middle,
// the chat on the right (the run's lines stand between the lines of the chat), the timeline, and the workflow with its states.
import { make, menu, choice } from "./menu.js";
import { write, toEnd } from "./chat.js";
import * as player from "./player.js";
import { clock } from "./composer.js";
import type { Mention } from "./composer.js";
import { credits } from "./credits.js";
import { SAYS } from "./list.js";
import { Graph, isUpdate, insideOf, stackOf, stackRows, assignedOf, modelName, helpersOf, modelOf, ofSeats, resOf, agentOf, makerOf, givesOf, stateOf, resState, stepsOf, spentOf, waiting, legend, wordOf, whose, questionsOf, readsOf, offIn, AGENT_SAYS, RES_SAYS } from "./graph.js";
import type { Skill, Agent, Res, Run, Ask, Question, Request } from "./graph.js";


type Post = (what: string, body: object) => Promise<any | null>;
type Material = { id: string; name: string; length?: number; gone?: boolean };
type Video = { video: { name: string; title: string; skill: string; branch: string }; skill: Skill; run: Run; materials: { variable: Material[]; fixed: { name: string; agent: string; count: number }[]; needs?: Need[] } };
type Need = { id: string; need: string; kind: string; from: number; to: number; agent?: string; for?: string; state: "missing" | "searching" | "found" | "none" | "out"; file?: string; site?: string; page?: string; title?: string; why: string };
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
let post: Post, note: (t: string) => void, V: Video | null = null, G: Graph, name = "", sel = "", at: number | null = null, follow = true, picked = false, turn = 0, legendBox: HTMLElement | null = null, round = 0, runs = 0;
const said = new Map<string, HTMLElement>(), papers = new Map<string, string>();
export const shown = () => name;
/** how many things wait for the owner */
export const waits = () => V ? V.run.now.waits.length : 0;

// ---------- opening, and the news of the run ----------
export async function open(n: string) {
  const mine = ++round; if (n !== name) { V = null; sel = ""; at = null; reach = ""; G.sel = ""; G.run = null; G.set(null); wipe(); papers.clear(); tab("mat"); } name = n; const seen = runs;
  let v: Video | null = null; try { const r = await fetch(`/flow/video?name=${encodeURIComponent(n)}`); if (r.ok) v = await r.json(); } catch { note("The app does not answer"); } if (mine !== round) return;
  if (v && V && runs !== seen) v.run = V.run; const first = !V; V = v; document.body.classList.toggle("noflow", !v); if (!v) { all(); return; } G.run = v.run; G.set(v.skill); if (first) G.home(); materials(); all(); if (first) { const w = v.run.now.state === "new" ? "" : waiting(v.run).find(x => x !== "hold"), a = v.skill.agents.find(x => stateOf(v!.run, x) === "working"); if (w) select(w); else if (a) G.show(a.id, true); }
}
/** the run as it is now */
export function news(video: string, r: Run) {
  if (video !== name || !V) return; const was = V.run, s = V.skill; V.run = r; runs++; G.paint(r); status(); says(); reaches(); if (["finder", "side", "animation", "effects", "words", "stickers"].some(i => { const a = agentOf(s, i); return a && JSON.stringify(stepsOf(r, a).map(k => [k.state, k.now])) !== JSON.stringify(stepsOf(was, a).map(k => [k.state, k.now])); })) void needs();
  const typing = writes(), gone = (x: string, st: string) => resState(r, x).state === st && resState(was, x).state !== st;
  const stop = s.resources.find(x => gone(x.id, "approval")), give = s.resources.find(x => gone(x.id, "give")), broke = s.agents.find(a => ["failed", "asked", "held"].includes(stateOf(r, a)) && stateOf(was, a) !== stateOf(r, a) && !stepsOf(r, a).some(k => k.waits?.for === "request"));
  const starts = s.agents.find(a => stepsOf(r, a).some((k, i) => k.state === "working" && stepsOf(was, a)[i].state !== "working")), end = r.state === "finished" && was.state !== "finished" ? [...s.resources].reverse().find(x => x.type === "made" && (ofSeats(s) ? x.kind === "video" : !s.agents.some(a => a.reads.includes(x.id)))) : undefined, go = stop ?? broke ?? end;
  const made = s.resources.some(x => plays(x) && (resState(r, x.id).at ?? 0) > (resState(was, x.id).at ?? 0));      // something new is to be seen or heard: the preview shows it, unless he is looking at something of his own choice
  if (!go && made && !picked && !typing && sel) select("", false, false);
  if (go && !typing) { select(go.id, false, false); if (follow) G.show(go.id, true); } else if (give && !typing) { tab("mat"); if (follow) G.show(give.id, true); } else if (starts && follow && !typing && !stop) G.show(starts.id, true);
  if (!sel && made) void paper();
  if (sel) { const q = JSON.stringify(pick(r)); if (q !== JSON.stringify(pick(was))) details(); void paper(); }
}
/** what of a run the details of the chosen thing show */
const pick = (r: Run) => { const a = V && agentOf(V.skill, sel), k = V && !a && stackOf(V.skill, sel); if (k) return k.agents.map(x => [stateOf(r, x), spentOf(r, x), r.assigned?.[x.id]]); return a ? [stateOf(r, a), wordOf(V!.skill, r, a), spentOf(r, a), stepsOf(r, a).map((s, i) => [s.error, s.expected, s.over, s.waits, s.state, r.inside?.[`${a.id}.${i}`]]), r.assigned?.[a.id], questionsOf(r, a), asksOf(r, a), r.hold, r.state === "parked", offIn(r, a.id), givesOf(a).map(g => resState(r, g).state)] : [resState(r, sel), r.requests, r.state === "parked", offIn(r, sel)]; };
/** the requests an agent made, and those it was asked */
const asksOf = (r: Run, a: Agent) => (r.requests ?? []).filter(q => whose(q.step) === a.id || whose(q.to) === a.id);
/** the owner is in the middle of writing: nothing pulls the page away from under his hands */
const writes = () => { const s = el("say"); return document.activeElement === s && !!s.textContent!.replace(/\u200b/g, "").trim() || !!document.activeElement?.closest("#det textarea, #det input, #reach input, #lines .said input"); };
/** the skill was changed: the video shows it as it is now */
export function changed(skill: string) { if (V?.video.skill === skill) void open(name); }
function all() { status(); details(); says(); target(); void paper(); }

// ---------- run, stop, what waits ----------
const needed = () => V ? V.skill.resources.filter(r => r.type === "variable" && !r.asked_by && resState(V!.run, r.id).state === "empty") : [];
function status() {
  if (!V) return; const { skill: s, run: r } = V, w = s.agents.filter(a => stateOf(r, a) === "working").map(a => a.name), n = r.now.waits.length, st = r.now.state, also = n ? ` · waits for you: ${n}` : "", need = needed(), b = el<HTMLButtonElement>("run"), f = el<HTMLButtonElement>("fstatus"), on = r.now.can_stop;
  b.textContent = on ? "■ Stop" : r.state === "parked" || r.state === "stopped" ? "▶ Go on" : "▶ Start"; b.disabled = !on && r.state !== "parked" && (need.length > 0 || !!r.wrong || r.state === "finished" || !s.agents.length); f.classList.toggle("call", n > 0); f.disabled = !n;
  f.title = r.wrong ?? r.parked?.why ?? ""; f.textContent = r.wrong ? r.wrong : st === "parked" ? `Resting${r.parked?.why ? `: ${r.parked.why}` : ""}${also}` : !s.agents.length ? "No agents" : need.length && st !== "finished" ? `Needs ${need.map(x => x.name).join(", ")}` : st === "waits" ? `Waits for you${n ? `: ${n}` : ""}${w.length ? ` · working: ${w.join(", ")}` : ""}` : st === "working" ? `Working${w.length ? `: ${w.join(", ")}` : ""}${also}` : `${SAYS[st].charAt(0).toUpperCase()}${SAYS[st].slice(1)}${also}`;
  el("fcredits").textContent = r.credits ? credits(r.credits) : ""; const e = r.expected; el("fexpect").textContent = !s.agents.length || !e ? "" : e.credits === null ? r.state === "new" ? "expected: unknown" : "" : `expected ${credits(e.credits)}${e.seconds ? ` · ${clock(e.seconds)}` : ""}${e.unknown ? ` · ${e.unknown} ${e.unknown === 1 ? "step" : "steps"} unknown` : ""}`;
  const Q = r.questions ?? [], g = Q.filter(q => ["guess", "open"].includes(q.state)).length; el("decided").textContent = `Decisions ${Q.filter(q => q.state === "answered").length}${g ? ` · ${g} open` : ""}`; const word = el<HTMLInputElement>("word"); word.hidden = r.state !== "finished"; if (document.activeElement !== word) word.value = r.word ?? "";
  el("notes").textContent = `Notes ${r.notes.filter(x => x.open).length}`;
}
const act = (what: string, body: object = {}) => { if (what === "approve" && !writes()) { picked = false; select("", false, false); } return acts(what, body); };      // after his yes the preview goes back to the video
const acts = (what: string, body: object = {}) => post(`flow/video/${what}`, { video: name, ...body });

// ---------- choosing ----------
export function select(id: string, keep = false, mine = true) { if (!V) return; picked = mine && !!id; if (id !== sel) reach = "video"; sel = id; G.sel = id; if (!keep) at = null; if (id) tab("det"); G.paint(); details(); target(); void paper(); }
/** the resource a note goes to, when something is chosen */
function on(): Res | null { if (!V || !sel) return null; const r = resOf(V.skill, sel); if (r) return r; const a = agentOf(V.skill, sel); return a ? givesOf(a).map(g => resOf(V!.skill, g)!).find(g => ["ready", "approval"].includes(resState(V!.run, g.id).state)) ?? resOf(V.skill, givesOf(a)[0]) ?? null : null; }
const SEEN = ["video", "change", "sound"], moving = (r: Res | null) => !!r && SEEN.includes(r.kind) && !!V && !!makerOf(V.skill, r.id);
function target() { const r = on(), a = V && sel ? agentOf(V.skill, sel) ?? makerOf(V.skill, sel) : undefined; el("who").textContent = a?.name ?? (r ? r.name : "Video"); el("say").dataset.placeholder = !sel ? "Write to the video" : r && V && makerOf(V.skill, r.id) ? `Your note on ${r.name}${at !== null && moving(r) ? ` at ${clock(at)}` : ""}` : `Write to ${a?.name ?? "the video"}`; reaches(); }
// how far a note goes: this video, unless he says otherwise at that moment
const REACH: [string, string][] = [["video", "This video"], ["when", "Videos like this"], ["fits", "Where it fits"], ["always", "Always"]]; let reach = "";
function reaches() {
  const r = on(), box = el("reach"), show = !!V && !!r && !!makerOf(V.skill, r.id) && ["ready", "approval"].includes(resState(V.run, r.id).state); box.hidden = !show; if (!show) return; reach ||= "video";
  for (const b of box.querySelectorAll<HTMLElement>("button")) { b.classList.toggle("on", b.dataset.reach === reach); b.setAttribute("aria-pressed", String(b.dataset.reach === reach)); } el("rwhen").hidden = reach !== "when"; el("rwhy").hidden = reach === "video"; if (reach === "video") for (const i of ["rwhen", "rwhy"]) el<HTMLInputElement>(i).value = "";
}
/** a click on the timeline is a moment for the note; with nothing chosen it chooses the newest change */
export function pointed() {
  if (!V || !player.plan) return; at = Math.round(player.now().at * 10) / 10; if (!moving(resOf(V.skill, sel) ?? null)) { const L = V.skill.resources.filter(r => moving(r) && resState(V!.run, r.id).v > 0).sort((a, b) => a.x - b.x), last = L[L.length - 1]; if (last) { select(last.id, true); return; } } target(); void paper();
}
/** a message while something of the workflow is chosen is a note on it. true: it was taken as one, or refused with a reason */
export async function noted(text: string, mentions: Mention[]): Promise<{ mine: boolean; ok: boolean }> {
  const r = on(); if (!V || !r) return { mine: false, ok: false }; if (!makerOf(V.skill, r.id)) return { mine: false, ok: false };
  if (!["ready", "approval"].includes(resState(V.run, r.id).state)) { note(`${r.name}: ${RES_SAYS[resState(V.run, r.id).state]}`); return { mine: true, ok: false }; }
  const words = text.replace(/\[(\d+)\]/g, (_, n) => { const m = mentions[Number(n) - 1]; return !m ? "" : m.id && m.id !== m.label ? `${m.label} (${m.id})` : m.label; }).trim(), when = mentions.find(m => m.at !== undefined)?.at ?? (moving(r) ? at : null);
  const far = reach || "video", ok = !!await act("note", { on: r.id, at: when, text: words, reach: far, ...(far === "when" ? { when: el<HTMLInputElement>("rwhen").value.trim() } : {}), ...(far !== "video" ? { reason: el<HTMLInputElement>("rwhy").value.trim() } : {}) }); if (ok) { reach = "video"; reaches(); } return { mine: true, ok };
}
function tab(t: string) { for (const b of document.querySelectorAll<HTMLElement>("#left .tabs button")) b.classList.toggle("on", b.dataset.tab === t); el("mat").hidden = t !== "mat"; el("det").hidden = t !== "det"; }

// ---------- the materials ----------
const long = (m: Material) => typeof m.length === "number" && m.length > 0 ? clock(m.length) : "";
function materials() {
  if (!V) return; const M = V.materials, box = el("mat"), imp = make("button", "import", "Import..."); imp.onclick = () => void bring(); box.replaceChildren(imp); if (M.variable.length) box.append(make("div", "grp", "This video (variable)"));
  for (const m of M.variable) { const d = make("div", "item"); d.draggable = true; d.dataset.material = m.id; const say = make("small", m.gone ? "missing" : "", m.gone ? "missing" : long(m)); d.append(make("i"), make("span", "cut", m.name), say); d.title = m.name; if (m.gone) { d.classList.add("gone"); d.title = `${m.name} is not where it was`; d.onclick = () => { location.hash = `files/${encodeURIComponent(V!.video.skill)}`; }; } d.ondragstart = e => { e.dataTransfer!.setData("text/material", m.id); e.dataTransfer!.effectAllowed = "copy"; }; d.ondblclick = () => { const r = wants(); if (r) void give(r.id, m.id); }; box.append(d); }
  box.append(notThere(M.needs ?? []));
  if (M.fixed.length) box.append(make("div", "grp", "In the project (fixed)")); for (const f of M.fixed) { const d = make("div", "item fixed"); d.append(make("i"), make("span", "cut", f.count > 1 ? `${f.name} (${f.count})` : f.name), make("small", "", f.agent)); box.append(d); }
}
// ---------- what the video needs and the project does not have ----------
const SIGN: Record<Need["state"], string> = { missing: "Missing", searching: "Looking for it...", found: "Found", none: "Nothing found", out: "Left out" };
/** each thing that was missing: where it is wanted, what was found for it, where that came from; and what he can do about it */
function notThere(L: Need[]) {
  const d = make("div", "needs"), open = L.filter(n => n.state !== "found" && n.state !== "out").length, t = document.querySelector<HTMLElement>("#left .tabs button[data-tab=mat]"); if (t) { t.querySelector(".mark")?.remove(); if (open) { const m = make("b", "mark", String(open)); m.title = `${open} missing`; t.append(m); } }
  if (!L.length) return d; d.append(make("div", "grp", "What was missing"));
  for (const n of L) {
    const c = make("div", `need ${n.state}`), pic = make("div", "pic"), w = make("div", "w"), s = make("div", "s"), b = make("div", "b"); c.dataset.need = n.id; const src = n.file ? `/thing?name=${encodeURIComponent(V!.video.skill)}&of=material&id=${encodeURIComponent(n.file)}` : "";
    if (src && /\.(mp4|webm|mov|m4v)$/i.test(n.file!)) { const v = make("video") as HTMLVideoElement; v.muted = v.loop = true; v.preload = "metadata"; v.src = src; c.onpointerenter = () => void v.play().catch(() => {}); c.onpointerleave = () => v.pause(); pic.append(v); } else if (src) { const i = make("img") as HTMLImageElement; i.alt = ""; i.src = src; pic.append(i); } else pic.append(make("span", "", n.state === "searching" ? "" : "?"));
    const about = make("div", "about", n.need); about.title = n.need; s.append(make("i"), make("span", "", SIGN[n.state] + (n.state === "found" ? n.site ? " at " : ", your own file" : ""))); if (n.state === "found" && n.site && /^https:\/\//.test(n.page || "")) { const a = make("a", "", n.site) as HTMLAnchorElement; a.href = n.page!; a.target = "_blank"; a.rel = "noreferrer noopener"; a.title = n.page!; s.append(a); } else if (n.site) s.append(make("span", "", n.site)); if (n.state === "none" && n.why) { const y = make("div", "why", n.why); y.title = n.why; b.append(y); }
    const go = (label: string, what: string) => { const x = make("button", "", label) as HTMLButtonElement; x.onclick = async () => { x.disabled = true; const a = await act("need", { id: n.id, what }); x.disabled = false; if (a?.materials && V) { V.materials = a.materials; materials(); } }; b.append(x); };
    if (n.state !== "searching") { go(n.state === "found" ? "Find another" : "Look for it", "again"); go("Use my own...", "own"); if (n.state !== "out") go("Leave it out", "out"); }
    w.append(make("small", "", `${clock(n.from)} to ${clock(n.to)}, ${n.kind}${n.for ? ` for ${n.for}` : ""}`), about, s, b); c.append(pic, w); d.append(c);
  } return d;
}
/** the run moved: what was missing may be found by now */
async function needs() { const mine = name, r = await fetch(`/flow/video/needs?name=${encodeURIComponent(name)}`).catch(() => null); if (!r?.ok || mine !== name || !V) return; const L = (await r.json()).needs as Need[]; if (JSON.stringify(L) === JSON.stringify(V.materials.needs ?? [])) return; V.materials.needs = L; materials(); }
/** recordings dropped from Windows on the materials or on the workflow: they are taken in, and one that is missing is given */
async function dropped(L: File[], at = "") {
  const ids: string[] = []; for (const f of L) { note(`${f.name}...`); const r = await fetch("/upload", { method: "POST", headers: { "Content-Type": "application/octet-stream", "X-Name": encodeURIComponent(f.name) }, body: f }).catch(() => null); if (r?.ok) ids.push((await r.json()).id); else { note(r ? await r.text() : `${f.name} could not be added`); return; } }
  const had = new Set(V?.materials.variable.map(m => m.id)), a = await act("add", { files: ids }); if (!a?.materials || !V) return; note(""); V.materials = a.materials; materials(); const fresh = V.materials.variable.filter(m => !had.has(m.id)).map(m => m.id), to = resOf(V.skill, at)?.type === "variable" ? at : ""; if (to && fresh.length) void give(to, fresh.length === 1 ? fresh[0] : fresh);
}
async function bring() { const a = await act("pick"); if (a?.materials && V) { V.materials = a.materials; materials(); } return a; }
/** the variable resource a recording goes to when none is named: the one that is asked for, else the first that is missing */
const wants = () => V ? V.skill.resources.find(r => resState(V!.run, r.id).state === "give") ?? needed()[0] : undefined;
async function give(resource: string, material: unknown) {
  if (!V || !await act("give", { resource, material })) return; const left = needed().filter(r => r.id !== resource); if (V.run.state === "new" && !left.length) void act("run");
}
/** the materials to choose from, one or several */
function giveMenu(from: HTMLElement, resource: string) {
  const L = new Set<string>(); let again: (() => void) | null = null; again = menu(from, 280, box => { const ok = make("button", "main", "Give") as HTMLButtonElement, row = make("div", "row"); ok.disabled = !L.size; ok.onclick = () => { from.click(); void give(resource, L.size === 1 ? [...L][0] : [...L]); };
    box.append(...(V?.materials.variable ?? []).map(m => choice({ label: m.name, about: long(m), on: L.has(m.id), run: () => { if (L.has(m.id)) L.delete(m.id); else L.add(m.id); again?.(); } }, true)), choice({ label: "Import...", run: async () => { await bring(); again?.(); } }, true)); row.append(ok); box.append(row); });
}

// ---------- the details of what is chosen ----------
const kv = (...L: ([string, ...(Node | string)[]] | null)[]) => { const d = make("div", "kv"); for (const x of L) if (x) { const c = make("div"); c.append(...x.slice(1)); d.append(make("div", "", x[0]), c); } return d; };
const tag = (id: string) => { const r = resOf(V!.skill, id), t = make("span", `tag ${r?.type ?? ""}`, r?.name ?? id); t.onclick = () => { select(id); G.show(id); }; return t; }, fixed = (f: { name: string; count: number }) => make("span", "tag fixed", f.count > 1 ? `${f.name} (${f.count})` : f.name);
const button = (t: string, f: (b: HTMLElement) => void, cls = "", off = false) => { const b = make("button", cls, t) as HTMLButtonElement; b.disabled = off; b.onclick = () => f(b); return b; };
const agentTag = (a: Agent) => { const t = make("span", "tag", a.name); t.onclick = () => { select(a.id); G.show(a.id); }; return t; };
const writeNote = () => el("say").focus();
function details() {
  const d = el("det"); if (d.contains(document.activeElement) && ["TEXTAREA", "INPUT"].includes(document.activeElement!.tagName)) return; d.replaceChildren(); const a = V && agentOf(V.skill, sel), r = V && resOf(V.skill, sel), k = V && stackOf(V.skill, sel); if (a) { if (k) d.append(button(`‹ ${k.name}`, () => { select(k.id); G.show(k.id); }, "quiet up")); ofAgent(d, a); } else if (k) d.append(h3(k.name, assignedOf(V!.run, k) === null ? `${k.agents.length} agents` : ""), stackRows(k, id => select(id), V!.run)); else if (r) ofRes(d, r); else d.append(make("div", "faint", "Nothing chosen"));
}
const h3 = (t: string, more = "") => { const h = make("h3", "", t); if (more) h.append(make("span", "", more)); return h; };
function ofAgent(d: HTMLElement, a: Agent) {
  const { skill: s, run: r, video: v } = V!, st = stateOf(r, a), works = make("ol", "works"), acts = make("div", "acts"), wrong = stepsOf(r, a).map(k => k.error).find(Boolean), sent = s.back.filter(b => b.from === a.id), S = stepsOf(r, a), took = make("div"), asks = make("div"), Q = questionsOf(r, a), hold = r.hold && r.hold.step && whose(r.hold.step) === a.id; let n = 0;
  S.forEach((k, i) => { const e = k.expected; if (!k.credits && !k.seconds && !e) return; const x = make("div", `spent${k.over ? ` over-${k.over}` : ""}`), much = (c: number, s: number) => [c ? credits(c) : "", s ? clock(s) : ""].filter(Boolean).join(" · "); x.append(make("span", "", `${S.length > 1 ? `${i + 1}. ` : ""}${much(k.credits, k.seconds) || "not yet"}`)); if (e && (e.credits || e.seconds)) x.append(make("small", "", `expected ${much(e.credits, e.seconds)}`)); if (k.over) x.append(make("b", "", "!")); const M = Object.entries(k.models ?? {}); if (M.length > 1) x.append(make("small", "", M.map(([m, c]) => `${modelName(m)} ${credits(c)}`).join(" · "))); took.append(x); });
  for (const q of asksOf(r, a)) { const mine = whose(q.step) === a.id, x = make("div", "asks"), to = resOf(s, q.on)?.name ?? "", who = agentOf(s, whose(q.step))?.name ?? ""; x.append(make("small", "", `${mine ? `asks ${q.to === "you" ? "you " : ""}for ${to}` : `${who} asks for ${to}`} · ${q.kind === "more" ? "one more thing" : "cannot do it as given"} · ${q.state === "open" ? "open" : q.state === "no" ? "no" : `done${q.v ? `, v${q.v}` : ""}`}`), make("div", "", q.text)); if (q.offer) x.append(make("div", "", `Offers: ${q.offer}`)); if (q.answer) x.append(make("div", "back", q.answer)); asks.append(x); }
  for (const k of a.steps) { if (k.after) works.append(make("li", "after", `after your approval of ${resOf(s, k.after)?.name ?? ""}`)); for (const w of k.works) { const li = make("li", "", w) as HTMLLIElement; li.value = ++n; works.append(li); } }
  const team = make("div"); a.steps.forEach((k, i) => { if (!k.inside?.length) return; if (a.steps.length > 1) team.append(make("div", "faint", `${i + 1}. ${k.works[0] ?? ""}`)); team.append(insideOf(k, r.inside?.[`${a.id}.${i}`] ?? {}, ["done", "check", "left"].includes(S[i].state), r.assigned?.[a.id])); });
  const skill = make("a", "", "Open the project") as HTMLAnchorElement; skill.href = `#skill/${encodeURIComponent(v.skill)}`; if (st === "failed") acts.append(button("Go on", () => void act("go_on", { agent: a.id }), "main")); else if (isUpdate(a) && r.state === "finished" && S[0].due?.length) acts.append(button("Update now", () => void act("again", { agent: a.id }), "main", st === "working")); if (!a.helps?.length && !isUpdate(a)) acts.append(button("Run again from here", () => void act("again", { agent: a.id }), "", !["done", "left"].includes(st))); acts.append(skill);
  d.append(h3(a.name)); if (hold) d.append(ceiling()); for (const q of Q) if (["open", "guess"].includes(q.state)) { const b = make("div", "qdet"); b.append(make("div", "qt", q.text), choices(q)); d.append(b); }
  if (isUpdate(a)) { d.append(kv(["Now", make("span", `now-${st}`, wordOf(s, r, a))], wrong ? ["Problem", wrong] : null, took.childElementCount ? ["Took", took] : null, S[0].due?.length ? ["Not updated", S[0].due.join(", ")] : null, ["Works", works]), acts); return; }
  const prog = S.map(k => k.program).filter(Boolean);
  d.append(kv(["Now", make("span", `now-${st}`, wordOf(s, r, a))], prog.length ? ["Its program", prog.join("\n")] : null, wrong ? ["Problem", wrong] : null, took.childElementCount ? ["Took", took] : null, r.off?.some(k => k.startsWith(`${a.id}?`)) ? ["Switched off", make("span", "faint", `question: ${r.off.filter(k => k.startsWith(`${a.id}?`)).map(k => k.slice(a.id.length + 1)).join(", ")}`)] : null, asks.childElementCount ? ["Requests", asks] : null, ...Q.filter(q => q.state === "answered").map(q => ["Decided", `${q.text} ${q.answer}`] as [string, string]),
    ["Kind", a.kind === "crew" ? `Crew of subagents · ${modelName(a.model)}${a.crew?.size ? ` · ${a.crew.size}` : ""}` : a.kind === "tool" ? modelOf(a) : a.wants ? a.rests ? `${a.wants}. Not used until you have it` : a.wants : `One model · ${modelName(a.model)}${helpersOf(a) ? ` · ${helpersOf(a)}` : ""}`], a.kind === "crew" && a.crew?.rule ? ["Rules of assigning", a.crew.rule] : null, ...(a.helps?.length ? [["Sent by", ...a.helps.map(i => agentTag(agentOf(s, i)!))] as [string, ...Node[]]] : [["Reads", ...readsOf(a).map(tag), ...a.fixed.map(fixed)] as [string, ...Node[]]]), s.agents.some(x => x.helps?.includes(a.id)) ? ["Can send", ...s.agents.filter(x => x.helps?.includes(a.id)).map(agentTag)] : null, a.always.length ? ["Always gets", ...a.always.map(tag)] : null, ["Works", works], team.childElementCount ? ["Inside", team] : null, a.helps?.length ? null : ["Gives", ...givesOf(a).map(tag)],
    a.finds ? ["When it finds a problem", a.finds === "send_back" ? `Sends it back${sent.length ? `: ${sent.map(b => agentOf(s, b.to)?.name).join(", ")}` : ""}` : "Tells you"] : null, ["When it breaks", a.breaks === "stop" ? "Stops at once" : "Tries once more, then stops"]), acts);
}
function ofRes(d: HTMLElement, x: Res) {
  const { skill: s, run: r } = V!, q = resState(r, x.id), m = makerOf(s, x.id), asked = r.requests?.find(k => k.state === "open" && k.on === x.id && k.to === "you"), readers = s.agents.filter(a => !a.hidden && readsOf(a).includes(x.id) || a.steps.some(k => k.after === x.id)), notes = make("div"), acts = make("div", "acts"), agent = agentTag;
  for (const n of q.notes) notes.append(make("div", "", `v${n.v}${n.at !== null && n.at !== undefined ? ` · ${clock(n.at)}` : ""}: ${n.text}`)); if (!q.notes.length) notes.append(make("span", "faint", "none"));
  if (q.state === "approval") acts.append(button("Approve", () => void act("approve", { resource: x.id }), "main")); if (m) acts.append(button("Give feedback", writeNote, "", !["ready", "approval"].includes(q.state)));
  const mine = x.type === "variable" && ["empty", "give"].includes(q.state), words = mine && x.kind === "text" ? make("textarea", "words") as HTMLTextAreaElement : null;
  if (words) { words.rows = 6; words.setAttribute("aria-label", x.name); acts.append(button("Give", () => { if (words.value.trim()) { const t = words.value.trim(); words.blur(); void give(x.id, { text: t }); } }, "main")); } else if (mine && (q.state === "give" || !x.asked_by)) acts.append(button("Choose...", b => giveMenu(b, x.id), "main")); if (mine && q.state === "give") acts.append(button("Go without", () => void give(x.id, null)));
  d.append(h3(x.name, q.v > 1 ? `v${q.v}` : ""), kv(["Now", make("span", `now-${q.state}`, q.state === "empty" && !m ? "not given yet" : RES_SAYS[q.state])], asked ? ["Asked for", `${agentOf(s, whose(asked.step))?.name ?? ""}: ${asked.text}`] : null, ["Type", `${x.type === "variable" ? "Variable: you give it" : "Made in the workflow"} · ${x.kind}`], x.about ? ["What it is", x.about] : null, ["Made by", m ? agent(m) : "you"], ["Read by", ...(readers.length ? readers.map(agent) : ["nobody: a result"])], x.gate ? ["Gate", offIn(r, x.id) ? "Switched off" : "Stops for your approval"] : x.asked_by && offIn(r, x.id) ? ["Request", "Switched off"] : null, m ? ["Your notes", notes] : null)); if (words) d.append(words); if (["approval", "give"].includes(q.state)) acts.append(later()); d.append(acts);
}

// ---------- the preview: the video, or the words of what is chosen ----------
const WORDS = ["text", "list", "log"];
async function text(id: string, v: number) { const k = `${id}/${v}`; if (!papers.has(k)) { const mine = name; try { const r = await fetch(`/flow/video/resource?name=${encodeURIComponent(name)}&id=${encodeURIComponent(id)}&v=${v}`); if (!r.ok) return null; const t = String((await r.json()).text ?? ""); if (mine === name) papers.set(k, t); return t; } catch { return null; } } return papers.get(k)!; }
/** what a resource holds beside its words: films and pictures, in their order */
async function files(id: string, v: number): Promise<string[]> { try { const r = await fetch(`/flow/video/resource?name=${encodeURIComponent(name)}&id=${encodeURIComponent(id)}&v=${v}`); return r.ok ? (await r.json()).files ?? [] : []; } catch { return []; } }
function seen(f: string, src: string) { const e = f === "video" ? document.createElement("video") : f === "sound" ? document.createElement("audio") : document.createElement("img"); if (e instanceof HTMLMediaElement) { e.controls = true; e.preload = "metadata"; } e.src = src; return e; }
/** the preview was drawn anew */
export const redrawn = () => void paper();
/** the page is left: nothing goes on playing behind another one */
export const leave = () => document.querySelectorAll<HTMLMediaElement>("#paper video, #paper audio").forEach(e => e.pause());
/** what is seen or heard of the video while it is made: the voice, the cut, each change, the whole video */
const plays = (r: Res) => r.type === "made" && (r.kind === "video" || !!V && ofSeats(V.skill) && (r.kind === "change" || r.kind === "sound" || !!r.holds?.length));
/** with nothing chosen: the newest of them. So the preview grows with the work */
function newest() { if (!V) return undefined; let best: Res | undefined, t = -1; for (const x of V.skill.resources) if (plays(x)) { const q = resState(V.run, x.id), n = q.v ? q.at ?? 0 : -1; if (n > t || n === t && n >= 0) { best = x; t = n; } } return best; }
/** the player in the preview goes on where the last one stood; while it plays, a newer film waits for the pause */
function playing() { return [...document.querySelectorAll<HTMLMediaElement>("#paper video, #paper audio")].find(e => !e.paused && !e.ended); }
async function paper() {
  const bare = !el("empty").hidden, box = el("paper"), what = el("pwhat"), hide = () => { document.body.classList.remove("reading", "filmed"); box.hidden = true; box.dataset.of = ""; box.querySelectorAll<HTMLMediaElement>("video, audio").forEach(e => e.pause()); };
  const s = V?.skill, chosen = s && resOf(s, sel), a = s && agentOf(s, sel), mine_ = a && V ? givesOf(a).map(g => resOf(V!.skill, g)).find(x => x && ofSeats(V!.skill) && plays(x) && resState(V!.run, x.id).v > 0) : undefined, r = chosen ?? mine_ ?? (bare ? newest() : undefined), q = r && V && resState(V.run, r.id), film = !!r && plays(r) && bare;
  what.textContent = r && q && (q.v || WORDS.includes(r.kind)) ? `${!chosen && !a && ["change", "text"].includes(r.kind) ? "The video so far · " : ""}${r.name}${q.v > 1 ? ` v${q.v}` : ""}` : "";
  if (!r || !q || !q.v || !(film || WORDS.includes(r.kind))) { hide(); return; }
  document.body.classList.add("reading"); document.body.classList.toggle("filmed", film); const words = !film || !!chosen && r.kind !== "change" && r.kind !== "video" || r.kind === "sound", k = `${name}/${r.id}/${q.v}/${words}`; if (box.dataset.of === k) { box.hidden = false; return; }
  const on = !chosen && playing(); if (on && box.dataset.of) { on.addEventListener("pause", () => void paper(), { once: true }); return; }
  const now_ = sel, of = name, made = await files(r.id, q.v), src = (n: number) => `/made?name=${encodeURIComponent(name)}&id=${encodeURIComponent(r.id)}&v=${q.v}&n=${n}`; if (now_ !== sel || of !== name || !V) return;
  const [now, was] = words ? await Promise.all([text(r.id, q.v), q.v > 1 && makerOf(V.skill, r.id) ? text(r.id, q.v - 1) : null]) : ["", null]; if (now_ !== sel || of !== name || !V) return; const before = box.querySelector<HTMLMediaElement>("video")?.currentTime ?? 0;
  const old = was === null ? null : new Set(was.split("\n").map(l => l.trim())), pics = r.type === "made" ? made.map((f, i) => seen(f, src(i))) : [], first = film || r.kind === "log", player_ = pics.find(e => e instanceof HTMLMediaElement) as HTMLMediaElement | undefined;
  if (player_) { if (before && player_ instanceof HTMLVideoElement) player_.addEventListener("loadedmetadata", () => { player_.currentTime = Math.min(before, player_.duration - .05); }, { once: true }); for (const e of ["pause", "seeked"]) player_.addEventListener(e, () => { if (sel === r.id || a && sel === a.id) { at = Math.round(player_.currentTime * 10) / 10; target(); } }); }
  box.dataset.of = k; box.hidden = false; box.scrollTop = 0; box.classList.toggle("seen", film && !words); box.classList.toggle("both", film && words);
  box.replaceChildren(...(first ? pics : []), ...(!words ? [] : now === null ? [make("div", "faint", "Cannot be read")] : now.split("\n").map(l => { const h = /^(#+)\s+(.*)/.exec(l), b = /^\s*[-*]\s+(.*)/.exec(l), p = make("div", `p${h ? " h" : b ? " b" : ""}${old && l.trim() && !old.has(l.trim()) ? " new" : ""}`, (h ? h[2] : b ? b[1] : l).replace(/\*\*/g, "")); return p; })), ...(first ? [] : pics));
}

// ---------- what the run says, in the chat ----------
export function wipe() { for (const e of said.values()) e.remove(); said.clear(); }
/** the lines that are not in the chat yet; the buttons of what is answered go quiet */
export function says() {
  if (!V) return; const L = V.run.says, box = el("lines"), log = el("log"), low = log.scrollHeight - log.scrollTop - log.clientHeight < 80; let fresh = false; if (L.length) el("hello").hidden = true; for (const [id, e] of said) if (!L.some(l => l.id === id)) { e.remove(); said.delete(id); }
  for (const l of L) {
    let e = said.get(l.id); if (!e || !e.isConnected) { const you = l.who === "you", t = make("div", "t"); e = make("div", `line said${you ? " you" : ""}`); e.dataset.say = l.id; if (!you) e.append(make("div", "w", l.who)); write(t, l.text); e.append(t); box.append(e); said.set(l.id, e); fresh = true; }
    if (!l.ask) continue; const q = l.ask.kind === "question" ? V.run.questions?.find(x => x.id === l.ask!.question) : undefined, k = JSON.stringify([l.done, q, l.ask.kind === "ceiling" && !l.done ? V.run.hold : 0]), old = e.querySelector<HTMLElement>(".ans"); if (old && (old.dataset.k === k || (old.contains(document.activeElement) && document.activeElement!.tagName === "INPUT" && !l.done && (!q || ["open", "guess"].includes(q.state))))) continue;
    const now = answers(l.ask, l.text, l.done, q); now.dataset.k = k; if (old) old.replaceWith(now); else e.append(now);
  } if (fresh && low) toEnd();
}
/** the whole video rests, with his reason; everything stays */
function later() { const b = make("button", "later", "Rest this video"); b.onclick = () => menu(b, 260, box => { const i = make("input") as HTMLInputElement, ok = make("button", "main", "Rest this video"), row = make("div", "row"), go = () => { b.click(); void act("park", { text: i.value.trim() }); }; i.placeholder = "Because..."; i.maxLength = 200; i.setAttribute("aria-label", "Reason"); i.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); go(); } }; ok.onclick = go; row.append(ok); box.append(i, row); setTimeout(() => i.focus()); }); return b; }
/** room for his own words */
function own(label: string, go: (text: string) => void) { const f = make("div", "own"), i = make("input") as HTMLInputElement, b = make("button", "", "Answer") as HTMLButtonElement, send = () => { const t = i.value.trim(); if (t) { i.blur(); go(t); } }; i.placeholder = label; i.setAttribute("aria-label", label); b.disabled = true; i.oninput = () => { b.disabled = !i.value.trim(); }; i.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); send(); } }; b.onclick = send; f.append(i, b); return f; }
/** the choices of a question, the agent's guess marked, his own words, and the rest of the whole video */
function choices(q: Question) {
  const box = make("div", "qbox"), open = ["open", "guess"].includes(q.state); q.choices.forEach((c, i) => { const b = make("button", `opt${q.state === "answered" && q.answer === c ? " on" : ""}`, c) as HTMLButtonElement; if (c === q.guess) b.append(make("small", "", "its guess")); b.disabled = !open; b.onclick = () => void act("answer", { id: q.id, choice: i, text: "" }); box.append(b); });
  if (open) { box.append(own("In your own words", t => void act("answer", { id: q.id, choice: null, text: t }))); if (!q.choices.some(c => /^not now/i.test(c))) box.append(later()); } else if (q.state === "answered" && !q.choices.includes(q.answer)) box.append(make("div", "mine", q.answer)); return box;
}
/** at the ceiling: what it cost, what is done and what is missing */
function ceiling() {
  const h = V?.run.hold, box = make("div", "hold"), b = make("div", "bs"); if (h) box.append(kv(["Ceiling", `${credits(h.credits)} of ${Math.round(h.limit).toLocaleString("en-US")}${h.why === "video" ? ", the whole video" : ""}`], h.done.length ? ["Done", h.done.join(", ")] : null, h.missing.length ? ["Missing", h.missing.join(", ")] : null));
  b.append(button("Go on", () => void act("go_on"), "main"), button("Leave the rest", () => void act("leave")), later()); box.append(b); return box;
}
function answers(k: Ask, text: string, done: boolean, q?: Question) {
  const b = make("div", "bs"), res = k.resource ?? "", x = V && resOf(V.skill, res), out = make("div", "ans"), quiet = () => { if (done) for (const y of out.querySelectorAll<HTMLButtonElement | HTMLInputElement>("button, input")) y.disabled = true; return out; };
  if (k.kind === "question") { if (q) { if (!text.includes(q.text)) out.append(make("div", "qt", q.text)); out.append(choices(q)); } return out; }
  if (k.kind === "ceiling") { if (done) { b.append(button("Go on", () => {}, "main"), button("Leave the rest", () => {})); out.append(b); } else out.append(ceiling()); return quiet(); }
  if (k.kind === "approve") b.append(button("Approve", () => void act("approve", { resource: res }), "main"), button("Give feedback", () => { select(res); writeNote(); }));
  else if (k.kind === "give") b.append(x?.kind === "text" ? button("Write it", () => { select(res); el("det").querySelector("textarea")?.focus(); }, "main") : button("Choose...", e => giveMenu(e, res), "main"), button("Go without", () => void give(res, null)));
  else b.append(button("Go on", () => void act("go_on", { agent: k.agent }), "main"));
  out.append(b); if (k.request) { const r = V?.run.requests?.find(y => y.id === k.request); if (r && !text.includes(r.text)) out.prepend(make("div", "qt", r.text)); if (!done) out.append(own("In your own words", t => void act("answer", { id: k.request, choice: null, text: t }))); } if (!done) out.append(later()); return quiet();
}

export function start(p: Post, n: (t: string) => void) {
  post = p; note = n; const view = el("vview"); G = new Graph(view, el("vmini"), false); G.onPick = id => select(id); const pan = () => { if (follow && V?.run.state === "running") { follow = false; el("follow").classList.remove("on"); } }; G.onPan = pan;
  view.addEventListener("dragover", e => { if (e.dataTransfer?.types.includes("text/material")) { e.preventDefault(); view.classList.add("over"); } }); view.addEventListener("dragleave", () => view.classList.remove("over"));
  view.addEventListener("drop", e => { const m = e.dataTransfer?.getData("text/material"); view.classList.remove("over"); if (!m || !V) return; e.preventDefault(); const x = resOf(V.skill, G.at(e.clientX, e.clientY)), r = x?.type === "variable" ? x : wants(); if (r) void give(r.id, m); });
  for (const [box, on] of [[el("left"), false], [view, true]] as [HTMLElement, boolean][]) box.addEventListener("drop", e => { const L = [...(e.dataTransfer?.files ?? [])]; if (!L.length || !V) return; e.preventDefault(); void dropped(L, on ? G.at(e.clientX, e.clientY) || (wants()?.id ?? "") : ""); });
  el("run").onclick = () => void act(V?.run.now.can_stop ? "stop" : "run"); el("fstatus").onclick = () => { if (!V) return; const L = waiting(V.run); if (!L.length) return; const id = L[turn++ % L.length]; if (id === "hold") { [...document.querySelectorAll("#lines .hold")].pop()?.scrollIntoView({ block: "nearest" }); return; } select(id); G.show(id, true); };
  el("follow").onclick = () => { follow = !follow; el("follow").classList.toggle("on", follow); if (follow && V) { const a = V.skill.agents.find(x => stateOf(V!.run, x) === "working"); if (a) G.show(a.id, true); } };
  el("flegend").onclick = () => { if (legendBox) { legendBox.remove(); legendBox = null; } else { legendBox = legend(V?.skill); el("flow").append(legendBox); } el("flegend").classList.toggle("on", !!legendBox); };
  for (const [k, t] of REACH) { const b = make("button", "", t); b.dataset.reach = k; b.onclick = () => { reach = k; reaches(); }; el("reach").querySelector(".segs")!.append(b); } for (const i of ["rwhen", "rwhy"]) el(i).onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); writeNote(); } };
  { const w = el<HTMLInputElement>("word"); w.onkeydown = e => { if (e.key === "Enter") w.blur(); }; w.onchange = () => void act("word", { text: w.value.trim() }); }
  el("decided").onclick = () => { if (V) menu(el("decided"), 380, box => {
    const { skill: s, run: r } = V!, Q = r.questions ?? [], who = (x: string) => agentOf(s, whose(x))?.name ?? "", goto = (step: string) => { const a = whose(step); select(a); G.show(a, true); }, part = (t: string, L: HTMLElement[]) => { if (L.length) box.append(make("div", "caption", t), ...L); };
    part("Decisions", Q.filter(q => q.state === "answered").map(q => choice({ label: q.answer, about: `${who(q.step)}: ${q.text}`, run: () => goto(q.step) }))); part("Open guesses", Q.filter(q => q.state === "guess").map(q => choice({ label: q.guess ?? "", about: `${who(q.step)}: ${q.text}`, tag: "guess", run: () => goto(q.step) }))); part("Open questions", Q.filter(q => q.state === "open").map(q => choice({ label: q.text, about: who(q.step), tag: "waits", run: () => goto(q.step) })));
    part("Requests", (r.requests ?? []).map((q: Request) => choice({ label: q.text, about: `${who(q.step)} > ${resOf(s, q.on)?.name ?? ""}${q.answer ? `: ${q.answer}` : ""}`, tag: q.state === "done" ? "" : q.state, run: () => goto(q.step) }))); if (!box.childElementCount) box.append(make("p", "", "None")); }); };
  el("notes").onclick = () => { if (V) menu(el("notes"), 340, box => { const N = [...V!.run.notes].reverse(); box.append(make("div", "caption", "Notes"), ...(N.length ? N.map(x => choice({ label: x.text, about: `${resOf(V!.skill, x.on)?.name ?? ""}${x.at !== null && x.at !== undefined ? ` · ${clock(x.at)}` : ""}`, hint: x.reach && x.reach !== "video" ? REACH.find(y => y[0] === x.reach)?.[1] ?? "" : "", tag: x.open ? "open" : "", run: () => { select(x.on); G.show(x.on, true); } })) : [make("p", "", "None")])); }); };
  el("chatfull").onclick = () => { const on = document.body.classList.toggle("chatfull"); el("chatfull").classList.toggle("on", on); }; for (const b of document.querySelectorAll<HTMLElement>("#left .tabs button")) b.onclick = () => tab(b.dataset.tab!);
  el("strip").addEventListener("pointerup", () => setTimeout(pointed));
}

