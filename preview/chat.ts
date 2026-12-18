// The panel beside the preview: talking to Claude Code. It shows what Claude says and does, the questions it asks, which model
// works, how full the conversation is and how much of the plan is used.
// All text is put in as text, never as page code: nothing Claude or a file says can act on this window.
import * as crew from "./crew.js";
import { make, menu, choice, close, question } from "./menu.js";
import * as composer from "./composer.js";
import type { Mention, Group } from "./composer.js";
type Question = { question: string; header?: string; multiSelect?: boolean; options: { label: string; description?: string }[] };
type Given = { id: string; name: string; kind: string; size: number; thumb: string; path?: string };
type Step = { text: string; says?: boolean; bad?: boolean };
type Helper = { name: string; kind: string; model: string; state: "run" | "done" | "failed" | "stopped"; now: string; started: number; ended: number | null; tokens: number; uses: number; told: string; steps: Step[]; more?: number; report: string };
type Entry = { id: string; kind: "work" | "crew" | "you" | "claude" | "tool" | "ask" | "error" | "note"; text: string; running?: boolean; result?: string; failed?: string; steps?: number; ask?: string; detail?: string; always?: boolean; by?: string; helper?: Helper; run?: string; done?: string; cost?: { from: number; to: number; new: number; read: number; out: number }; marks?: { file: string; title: string; note?: string }[]; files?: Given[]; said?: string; mentions?: Mention[]; questions?: Question[]; to?: string; work?: string; state?: string };
type Full = { used: number; max: number; parts: { name: string; tokens: number; free: boolean }[] };
export type Chosen = { model: string; effort: string; mode: string; context: Full | null; shorten?: boolean };
export type All = Chosen & { log: Entry[]; busy: boolean; live: string; others: number; behind: number; resume: number };
export type Folders = { work: string; recent: string[]; elsewhere: string[] };
type Model = { value: string; id: string; name: string; about: string; more: boolean; levels: string[] };
type Limit = { kind: string; name: string; percent: number; until: string | null; level: string };
export type Info = { models: Model[]; usual: { model: string; effort: string }; limits: Limit[]; at: number; plan?: string };
type Post = (what: string, body: object) => Promise<any>;

const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
let post: Post, context: () => string, tellOwner: (s: string) => void, busy = false, since = 0, others = 0, behind = 0, resume = 0, again: (() => void) | null = null; const shown = new Map<string, HTMLElement>(), unfolded = new Set<string>();
let chosen: Chosen = { model: "", effort: "", mode: "default", context: null }, info: Info = { models: [], usual: { model: "", effort: "" }, limits: [], at: 0 }, where: Folders = { work: "", recent: [], elsewhere: [] };

// ---------- what was said ----------
/** bold, small code and lists: what Claude uses most */
function words(to: HTMLElement, s: string) { for (const p of s.split(/(\*\*[^*]+\*\*|`[^`]+`)/)) to.append(p.startsWith("**") && p.length > 4 ? make("b", "", p.slice(2, -2)) : p.startsWith("`") && p.length > 2 ? make("code", "", p.slice(1, -1)) : p); }
export function write(to: HTMLElement, text: string) {
  to.replaceChildren(); let list: HTMLElement | null = null, code: HTMLElement | null = null;
  for (const l of text.split("\n")) {
    if (l.startsWith("```")) { if (code) code = null; else { code = make("pre"); to.append(code); } list = null; continue; }
    if (code) { code.append(l + "\n"); continue; }
    const b = /^\s*(?:[-*]|(\d+)\.)\s+(.*)/.exec(l), h = /^#+\s+(.*)/.exec(l);
    if (b) { if (!list) { list = make(b[1] ? "ol" : "ul"); to.append(list); } const li = make("li"); words(li, b[2]); list.append(li); continue; }
    list = null; if (!l.trim()) continue; const p = make("p"); if (h) p.append(make("b", "", h[1])); else words(p, l); to.append(p);
  }
}
function card(e: Entry, box: HTMLElement) {
  if (e.done) { box.append(make("div", "what", e.questions?.length ? e.questions.map(q => q.question).join(" ") : e.text), make("div", "done", e.done)); return; }
  if (e.questions?.length) {
    const chosen: Record<string, string> = {}, send = make("button", "main", "Send") as HTMLButtonElement; send.disabled = true;
    const check = () => { send.disabled = !e.questions!.every(q => chosen[q.question]); };
    for (const q of e.questions) {
      box.append(make("div", "what", q.question)); const list = make("div", "options"), own = make("input") as HTMLInputElement, picked = new Set<string>(); own.placeholder = "Something else...";
      const set = () => { chosen[q.question] = [...picked, own.value.trim()].filter(Boolean).join(", "); for (const b of list.children) b.classList.toggle("on", picked.has((b as HTMLElement).dataset.label!)); check(); };
      for (const o of q.options) { const b = make("button", "", o.label); b.dataset.label = o.label; if (o.description) b.append(make("small", "", o.description)); b.onclick = () => { if (picked.has(o.label)) picked.delete(o.label); else { if (!q.multiSelect) { picked.clear(); own.value = ""; } picked.add(o.label); } set(); }; list.append(b); }
      own.oninput = () => { if (!q.multiSelect) picked.clear(); set(); }; box.append(list, own);
    }
    send.onclick = () => post("answer", { ask: e.ask, yes: true, answers: chosen }); box.append(send); return;
  }
  if (e.by) box.append(make("small", "by", `Subagent: ${e.by}`)); box.append(make("div", "what", `Allow this step? ${e.text}`)); if (e.detail) box.append(make("pre", "", e.detail));
  const row = make("div", "row"), b = (t: string, cls: string, body: object) => { const x = make("button", cls, t); x.onclick = () => { for (const y of row.children) (y as HTMLButtonElement).disabled = true; void post("answer", { ask: e.ask, ...body }); }; row.append(x); };
  b("No", "", { yes: false }); if (e.always) b("Always in this chat", "", { yes: true, always: true }); b("Allow", "main", { yes: true }); box.append(row);
}
const size = (n: number) => n >= 1e9 ? `${(n / 1e9).toFixed(1)} GB` : n >= 1e6 ? `${(n / 1e6).toFixed(1)} MB` : `${Math.max(1, Math.round(n / 1e3))} KB`;
function chip(f: { name: string; kind: string; size: number; thumb: string }) {
  const d = make("div", "file"), t = make("span", "words"); if (f.thumb) { const im = make("img") as HTMLImageElement; im.src = `/mark/${f.thumb}`; im.alt = ""; d.append(im); } else d.append(make("span", "ext", (f.name.includes(".") ? f.name.split(".").pop()! : "file").slice(0, 4)));
  t.append(make("span", "", f.name), make("small", "", size(f.size))); t.title = f.name; d.append(t); return d;
}
const lowNow = () => { const log = el("log"); return log.scrollHeight - log.scrollTop - log.clientHeight < 80; };
export const toEnd = () => { const log = el("log"); log.scrollTop = log.scrollHeight; };
/** steps that follow each other become one line that can be opened; that the video was changed is always said */
function sum(g: HTMLDetailsElement) {
  const L = [...g.querySelectorAll<HTMLElement>(".tool")], on = L.find(x => x.dataset.state === "run"), made = L.filter(x => x.dataset.text!.startsWith("Changes the video") && x.dataset.state === "ok"), undone = made.filter(x => /^Changes the video: undo/.test(x.dataset.text!)).length, kept = made.length - 2 * undone > 0, bad = L.every(x => x.dataset.state === "bad");
  g.querySelector("summary")!.replaceChildren(make("span", on ? "dot run" : bad ? "dot bad" : made.length && kept ? "dot made" : "dot"), make("span", "", on ? on.dataset.text! : L.length === 1 ? L[0].dataset.text! : made.length ? kept ? `Changed the video (${L.length} steps)` : `Tried something and took it back (${L.length} steps)` : `${L.length} steps`));
}
// ---------- subagents ----------
const STATE = { run: "working", done: "done", failed: "failed", stopped: "stopped" }, team = () => [...helpers.values()], helpers = new Map<string, Entry>();
const lasted = (h: Helper) => { const s = Math.max(0, Math.round((h.ended ?? Date.now() / 1000) - h.started)); return h.state === "stopped" && !h.ended ? "" : s < 60 ? `${s} s` : `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };
/** a part that can be opened, and stays open when the line is drawn again */
function fold(key: string, cls: string, ...head: HTMLElement[]) { const d = document.createElement("details"), s = make("summary"); d.className = cls; s.append(...head); d.append(s); d.open = unfolded.has(key); d.ontoggle = () => { if (d.open) unfolded.add(key); else unfolded.delete(key); }; return d; }
/** one subagent: who it is, what it does right now; opened: all its steps, its report and what it was told */
function helperLine(e: Entry) {
  const h = e.helper!, top = make("span", "name"), side = make("span", "side", lasted(h)), words = make("span", "words"), run = h.state === "run"; side.dataset.clock = run ? e.id : "";
  top.append(make("b", "", h.name)); if (h.kind) top.append(make("small", "tag", h.kind)); if (h.model) top.append(make("small", "tag", h.model)); words.append(top, make("small", `now${h.now.startsWith("Waits for your") ? " asks" : ""}`, run ? h.now : h.state === "done" ? h.report.split("\n").find(l => l.trim()) ?? "Done" : h.state === "failed" ? "It did not work" : "Stopped"));
  const d = fold(e.id, `helper ${h.state}`, make("span", "dot" + (run ? " run" : h.state === "done" ? " made" : h.state === "failed" ? " bad" : "")), words, side), body = make("div", "body"); if (!d.open) d.addEventListener("toggle", () => { if (d.open && !body.childElementCount) fill(); });
  const fill = () => {
    const facts = make("div", "facts", [`${h.uses} ${h.uses === 1 ? "step" : "steps"}`, h.tokens ? `${many(h.tokens)} tokens` : ""].filter(Boolean).join(" · ")); if (run) { const b = make("button", "", "Stop this one"); b.onclick = () => void post("stop_helper", { id: e.id }); facts.append(b); } body.append(facts);
    const told = fold(`${e.id}/told`, "told", make("span", "", "What it was told")); told.append(make("div", "text", h.told)); body.append(told);
    const L = make("ol", "did"); if (h.more) L.append(make("li", "says", `${h.more} earlier steps`)); const said = h.state === "done" && h.steps.at(-1)?.says ? h.steps.slice(0, -1) : h.steps; for (const s of said) L.append(make("li", s.says ? "says" : s.bad ? "wrong" : "", s.text)); body.append(L);
    if (h.report && !run) { const r = make("div", "report claude"); write(r, h.report); body.append(make("div", "caption", h.state === "failed" ? "What went wrong" : "Its report"), r); }
  }; if (d.open) fill(); d.append(body); return d;
}
/** the line above a group of subagents, and the one that is always in sight while they work */
function count() {
  for (const g of document.querySelectorAll<HTMLElement>("#lines .team")) {
    const L = [...g.querySelectorAll<HTMLElement>(".line")].map(x => helpers.get(x.dataset.id!)?.helper).filter(h => h !== undefined), n = (s: string) => L.filter(h => h.state === s).length, head = g.querySelector(".head")!; head.replaceChildren(make("b", "", `${L.length} ${L.length === 1 ? "subagent" : "subagents"}`), make("span", "", (["run", "done", "failed", "stopped"] as const).filter(n).map(s => `${n(s)} ${STATE[s]}`).join(", ")));
    if (n("run") > 1) { const b = make("button", "", "Stop all"); b.onclick = () => void post("stop_helper", {}); head.append(b); }
  }
  const run = team().filter(e => e.helper!.state === "run"), asks = run.filter(e => e.helper!.now.startsWith("Waits for your")).length, bar = el("team"); bar.hidden = !run.length; bar.classList.toggle("asks", asks > 0);
  if (run.length) bar.replaceChildren(make("i"), make("span", "", `${run.length} ${run.length === 1 ? "subagent" : "subagents"} working${asks ? `, ${asks} ${asks === 1 ? "waits" : "wait"} for your answer` : ""}`), make("small", "", "Show"));
}
/** brings the subagents into sight, or the question one of them asks */
function toTeam() { const run = team().find(e => e.helper!.state === "run"), ask = [...document.querySelectorAll<HTMLElement>(".line.ask")].find(x => !x.querySelector(".done")); (ask ?? (run && shown.get(run.id)?.closest(".team")))?.scrollIntoView({ block: "start", behavior: "smooth" }); }
export const atWork = () => busy || behind > 0;
export function waits(w: { others: number; behind: number }) { others = w.others; behind = w.behind; state(); }

const runs = new Map<string, HTMLElement>();
function show(e: Entry) {
  const box = make("div", `line ${e.kind}`), low = lowNow(), old = shown.get(e.id); box.dataset.id = e.id;
  if (e.kind === "claude") { write(box, e.text); if (e.cost) box.append(cost(e.cost)); }
  else if (e.kind === "ask") card(e, box);
  else if (e.kind === "crew") { const run = e.run!, was = runs.get(run); if (was) box.append(was); else void post("crew", { do: "run", id: run }).then((a: any) => { const r = a?.run ?? crew.runOf(run); if (r) { const c = crew.card(r); runs.set(run, c); box.append(c); } else box.append(make("div", "what", e.text)); if (low) toEnd(); }); el("lines").querySelector(":scope > .crew-here:not(:has(.ccard))")?.remove(); }
  else if (e.kind === "work") { const run = e.state === "run", c = make("div", `fwork-chat${run ? " run" : ""}`); c.append(make("i"), make("span", "", e.text)); if (run && e.work) { const b = make("button", "", "Stop") as HTMLButtonElement; b.onclick = () => { b.disabled = true; void post("format", { do: "stop", id: e.work }); }; c.append(b); } box.append(c); }
  else if (e.helper) { helpers.set(e.id, e); box.append(helperLine(e)); }
  else if (e.kind === "tool") {
    const text = box.dataset.text = e.text + (e.steps ? ` (${e.steps} steps)` : ""), more = e.failed === "not done" ? "Not done." : e.failed ? "That did not work; Claude sees why." : e.result ?? "";
    box.dataset.state = e.running ? "run" : e.failed ? "bad" : "ok"; box.append(make("span", e.running ? "dot run" : e.failed ? "dot bad" : "dot"), make("span", "", text)); if (more) box.append(make("div", "result", more)); if (e.failed) box.title = e.failed;
  } else {
    if (e.to === "crew") { box.classList.add("to-crew"); box.append(make("small", "to", "to the crew")); }
    for (const m of e.marks ?? []) { const d = make("div", "shown"); if (m.file) { const im = make("img") as HTMLImageElement; im.src = `/mark/${m.file}`; im.alt = ""; im.onload = () => { if (low) toEnd(); }; d.append(im); } d.append(make("small", "", m.title)); if (m.note) d.append(make("div", "", m.note)); box.append(d); }
    if (e.files?.length && !e.mentions) { const d = make("div", "given"); for (const f of e.files) d.append(chip(f)); box.append(d); } if (e.mentions && e.said !== undefined) composer.said(box, e.said, e.mentions); else if (e.text) box.append(e.text);
    for (const f of e.files ?? []) given.set(f.path ?? f.name, f);
  }
  if (old) { const at = old.querySelector(".did")?.scrollTop, was = old.querySelector(".did"), end = was ? was.scrollHeight - was.scrollTop - was.clientHeight < 30 : true; old.replaceWith(box); const now = box.querySelector(".did"); if (now) now.scrollTop = end ? now.scrollHeight : at ?? 0; }
  else if (e.helper) { let g = el("lines").lastElementChild as HTMLElement | null; if (!g?.classList.contains("team")) { g = make("div", "team"); g.append(make("div", "head")); el("lines").append(g); } g.append(box); }
  else if (e.kind === "tool") {
    let g = el("lines").lastElementChild as HTMLDetailsElement | null;
    if (!g?.classList.contains("steps")) { const n = g = document.createElement("details"); n.className = "steps"; n.append(make("summary")); n.open = unfolded.has(e.id); n.ontoggle = () => { if (n.open) unfolded.add(e.id); else unfolded.delete(e.id); }; el("lines").append(n); }
    g!.append(box);
  } else el("lines").append(box);
  shown.set(e.id, box); const g = box.closest<HTMLDetailsElement>("details.steps"); if (g?.classList.contains("steps") && e.kind === "tool" && !e.helper) sum(g); if (e.helper) count();
  if (low || (!old && e.kind === "you") || (e.kind === "ask" && !e.done)) toEnd();
}
/** how much of the 5-hour limit an answer took */
function cost(c: NonNullable<Entry["cost"]>) {
  const n = Math.round(c.to - c.from), d = make("small", `cost${n >= 10 ? " much" : ""}`, n < 1 ? "Took less than 1% of your 5-hour limit" : `Took ${n}% of your 5-hour limit (now ${Math.round(c.to)}%)`);
  d.title = `New text taken in: ${many(c.new)} tokens. Already known text read again: ${many(c.read)}. Written by Claude: ${many(c.out)}.\nOther chats that ran at the same time are counted in the percentage too.`; return d;
}
/** Claude was stopped by the limit: when it goes on, or a button to go on */
export function waitsFor(at: number) {
  resume = at; const b = el("resume"); b.hidden = !at; if (!at) return; const later = at * 1000 > Date.now();
  const x = (t: string, cls: string, yes: boolean) => { const y = make("button", cls, t); y.onclick = () => void post("go_on", { yes }); return y; };
  b.replaceChildren(make("span", "", later ? `The limit resets soon: Claude goes on by itself at ${new Date(at * 1000).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}` : "Claude was stopped by the limit, which has reset since"), x(later ? "Don't" : "Not now", "quiet", false), ...(later ? [] : [x("Go on", "main", true)]));
}
export const restsUntil = () => resume * 1000 > Date.now() ? resume : 0;
let stopping = false;
export function setBusy(b: boolean) { busy = b; if (!b) stopping = false; state(); }
function state() { const w = atWork(); if (w && !since) since = Date.now(); if (!w) since = 0; el("working").hidden = !w; el("working").classList.toggle("waits", !busy); tick(); buttons(); el<HTMLButtonElement>("folder").disabled = w; }
/** what Claude itself does: works, or waits for what goes on behind it */
function doing() { if (busy) return stopping ? "Stopping" : "Claude is working"; const n = behind - others, L = [n > 0 ? `${n} ${n === 1 ? "subagent" : "subagents"}` : "", others > 0 ? `${others} ${others === 1 ? "step" : "steps"} in the background` : ""].filter(Boolean); return `Claude waits for ${L.join(" and ")}`; }
function tick() { for (const x of document.querySelectorAll<HTMLElement>("[data-clock]")) { const h = helpers.get(x.dataset.clock!)?.helper; if (h) x.textContent = lasted(h); } if (!atWork()) return; const s = Math.floor((Date.now() - since) / 1000); el("working").querySelector("span")!.textContent = `${doing()}${s < 3 ? "" : s < 60 ? `, ${s} s` : `, ${Math.floor(s / 60)} min ${s % 60} s`}`; }
export function live(text: string) { const l = el("live"), low = lowNow(); write(l, text); l.hidden = !text; if (low) toEnd(); }
export function entry(e: Entry) { if (e.kind === "claude") live(""); if (e.kind === "crew") lastLog = [...lastLog, e]; el("hello").hidden = true; show(e); }
export function all(s: All) {
  const log = el("log"), keep = log.scrollTop, low = !shown.size || lowNow(); el("lines").replaceChildren(); shown.clear(); helpers.clear(); given.clear(); others = s.others; behind = s.behind; for (const e of s.log) show(e); count();
  el("hello").hidden = s.log.length > 0; live(s.live); setBusy(s.busy); waitsFor(s.resume); took(s); log.scrollTop = low ? log.scrollHeight : keep; lastLog = s.log; void crewHere();
}
/** the crew's runs on this video that this chat has no line of (started elsewhere, or in another folder): their cards above the chat */
let lastLog: Entry[] = [], crewAsk = 0;
export async function crewHere() {
  const n = ++crewAsk, v = crew.hooks.video(); let L: { id: string; video: string; started: number }[] = [];
  if (v) try { const r = await fetch("/crew"); if (r.ok) L = (await r.json())?.runs ?? []; } catch { /* the engine is busy: next time */ }
  const inLog = new Set(lastLog.filter(e => e.kind === "crew" && e.run).map(e => e.run!)), mine = L.filter(r => r.video === v && !inLog.has(r.id)).sort((a, b) => a.started - b.started), box = make("div", "crew-here");
  box.append(make("div", "caption", "The crew on this video"));
  for (const p of mine.slice(-3)) {
    let c = runs.get(p.id); if (!c) { const a = await post("crew", { do: "run", id: p.id }).catch(() => null), r = a?.run ?? crew.runOf(p.id); if (n !== crewAsk) return; if (r) { c = crew.card(r); runs.set(p.id, c); } }
    if (c && !c.closest(".line.crew") && !lastLog.some(e => e.kind === "crew" && e.run === p.id)) box.append(c);      // its line came meanwhile: the card stays there
  }
  if (n !== crewAsk) return; if (mine.length > 3) box.append(make("small", "crew-earlier", `and ${mine.length - 3} earlier ${mine.length - 3 === 1 ? "one" : "ones"} on the Crew page`));
  const low = lowNow(); el("lines").querySelector(":scope > .crew-here")?.remove(); if (box.querySelector(".ccard")) el("lines").prepend(box); if (low) toEnd();
}
/** news of a run: one this chat does not show yet is brought in */
export function crewNews(id: string) { if (!runs.get(id)?.isConnected) void crewHere(); }

// ---------- the model, the effort, what it may do ----------
const LEVELS = ["low", "medium", "high", "xhigh", "max"], LEVEL: Record<string, string> = { low: "Low", medium: "Medium", high: "High", xhigh: "Extra", max: "Max" };
const MODES: [string, string, string][] = [["default", "Asks first", "Claude asks before each new step. Changing the video needs no question: you can undo it."], ["acceptEdits", "Writes files", "Claude may write files without asking, and asks before other steps."], ["auto", "Auto", "Claude decides by itself what is safe, and asks about the rest."]];
/** Claude Code calls one model now by its short name (fable), now by its long one (claude-fable-5-2) */
const model = () => { const v = chosen.model || info.usual.model, L = info.models; return v ? L.find(m => m.value === v) ?? L.find(m => m.id === v) ?? L.find(m => m.id.startsWith(`claude-${v}-`) && !m.more) : undefined; };
/** the effort that really counts: a model that does not know the chosen one takes the next lower one */
const level = () => { const want = chosen.effort || info.usual.effort || "medium", can = model()?.levels ?? LEVELS; return LEVELS.slice(0, LEVELS.indexOf(want) + 1).reverse().find(l => can.includes(l)) ?? ""; };
function names() {
  const m = model(), l = level(), put = (id: string, s: string) => { el(id).querySelector("span")!.textContent = s; };
  put("model", `${m?.name ?? (chosen.model || "Your usual model")}${l && m ? ` · ${LEVEL[l]}` : ""}`); put("mode", MODES.find(x => x[0] === chosen.mode)?.[1] ?? chosen.mode); meters(); again?.();
}
export function took(c: Chosen) { chosen = { model: c.model, effort: c.effort, mode: c.mode, context: c.context, shorten: c.shorten }; names(); }
export function know(i: Info) { info = i; names(); }
/** a limit whose time has come starts again at 0, without waiting for anybody */
function passed() { const L = info.limits.filter(l => l.until && new Date(l.until).getTime() < Date.now()); if (!L.length) return; for (const l of L) { l.percent = 0; l.until = null; } names(); void post("usage", {}); }
/** how fast each one uses up the plan, from its prices in December 2026 */
const RATE: [string, string][] = [["claude-fable-5-2", "Uses your plan about twice as fast as Opus"], ["claude-sonnet-5-5", "Uses your plan about half as fast as Opus"], ["claude-haiku-5-5", "Uses very little of your plan"]];
function models() {
  let more = !!model()?.more; const row = (m: Model) => choice({ label: m.name, about: m.more ? undefined : [m.about, RATE.find(r => m.id.startsWith(r[0]))?.[1]].filter(Boolean).join(". "), on: m === model(), tag: m.value === info.usual.model ? "default" : undefined, run: () => void post("choose", { model: m.value }) });
  again = menu(el("model"), 310, box => {
    box.append(make("div", "caption", "Model"), ...info.models.filter(m => !m.more).map(row)); const old = info.models.filter(m => m.more);
    if (old.length) { const b = choice({ label: "More models", hint: more ? "▾" : "▸", run: () => { more = !more; again?.(); } }, true); b.setAttribute("aria-expanded", String(more)); box.append(b); if (more) { const d = make("div", "older"); d.append(...old.map(row)); box.append(d); } }
    const can = model()?.levels ?? LEVELS; box.append(make("hr"), make("div", "caption", "Effort")); if (!can.length) { box.append(make("p", "", "This model has no effort to choose.")); return; }
    const seg = make("div", "levels"); for (const l of LEVELS.filter(x => can.includes(x))) { const b = make("button", l === level() ? "on" : "", LEVEL[l]); b.onclick = () => void post("choose", { effort: l }); seg.append(b); } box.append(seg, make("p", "", "Higher: Claude thinks longer, and uses more of your plan."));
  });
}

// ---------- how full, how much used ----------
const many = (n: number) => n >= 1e6 ? `${+(n / 1e6).toFixed(1)}M` : n >= 1000 ? `${Math.round(n / 1000)}k` : String(n);
const bar = (p: number) => { const i = make("i", p >= 90 ? "bad" : p >= 75 ? "warn" : ""), b = make("b"); b.style.width = `${Math.min(100, p)}%`; i.append(b); return i; };
const part = () => chosen.context?.max ? chosen.context.used / chosen.context.max * 100 : 0;
function until(s: string | null) {
  if (!s) return ""; const d = new Date(s), now = new Date(); if (d < now) return "Starts again now";
  const days = Math.round((new Date(d).setHours(0, 0, 0, 0) - new Date(now).setHours(0, 0, 0, 0)) / 864e5); return `Starts again ${days === 0 ? "today" : days === 1 ? "tomorrow" : d.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "short" })} at ${d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}`;
}
function meters() {
  const c = chosen.context, box = el("context"), u = el("usage"), L = info.limits.filter(l => l.kind === "session" || l.kind === "weekly_all" || l.percent >= 75).slice(0, 3);
  box.replaceChildren(make("span", "", "Context"), bar(part()), make("em", "", !c ? "empty" : c.max ? `${Math.round(part())}%` : many(c.used))); box.title = "How full this conversation is"; u.hidden = !L.length; u.title = "How much of your Claude plan is used";
  u.replaceChildren(...L.flatMap(l => [make("span", "", l.kind === "session" ? "5 hours" : l.kind === "weekly_all" ? "Week" : l.name.replace("Week, only ", "")), bar(l.percent), make("em", "", `${Math.round(l.percent)}% used`)]));
}
function contextMenu() {
  again = menu(el("context"), 330, box => {
    const c = chosen.context; box.append(make("div", "caption", "Context window")); if (!c) { box.append(make("p", "", "How much Claude has in mind in this conversation. It shows after your first message.")); return; }
    const head = make("div", "big"); head.append(make("b", "", many(c.used)), c.max ? ` of ${many(c.max)} tokens, ${Math.round(part())}% full` : " tokens. How much this model can hold shows after your next message."); box.append(head); if (c.max) box.append(bar(part()));
    if (c.used > 40000) { const s = choice({ label: chosen.shorten ? "It will be shortened with your next message" : "Shorten it now", about: chosen.shorten ? "Click to leave it as it is." : "Claude goes on from short notes of this chat. Good when a new part of the work begins.", on: chosen.shorten, run: () => void post("shorten", { yes: !chosen.shorten }) }, true); box.append(s); }
    const t = make("div", "parts"); for (const x of [...c.parts].sort((a, b) => Number(a.free) - Number(b.free) || b.tokens - a.tokens)) t.append(make("span", x.free ? "free" : "", x.name), make("span", x.free ? "free" : "", many(x.tokens))); box.append(t, make("p", "", "About 35k of it is always there: Claude's own instructions, tools and skills. A long conversation costs more with every step. When it has rested for more than an hour, Claude goes on from short notes of it (you can switch that off in Settings). A new chat starts almost empty."));
  });
}
function usageMenu() {
  if (Date.now() / 1000 - info.at > 30) void post("usage", {});
  again = menu(el("usage"), 330, box => {
    box.append(make("div", "caption", `Your Claude plan${info.plan ? ` (${info.plan[0].toUpperCase()}${info.plan.slice(1)})` : ""}`));
    for (const l of info.limits) { const d = make("div", "limit"), h = make("div", "head"); h.append(make("span", "", l.name), make("b", "", `${Math.round(l.percent)}%`)); d.append(h, bar(l.percent), make("small", "", until(l.until) || "Has just started again")); box.append(d); }
    const ago = Math.round((Date.now() / 1000 - info.at) / 60); box.append(make("p", "", `This counts everything you do with Claude, not only this app. ${ago < 1 ? "Just updated." : `Updated ${ago} min ago.`}`));
  });
}

// ---------- the folder ----------
/** the folder's own name; with the one above it if two are called the same */
const called = (f: string, all: string[]) => { const p = f.split("/").filter(Boolean), n = p.at(-1) ?? f; return all.filter(x => x.split("/").filter(Boolean).at(-1) === n).length > 1 && p.length > 1 ? `${n} (in ${p.at(-2)})` : n; };
const known = () => [...new Set([...where.recent, ...where.elsewhere, where.work])];
export function folders(s: Folders) {
  where = s; el("folder").querySelector("span")!.textContent = called(s.work, known()); const there = el("elsewhere"); there.replaceChildren(); if (!s.elsewhere.length) return;
  there.append(make("p", "", "Each folder has its own conversation about a video. You also talked about this one in:")); for (const f of s.elsewhere) { const b = make("button", "", called(f, known())); b.title = f; b.onclick = () => void post("folder", { path: f }); there.append(b); }
}
function folderMenu() {
  menu(el("folder"), 340, box => { box.append(make("div", "caption", "Claude works in"), ...known().map(f => choice({ label: called(f, known()), about: f, on: f === where.work, run: () => void post("folder", { path: f }) })), make("hr"), choice({ label: "Another folder...", run: () => void post("pick", {}) }), make("p", "", "Claude follows the rules and has the skills of this folder. Only choose folders of your own.")); });
}

// ---------- files ----------
let coming = 0; const given = new Map<string, Given>();
const fileOf = (f: Given, up: boolean): Mention => ({ kind: "file", id: up ? f.id : f.path ?? f.name, label: f.name, about: `${f.kind}, ${size(f.size)}${f.path ? `, lies at ${f.path}` : ""}`, file: f.path, thumb: f.thumb, up });
function waiting() { const box = el("files"); box.hidden = !coming; box.replaceChildren(...(coming ? [make("div", "file coming", coming > 1 ? `Adding ${coming} files...` : "Adding the file...")] : [])); buttons(); }
async function add(L: File[]) {
  coming += L.length; waiting();
  for (const f of L) {
    try { const r = await fetch("/upload", { method: "POST", headers: { "Content-Type": "application/octet-stream", "X-Name": encodeURIComponent(f.name || "picture.png") }, body: f }); if (r.ok) composer.point(fileOf(await r.json(), true)); else tellOwner(await r.text()); } catch { tellOwner(`${f.name} could not be added. Is it a file, not a folder, and is there enough free space?`); }
    coming--; waiting();
  }
}
function buttons() { const has = !composer.empty(); el("stop").hidden = !busy; el("sendbox").hidden = busy && !has; el<HTMLButtonElement>("send").disabled = !has || coming > 0; aimed(has); }

// ---------- who gets the message: Claude, or the crew ----------
const PIN = "sendToCrew", pinned = () => localStorage.getItem(PIN) === "1";
let to: "claude" | "crew" = pinned() ? "crew" : "claude", said: "" | "block" | "refused" | "tip" = "", tipped = sessionStorage.getItem("crewTip") === "1", crewCost = "";
const PLACE = { claude: "Write to Claude... Type @ to point at a thing, a moment, a sound or a subagent", crew: "Notes for the crew, one line for each change. Press N at a moment" };
function aim(t: typeof to) { to = t; if (said !== "tip") under(""); buttons(); }
/** the small line under the box: what must go before the crew can take it, what the app refused, or the one tip */
function under(text: string, kind: typeof said = "", ...does: [string, () => void, string?][]) {
  const t = el("toward"); said = text ? kind : ""; t.hidden = !text; t.className = kind === "tip" ? "tip" : kind ? "warn" : ""; t.replaceChildren(); if (!text) return; t.append(make("span", "", text));
  for (const [w, f, label] of does) { const b = make("button", w === "×" ? "quiet x" : "", w); if (label) { b.setAttribute("aria-label", label); b.title = label; } b.onclick = f; t.append(b); }
}
const listed = (L: string[]) => L.length < 2 ? L.join("") : `${L.slice(0, -1).join(", ")} and ${L.at(-1)}`;
function aimed(has: boolean) {
  const crewNow = to === "crew", s = el("send"), say = el("say");
  el("sendbox").classList.toggle("crew", crewNow); el("composer").classList.toggle("crew", crewNow); s.querySelector("b")!.textContent = crewNow ? "Crew" : "Claude";
  s.setAttribute("aria-label", crewNow ? "Send to the crew" : "Send to Claude"); s.title = crewNow ? "Send to the crew (Enter). Shift+Enter: a new line" : "Send to Claude (Enter). Ctrl+Enter: to the crew. Shift+Enter: a new line";
  say.dataset.placeholder = PLACE[to]; say.setAttribute("aria-label", crewNow ? "Notes for the crew, one line for each change. Type @ to mention something" : "Message to Claude. Type @ to mention something");
  if (said === "block") { const b = composer.notes().blocked; if (!b.length) under(""); else under(`The crew cannot take ${listed(b)}: remove ${b.length === 1 && !b[0].endsWith("s") ? "it" : "them"} from the box, or send it to Claude.`, "block"); }
  if (said === "tip" && (!has || crewNow)) under("");
  if (!said && !tipped && has && !crewNow && composer.notes().moments >= 3) {
    tipped = true; sessionStorage.setItem("crewTip", "1");
    under("Tip: notes like these can go to the crew for almost nothing", "tip", ["Send to the crew instead", () => void toCrew()], ["×", () => { under(""); composer.focus(); }, "Hide this tip"]);
  }
}
/** what a run of the notes crew cost before, for the menu */
async function costOfCrew() {
  try { const d = await (await fetch("/crew")).json(), f = (d?.flows ?? []).find((x: any) => x.id === "apply_notes"), $ = (w: number) => w < 0.01 ? "under 1 cent" : `$${w.toFixed(2)}`;
    crewCost = f?.range && f.range[1] > f.range[0] * 1.15 ? ` A run cost ${$(f.range[0])} to ${$(f.range[1])} so far.` : f?.likely ? ` Last time ${$(f.likely)}.` : ""; } catch { /* keeps what it had */ }
}
let sendMenu: (() => void) | null = null;
function whoMenu() {
  sendMenu = menu(el("sendto"), 320, box => box.append(make("div", "caption", "Who gets your message"),
    choice({ label: "Claude", about: "Thinks with you, can do anything. Costs most.", on: to === "claude", run: () => { localStorage.removeItem(PIN); aim("claude"); composer.focus(); } }),
    choice({ label: "The crew", about: `Does small, clear changes fast, checked by a second agent. Costs almost nothing.${crewCost} Not for questions or new ideas.`, on: to === "crew", run: () => { aim("crew"); composer.focus(); } }),
    make("hr"), choice({ label: "Keep sending to the crew", about: pinned() ? "On: the crew stays chosen" : "Off: after each message to the crew, Claude is chosen again", on: pinned(), run: () => { if (pinned()) localStorage.removeItem(PIN); else { localStorage.setItem(PIN, "1"); aim("crew"); } sendMenu?.(); } }, true),
    make("p", "", "Ctrl+Enter always sends to the crew. Every line of your message is one note.")));
  if (sendMenu) void costOfCrew().then(() => sendMenu?.());
}
/** the box, line by line, to the crew. Nothing is lost: when the app refuses, the box comes back with its reason */
async function toCrew() {
  if (coming || composer.empty()) return; const n = composer.notes();
  if (n.blocked.length) { said = "block"; aimed(true); return; } if (!n.notes.length) return;
  const html = composer.snapshot(); composer.clear(); under(""); let r: Response | null = null;
  try { r = await fetch("/crew", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ do: "start", flow: "apply_notes", notes: n.notes, said: n.said }) }); } catch { /* said below */ }
  if (!r?.ok) { const why = r ? (await r.text()).trim() : "The app's engine did not answer. Is it still running?"; composer.restore(html); under(why || "The crew could not start.", "refused", ["×", () => under(""), "Hide this"]); return; }
  const a = await r.json().catch(() => null); if (a?.run) crew.live(a.run); if (!pinned()) aim("claude"); toEnd();
}
/** the subagents of the crew, the recordings and the files of this chat, for the @ list */
let agentList: { at: number; list: Group["list"] } = { at: 0, list: [] }, recs: typeof agentList = { at: 0, list: [] };
async function fetched(url: string, old: typeof agentList, f: (x: any) => Group["list"]) { if (Date.now() - old.at < 30000) return old; try { const r = await fetch(url); return { at: Date.now(), list: r.ok ? f(await r.json()) : [] }; } catch { return { at: Date.now(), list: [] }; } }
const fromApp = async (): Promise<Group[]> => {
  [agentList, recs] = await Promise.all([fetched("/crew", agentList, d => (Array.isArray(d?.agents) ? d.agents : []).map((a: any) => ({ kind: "agent", id: String(a.id), label: String(a.title || a.id), hint: [a.model ? String(a.model)[0].toUpperCase() + String(a.model).slice(1) : "", a.about].filter(Boolean).join(" · ").slice(0, 90), about: String(a.about || "") }))),
    fetched("/recordings", recs, d => (Array.isArray(d) ? d : []).map((x: any) => ({ kind: "recording", id: String(x.name), label: String(x.name), hint: `${x.analyzed ? "Analyzed" : "Not analyzed yet"}, ${size(x.size)}`, about: `the recording ${x.path}${x.analyzed ? " (analyzed)" : ""}`, file: String(x.path) })))]);
  return [{ caption: "Crew", list: agentList.list }, { caption: "Recordings", list: recs.list }, { caption: "Files of this chat", list: [...given.values()].reverse().map(f => ({ ...fileOf(f, false), hint: size(f.size) })) }];
};

export const changed = () => buttons();
/** writes something into the box, for the owner to send */
export function put(t: string) { composer.put(t); }
export function start(p: Post, about: () => string, picks: () => Group[], note: (s: string) => void) {
  post = p; context = about; tellOwner = note; const log = el("log");
  const send = async () => {
    if (to === "crew") { await toCrew(); return; }
    if (coming || composer.empty()) return; const { text, mentions } = composer.read(), html = composer.snapshot(); composer.clear(); if (said === "refused") under("");
    if (!await post("say", { text, context: context(), mentions, files: mentions.filter(m => m.kind === "file" && m.up).map(m => m.id) })) composer.restore(html);      // nothing written is ever lost
  };
  composer.start({ changed: buttons, send: () => void send(), crew: () => void toCrew(), sources: [picks, fromApp], leave: () => {} });
  el("send").onclick = () => void send(); el("sendto").onclick = whoMenu; el("stop").onclick = () => { stopping = true; tick(); void post("stop", {}); };
  el("team").onclick = toTeam; el("composer").onclick = e => { if (e.target === el("composer")) composer.focus(); };
  el("fresh").onclick = async () => { if (shown.size) { if (atWork() && !await question("Start a new chat?", "Claude is still working: a new chat stops it, and its subagents. The video stays as it is.", "New chat")) return; await post("fresh", {}); } composer.focus(); };
  el("older").onclick = async () => { const L: { id: string; first: string; at: number; lines: number }[] = await (await fetch("/chats")).json(); menu(el("older"), 330, b => b.append(make("div", "caption", "Earlier chats about this video"), ...(L.length ? L.map(c => choice({ label: c.first, about: new Date(c.at * 1000).toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }), run: () => void post("chat_back", { id: c.id }) })) : [make("p", "", "None yet. A chat you leave with \"New chat\" is kept here.")]))); };
  el("model").onclick = models; el("context").onclick = contextMenu; el("usage").onclick = usageMenu; el("folder").onclick = folderMenu;
  el("mode").onclick = () => { menu(el("mode"), 320, b => b.append(make("div", "caption", "What Claude may do"), ...MODES.map(([v, label, about]) => choice({ label, about, on: v === chosen.mode, run: () => void post("choose", { mode: v }) })))); };
  el("attach").onclick = async () => { const a = await post("attach", {}); for (const f of a?.files ?? []) composer.point(fileOf(f, true)); };
  addEventListener("paste", e => { const L = [...(e.clipboardData?.files ?? [])]; if (L.length) { e.preventDefault(); void add(L); } });
  let deep = 0; const has = (e: DragEvent) => !!e.dataTransfer?.types.includes("Files"), off = () => { deep = 0; el("drop").hidden = true; };
  addEventListener("dragenter", e => { if (has(e)) { deep++; close(); el("drop").hidden = false; } }); addEventListener("dragleave", e => { if (has(e) && --deep <= 0) off(); }); addEventListener("dragover", e => { if (has(e)) e.preventDefault(); });
  addEventListener("drop", e => { if (!has(e)) return; e.preventDefault(); off(); void add([...e.dataTransfer!.files]); });
  const down = () => { el("down").hidden = log.scrollHeight - log.scrollTop - log.clientHeight < 200; }; log.onscroll = down; new ResizeObserver(down).observe(el("lines")); el("down").onclick = () => log.scrollTo({ top: log.scrollHeight, behavior: "smooth" });
  for (const b of document.querySelectorAll<HTMLElement>("#hello button[data-say]")) b.onclick = () => put(b.dataset.say ?? "");
  setInterval(() => { tick(); passed(); }, 1000); buttons();
}
