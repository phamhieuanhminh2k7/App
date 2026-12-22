// The page of a video: its skill's workflow runs here. The materials and the details of what is chosen on the left, the picture in the middle,
// the chat on the right (the run's lines stand between the lines of the chat), the timeline, and the workflow with its states.
import { make, menu, choice } from "./menu.js";
import { write, toEnd } from "./chat.js";
import * as player from "./player.js";
import { clock } from "./composer.js";
import type { Mention } from "./composer.js";
import { credits } from "./credits.js";
import { Graph, modelName, resOf, agentOf, makerOf, givesOf, stateOf, resState, stepsOf, spentOf, waiting, legend, AGENT_SAYS, RES_SAYS } from "./graph.js";
import type { Skill, Agent, Res, Run, Ask } from "./graph.js";


type Post = (what: string, body: object) => Promise<any | null>;
type Material = { id: string; name: string; length?: number };
type Video = { video: { name: string; title: string; skill: string; branch: string }; skill: Skill; run: Run; materials: { variable: Material[]; fixed: { name: string; agent: string; count: number }[] } };
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
let post: Post, note: (t: string) => void, V: Video | null = null, G: Graph, name = "", sel = "", at: number | null = null, follow = true, turn = 0, legendBox: HTMLElement | null = null, round = 0, runs = 0;
const said = new Map<string, HTMLElement>(), papers = new Map<string, string>();
export const shown = () => name;
/** how many things wait for the owner */
export const waits = () => V ? waiting(V.skill, V.run).length : 0;

// ---------- opening, and the news of the run ----------
export async function open(n: string) {
  const mine = ++round; if (n !== name) { V = null; sel = ""; at = null; G.sel = ""; G.run = null; G.set(null); wipe(); papers.clear(); tab("mat"); } name = n; const seen = runs;
  let v: Video | null = null; try { const r = await fetch(`/flow/video?name=${encodeURIComponent(n)}`); if (r.ok) v = await r.json(); } catch { note("The app does not answer"); } if (mine !== round) return;
  if (v && V && runs !== seen) v.run = V.run; const first = !V; V = v; document.body.classList.toggle("noflow", !v); if (!v) { all(); return; } G.run = v.run; G.set(v.skill); if (first) G.home(); materials(); all(); if (first) { const w = waiting(v.skill, v.run)[0], a = v.skill.agents.find(x => stateOf(v!.run, x) === "working"); if (w) select(w); else if (a) G.show(a.id, true); }
}
/** the run as it is now */
export function news(video: string, r: Run) {
  if (video !== name || !V) return; const was = V.run, s = V.skill; V.run = r; runs++; G.paint(r); status(); says();
  const typing = writes(), gone = (x: string, st: string) => resState(r, x).state === st && resState(was, x).state !== st;
  const stop = s.resources.find(x => gone(x.id, "approval")), give = s.resources.find(x => gone(x.id, "give")), broke = s.agents.find(a => stateOf(r, a) === "failed" && stateOf(was, a) !== "failed");
  const starts = s.agents.find(a => stepsOf(r, a).some((k, i) => k.state === "working" && stepsOf(was, a)[i].state !== "working")), end = r.state === "finished" && was.state !== "finished" ? [...s.resources].reverse().find(x => x.type === "made" && !s.agents.some(a => a.reads.includes(x.id))) : undefined, go = stop ?? broke ?? end;
  if (go && !typing) { select(go.id); if (follow) G.show(go.id, true); } else if (give && !typing) { tab("mat"); if (follow) G.show(give.id, true); } else if (starts && follow && !typing && !stop) G.show(starts.id, true);
  if (sel) { const q = JSON.stringify(pick(r)); if (q !== JSON.stringify(pick(was))) details(); void paper(); }
}
/** what of a run the details of the chosen thing show */
const pick = (r: Run) => { const a = V && agentOf(V.skill, sel); return a ? [stateOf(r, a), spentOf(r, a), stepsOf(r, a).map(s => s.error), givesOf(a).map(g => resState(r, g).state)] : resState(r, sel); };
/** the owner is in the middle of writing: nothing pulls the page away from under his hands */
const writes = () => { const s = el("say"); return document.activeElement === s && !!s.textContent!.replace(/\u200b/g, "").trim() || !!document.activeElement?.closest("#det textarea"); };
/** the skill was changed: the video shows it as it is now */
export function changed(skill: string) { if (V?.video.skill === skill) void open(name); }
function all() { status(); details(); says(); target(); void paper(); }

// ---------- run, stop, what waits ----------
const needed = () => V ? V.skill.resources.filter(r => r.type === "variable" && !r.asked_by && resState(V!.run, r.id).state === "empty") : [];
function status() {
  if (!V) return; const { skill: s, run: r } = V, w = s.agents.filter(a => stateOf(r, a) === "working").map(a => a.name), n = waiting(s, r).length, need = needed(), b = el<HTMLButtonElement>("run"), f = el<HTMLButtonElement>("fstatus"), on = r.state === "running";
  b.textContent = on ? "■ Stop" : "▶ Run"; b.disabled = !on && (need.length > 0 || !!r.wrong || r.state === "finished" || !s.agents.length); f.classList.toggle("call", n > 0); f.disabled = !n;
  f.title = r.wrong ?? ""; f.textContent = r.wrong ? r.wrong : !s.agents.length ? "No agents" : r.state === "finished" && !n && !w.length ? "Finished" : need.length ? `Needs ${need.map(x => x.name).join(", ")}` : n ? `Waits for you: ${n}${w.length ? ` · working: ${w.join(", ")}` : ""}` : r.state === "stopped" ? "Stopped" : w.length ? `Working: ${w.join(", ")}` : r.state === "finished" ? "Finished" : on ? "Running" : "Ready to run";
  el("fcredits").textContent = r.credits ? credits(r.credits) : ""; el("notes").textContent = `Notes ${r.notes.filter(x => x.open).length}`;
}
const act = (what: string, body: object = {}) => post(`flow/video/${what}`, { video: name, ...body });

// ---------- choosing ----------
export function select(id: string, keep = false) { if (!V) return; sel = id; G.sel = id; if (!keep) at = null; if (id) tab("det"); G.paint(); details(); target(); void paper(); }
/** the resource a note goes to, when something is chosen */
function on(): Res | null { if (!V || !sel) return null; const r = resOf(V.skill, sel); if (r) return r; const a = agentOf(V.skill, sel); return a ? givesOf(a).map(g => resOf(V!.skill, g)!).find(g => ["ready", "approval"].includes(resState(V!.run, g.id).state)) ?? resOf(V.skill, givesOf(a)[0]) ?? null : null; }
const SEEN = ["video", "change", "sound"], moving = (r: Res | null) => !!r && SEEN.includes(r.kind) && !!V && !!makerOf(V.skill, r.id);
function target() { const r = on(), a = V && sel ? agentOf(V.skill, sel) ?? makerOf(V.skill, sel) : undefined; el("who").textContent = a?.name ?? (r ? r.name : "Video"); el("say").dataset.placeholder = !sel ? "Write to the video" : r && V && makerOf(V.skill, r.id) ? `Your note on ${r.name}${at !== null && moving(r) ? ` at ${clock(at)}` : ""}` : `Write to ${a?.name ?? "the video"}`; }
/** a click on the timeline is a moment for the note; with nothing chosen it chooses the newest change */
export function pointed() {
  if (!V || !player.plan) return; at = Math.round(player.now().at * 10) / 10; if (!moving(resOf(V.skill, sel) ?? null)) { const L = V.skill.resources.filter(r => moving(r) && resState(V!.run, r.id).v > 0).sort((a, b) => a.x - b.x), last = L[L.length - 1]; if (last) { select(last.id, true); return; } } target(); void paper();
}
/** a message while something of the workflow is chosen is a note on it. true: it was taken as one, or refused with a reason */
export async function noted(text: string, mentions: Mention[]): Promise<{ mine: boolean; ok: boolean }> {
  const r = on(); if (!V || !r) return { mine: false, ok: false }; if (!makerOf(V.skill, r.id)) return { mine: false, ok: false };
  if (!["ready", "approval"].includes(resState(V.run, r.id).state)) { note(`${r.name}: ${RES_SAYS[resState(V.run, r.id).state]}`); return { mine: true, ok: false }; }
  const words = text.replace(/\[(\d+)\]/g, (_, n) => { const m = mentions[Number(n) - 1]; return !m ? "" : m.id && m.id !== m.label ? `${m.label} (${m.id})` : m.label; }).trim(), when = mentions.find(m => m.at !== undefined)?.at ?? (moving(r) ? at : null);
  return { mine: true, ok: !!await act("note", { on: r.id, at: when, text: words }) };
}
function tab(t: string) { for (const b of document.querySelectorAll<HTMLElement>("#left .tabs button")) b.classList.toggle("on", b.dataset.tab === t); el("mat").hidden = t !== "mat"; el("det").hidden = t !== "det"; }

// ---------- the materials ----------
const long = (m: Material) => typeof m.length === "number" && m.length > 0 ? clock(m.length) : "";
function materials() {
  if (!V) return; const M = V.materials, box = el("mat"), imp = make("button", "import", "Import..."); imp.onclick = () => void bring(); box.replaceChildren(imp); if (M.variable.length) box.append(make("div", "grp", "This video (variable)"));
  for (const m of M.variable) { const d = make("div", "item"); d.draggable = true; d.dataset.material = m.id; d.append(make("i"), make("span", "cut", m.name), make("small", "", long(m))); d.title = m.name; d.ondragstart = e => { e.dataTransfer!.setData("text/material", m.id); e.dataTransfer!.effectAllowed = "copy"; }; d.ondblclick = () => { const r = wants(); if (r) void give(r.id, m.id); }; box.append(d); }
  if (M.fixed.length) box.append(make("div", "grp", "In the skill (fixed)")); for (const f of M.fixed) { const d = make("div", "item fixed"); d.append(make("i"), make("span", "cut", f.count > 1 ? `${f.name} (${f.count})` : f.name), make("small", "", f.agent)); box.append(d); }
}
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
const writeNote = () => el("say").focus();
function details() {
  const d = el("det"); if (d.contains(document.activeElement) && document.activeElement!.tagName === "TEXTAREA") return; d.replaceChildren(); const a = V && agentOf(V.skill, sel), r = V && resOf(V.skill, sel); if (a) ofAgent(d, a); else if (r) ofRes(d, r); else d.append(make("div", "faint", "Nothing chosen"));
}
const h3 = (t: string, more = "") => { const h = make("h3", "", t); if (more) h.append(make("span", "", more)); return h; };
function ofAgent(d: HTMLElement, a: Agent) {
  const { skill: s, run: r, video: v } = V!, st = stateOf(r, a), works = make("ol", "works"), acts = make("div", "acts"), wrong = stepsOf(r, a).map(k => k.error).find(Boolean), sent = s.back.filter(b => b.from === a.id), spent = spentOf(r, a), secs = stepsOf(r, a).reduce((n, k) => n + (k.seconds || 0), 0); let n = 0;
  for (const k of a.steps) { if (k.after) works.append(make("li", "after", `after your approval of ${resOf(s, k.after)?.name ?? ""}`)); for (const w of k.works) { const li = make("li", "", w) as HTMLLIElement; li.value = ++n; works.append(li); } }
  const skill = make("a", "", "Open in the skill") as HTMLAnchorElement; skill.href = `#skill/${encodeURIComponent(v.skill)}`; if (st === "failed") acts.append(button("Go on", () => void act("go_on", { agent: a.id }), "main")); acts.append(button("Run again from here", () => void act("again", { agent: a.id }), "", st !== "done"), skill);
  d.append(h3(a.name), kv(["Now", make("span", `now-${st}`, AGENT_SAYS[st])], wrong ? ["Problem", wrong] : null, spent || secs ? ["Took", [spent ? credits(spent) : "", secs ? clock(secs) : ""].filter(Boolean).join(" · ")] : null,
    ["Kind", a.kind === "crew" ? `Crew of subagents · ${modelName(a.model)}${a.crew?.size ? ` · ${a.crew.size}` : ""}` : a.kind === "tool" ? "Tool: code, no model" : `One model · ${modelName(a.model)}`], a.kind === "crew" && a.crew?.rule ? ["Rules of assigning", a.crew.rule] : null, ["Reads", ...a.reads.map(tag), ...a.fixed.map(fixed)], a.always.length ? ["Always gets", ...a.always.map(tag)] : null, ["Works", works], ["Gives", ...givesOf(a).map(tag)],
    a.finds ? ["When it finds a problem", a.finds === "send_back" ? `Sends it back${sent.length ? `: ${sent.map(b => agentOf(s, b.to)?.name).join(", ")}` : ""}` : "Tells you"] : null, ["When it breaks", a.breaks === "stop" ? "Stops at once" : "Tries once more, then stops"]), acts);
}
function ofRes(d: HTMLElement, x: Res) {
  const { skill: s, run: r } = V!, q = resState(r, x.id), m = makerOf(s, x.id), readers = s.agents.filter(a => a.reads.includes(x.id) || a.steps.some(k => k.after === x.id)), notes = make("div"), acts = make("div", "acts"), agent = (a: Agent) => { const t = make("span", "tag", a.name); t.onclick = () => { select(a.id); G.show(a.id); }; return t; };
  for (const n of q.notes) notes.append(make("div", "", `v${n.v}${n.at !== null && n.at !== undefined ? ` · ${clock(n.at)}` : ""}: ${n.text}`)); if (!q.notes.length) notes.append(make("span", "faint", "none"));
  if (q.state === "approval") acts.append(button("Approve", () => void act("approve", { resource: x.id }), "main")); if (m) acts.append(button("Give feedback", writeNote, "", !["ready", "approval"].includes(q.state)));
  const mine = x.type === "variable" && ["empty", "give"].includes(q.state), words = mine && x.kind === "text" ? make("textarea", "words") as HTMLTextAreaElement : null;
  if (words) { words.rows = 6; words.setAttribute("aria-label", x.name); acts.append(button("Give", () => { if (words.value.trim()) { const t = words.value.trim(); words.blur(); void give(x.id, { text: t }); } }, "main")); } else if (mine && (q.state === "give" || !x.asked_by)) acts.append(button("Choose...", b => giveMenu(b, x.id), "main")); if (mine && q.state === "give") acts.append(button("Go without", () => void give(x.id, null)));
  d.append(h3(x.name, q.v > 1 ? `v${q.v}` : ""), kv(["Now", make("span", `now-${q.state}`, q.state === "empty" && !m ? "not given yet" : RES_SAYS[q.state])], ["Type", `${x.type === "variable" ? "Variable: you give it" : "Made in the workflow"} · ${x.kind}`], x.about ? ["What it is", x.about] : null, ["Made by", m ? agent(m) : "you"], ["Read by", ...(readers.length ? readers.map(agent) : ["nobody: a result"])], x.gate ? ["Gate", "Stops for your approval"] : null, m ? ["Your notes", notes] : null)); if (words) d.append(words); d.append(acts);
}

// ---------- the preview: the video, or the words of what is chosen ----------
const WORDS = ["text", "list", "log"];
async function text(id: string, v: number) { const k = `${id}/${v}`; if (!papers.has(k)) { const mine = name; try { const r = await fetch(`/flow/video/resource?name=${encodeURIComponent(name)}&id=${encodeURIComponent(id)}&v=${v}`); if (!r.ok) return null; const t = String((await r.json()).text ?? ""); if (mine === name) papers.set(k, t); return t; } catch { return null; } } return papers.get(k)!; }
async function paper() {
  const box = el("paper"), r = V && resOf(V.skill, sel), q = r && resState(V!.run, r.id), what = el("pwhat"); what.textContent = r && (q!.v || WORDS.includes(r.kind)) ? `${r.name}${q!.v > 1 ? ` v${q!.v}` : ""}` : "";
  const show = !!r && !!q && q.v > 0 && WORDS.includes(r.kind); document.body.classList.toggle("reading", show); if (!show) { box.hidden = true; box.dataset.of = ""; return; } const k = `${name}/${r.id}/${q.v}`; if (box.dataset.of === k) { box.hidden = false; return; }
  const [now, was] = await Promise.all([text(r.id, q.v), q.v > 1 && makerOf(V!.skill, r.id) ? text(r.id, q.v - 1) : null]); if (sel !== r.id || !V) return; box.dataset.of = k; box.hidden = false; box.scrollTop = 0; const old = was === null ? null : new Set(was.split("\n").map(l => l.trim()));
  box.replaceChildren(...(now === null ? [make("div", "faint", "Cannot be read")] : now.split("\n").map(l => { const h = /^(#+)\s+(.*)/.exec(l), b = /^\s*[-*]\s+(.*)/.exec(l), p = make("div", `p${h ? " h" : b ? " b" : ""}${old && l.trim() && !old.has(l.trim()) ? " new" : ""}`, (h ? h[2] : b ? b[1] : l).replace(/\*\*/g, "")); return p; })));
}

// ---------- what the run says, in the chat ----------
export function wipe() { for (const e of said.values()) e.remove(); said.clear(); }
/** the lines that are not in the chat yet; the buttons of what is answered go quiet */
export function says() {
  if (!V) return; const L = V.run.says, box = el("lines"), log = el("log"), low = log.scrollHeight - log.scrollTop - log.clientHeight < 80; let fresh = false; if (L.length) el("hello").hidden = true; for (const [id, e] of said) if (!L.some(l => l.id === id)) { e.remove(); said.delete(id); }
  for (const l of L) {
    let e = said.get(l.id); if (!e || !e.isConnected) { const you = l.who === "you", t = make("div", "t"); e = make("div", `line said${you ? " you" : ""}`); e.dataset.say = l.id; if (!you) e.append(make("div", "w", l.who)); write(t, l.text); e.append(t); if (l.ask) e.append(answers(l.ask)); box.append(e); said.set(l.id, e); fresh = true; }
    for (const b of e.querySelectorAll<HTMLButtonElement>(".bs button")) b.disabled = l.done;
  } if (fresh && low) toEnd();
}
function answers(k: Ask) {
  const b = make("div", "bs"), res = k.resource ?? "", x = V && resOf(V.skill, res);
  if (k.kind === "approve") b.append(button("Approve", () => void act("approve", { resource: res }), "main"), button("Give feedback", () => { select(res); writeNote(); }));
  else if (k.kind === "give") b.append(x?.kind === "text" ? button("Write it", () => { select(res); el("det").querySelector("textarea")?.focus(); }, "main") : button("Choose...", e => giveMenu(e, res), "main"), button("Go without", () => void give(res, null)));
  else b.append(button("Go on", () => void act("go_on", { agent: k.agent }), "main")); return b;
}

export function start(p: Post, n: (t: string) => void) {
  post = p; note = n; const view = el("vview"); G = new Graph(view, el("vmini"), false); G.onPick = id => select(id); const pan = () => { if (follow && V?.run.state === "running") { follow = false; el("follow").classList.remove("on"); } }; G.onPan = pan;
  view.addEventListener("dragover", e => { if (e.dataTransfer?.types.includes("text/material")) { e.preventDefault(); view.classList.add("over"); } }); view.addEventListener("dragleave", () => view.classList.remove("over"));
  view.addEventListener("drop", e => { const m = e.dataTransfer?.getData("text/material"); view.classList.remove("over"); if (!m || !V) return; e.preventDefault(); const x = resOf(V.skill, G.at(e.clientX, e.clientY)), r = x?.type === "variable" ? x : wants(); if (r) void give(r.id, m); });
  for (const [box, on] of [[el("left"), false], [view, true]] as [HTMLElement, boolean][]) box.addEventListener("drop", e => { const L = [...(e.dataTransfer?.files ?? [])]; if (!L.length || !V) return; e.preventDefault(); void dropped(L, on ? G.at(e.clientX, e.clientY) || (wants()?.id ?? "") : ""); });
  el("run").onclick = () => void act(V?.run.state === "running" ? "stop" : "run"); el("fstatus").onclick = () => { if (!V) return; const L = waiting(V.skill, V.run); if (!L.length) return; const id = L[turn++ % L.length]; select(id); G.show(id, true); };
  el("follow").onclick = () => { follow = !follow; el("follow").classList.toggle("on", follow); if (follow && V) { const a = V.skill.agents.find(x => stateOf(V!.run, x) === "working"); if (a) G.show(a.id, true); } };
  el("flegend").onclick = () => { if (legendBox) { legendBox.remove(); legendBox = null; } else { legendBox = legend(); el("flow").append(legendBox); } el("flegend").classList.toggle("on", !!legendBox); };
  el("notes").onclick = () => { if (V) menu(el("notes"), 340, box => { const N = [...V!.run.notes].reverse(); box.append(make("div", "caption", "Notes"), ...(N.length ? N.map(x => choice({ label: x.text, about: `${resOf(V!.skill, x.on)?.name ?? ""}${x.at !== null && x.at !== undefined ? ` · ${clock(x.at)}` : ""}`, hint: "", tag: x.open ? "open" : "", run: () => { select(x.on); G.show(x.on, true); } })) : [make("p", "", "None")])); }); };
  el("chatfull").onclick = () => { const on = document.body.classList.toggle("chatfull"); el("chatfull").classList.toggle("on", on); }; for (const b of document.querySelectorAll<HTMLElement>("#left .tabs button")) b.onclick = () => tab(b.dataset.tab!);
  el("strip").addEventListener("pointerup", () => setTimeout(pointed));
}

