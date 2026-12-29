// The page of a project's workflow: a finished video is given and taken apart in front of him (apart.ts), the chat (Opus) makes the workflow from what was found,
// and the drawing of its agents stands here to be looked at. Nobody adds, deletes or changes an agent or a resource by hand: whoever wants something else tells the chat.
import { make, question } from "./menu.js";
import { write } from "./chat.js";
import { Graph, stackOf, stacksOf, stackRows, insideOf, modelName, resOf, agentOf, makerOf, givesOf, readsOf, legend } from "./graph.js";
import type { Skill, Agent, Res } from "./graph.js";
import * as list from "./list.js";
import { credits } from "./credits.js";
import { Taken } from "./apart.js";
import type { Apart } from "./apart.js";

type Post = (what: string, body: object) => Promise<any | null>;
type Said = { who: string; text: string };
type Busy = { busy: boolean; now: string; can_stop: boolean; making?: boolean };
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
let post: Post, S: Skill | null = null, G: Graph, T: Taken, name = "", legendBox: HTMLElement | null = null, round = 0, wide = false, busy: Busy = { busy: false, now: "", can_stop: false };
export const shown = () => name;

// ---------- opening, and what the server says ----------
export async function open(n: string) {
  const other = n !== name, mine = ++round; name = n; if (other) { S = null; G.sel = ""; G.set(null); T.project = n; T.has = false; T.maker = ""; T.set(null); wide = false; took({ busy: false, now: "", can_stop: false }); el("talklines").replaceChildren(); box(); mode(); }
  const get = async (u: string) => { const r = await fetch(`/flow/${u}?name=${encodeURIComponent(n)}`); if (!r.ok) throw new Error(await r.text()); return r.json(); };
  try {
    const [s, a, c] = await Promise.all([get("skill"), get("apart"), get("skill/chat")]); if (mine !== round) return; say(""); T.project = n; T.from = a.from ?? ""; take(s.skill); if (other || T.a?.id !== a.apart?.id) T.set(a.apart); took(c.busy ?? busy); if (other) { mode(); G.home(); }
    el("talklines").replaceChildren(...(c.lines as Said[]).map(lineOf)); el("talklines").scrollTop = 1e6;
  } catch (e) { if (mine === round) say((e as Error).message || "The app does not answer"); }
}
/** which face the page has: nothing yet, the video being taken apart, or the drawing with the video folded beside it */
function mode() {
  const n = S?.agents.length ?? 0, m = !S ? "none" : wide || !n ? T.a ? "apart" : "empty" : "flow", p = el("skillpage"), was = p.dataset.mode; p.dataset.mode = m; if (m !== "apart") T.rest(); if (m !== was) { T.draw(true); if (m === "flow") requestAnimationFrame(() => G.home()); } el("edit").hidden = m !== "flow" || !(agent() || resource() || stack());
}
function take(s: Skill) {
  const had = S?.name === s.name ? S.agents.length : -1; S = s; T.has = s.agents.length > 0; G.set(s); const h = el<HTMLInputElement>("sname"); if (document.activeElement !== h) h.value = s.name; el("trustb").hidden = !(s.trusted === false && s.outside); el("legendb").hidden = !s.agents.length;
  if (!el("trustb").hidden) say("Not trusted yet"); else if (el("sstatus").textContent === "Not trusted yet") say(""); if (had === 0 && s.agents.length) wide = false; mode(); box(); if (had >= 0 && had !== s.agents.length) G.home(); T.soon();
}
let soon = 0;
/** the workflow was changed: by the chat, or in another window */
export function news(n: string) { if (n !== name) return; clearTimeout(soon); soon = window.setTimeout(async () => { const r = await fetch(`/flow/skill?name=${encodeURIComponent(name)}`).catch(() => null); if (r?.ok && n === name) take((await r.json()).skill); }, 120); }
/** something of the video was found */
export function found(o: { name: string; path?: (string | number)[]; value?: unknown; all?: Apart }) { if (o.name !== name) return; const none = !T.a; T.news(o); if (none && T.a) mode(); }
const say = (t: string) => { el("sstatus").textContent = t; };

// ---------- looking at one agent ----------
const agent = () => S && G.sel ? agentOf(S, G.sel) : undefined, resource = () => S && G.sel ? resOf(S, G.sel) : undefined, stack = () => S && G.sel ? stackOf(S, G.sel) : undefined;
function choose(id: string) { G.sel = id; G.paint(); box(); mode(); if (id) requestAnimationFrame(() => G.show(id)); }
const tag = (id: string) => { const r = resOf(S!, id), t = make("button", `tag ${r?.type ?? ""}`, r?.name ?? id); t.onclick = () => choose(id); return t; }, who = (a: Agent) => { const t = make("button", "tag", a.name); t.onclick = () => choose(a.id); return t; };
function kv(...L: ([string, ...(Node | string)[]] | null)[]) { const d = make("div", "kv"); for (const x of L) { if (!x || x.length < 2) continue; const [k, ...v] = x, c = make("div"); c.append(...v); d.append(make("div", "", k), c); } return d; }
const text = (t: string) => { const d = make("div", "skilltext"); write(d, t); return d; };
function box() {
  const E = el("edit"), key = `${name}|${G?.sel ?? ""}`, at = E.dataset.of === key ? [...E.querySelectorAll<HTMLElement>(".cols > div")].map(d => d.scrollTop) : []; E.dataset.of = key; E.replaceChildren(); if (!S) return; const a = agent(), r = resource(), k = stack(), h = make("div", "head"), x = make("button", "quiet", "×"); x.setAttribute("aria-label", "Close"); x.id = "eclose"; x.onclick = () => choose("");
  if (a) { const up = k && G.stacked ? make("button", "quiet up", `‹ ${k.name}`) : null; if (up) { up.onclick = () => choose(k!.id); h.append(up); } h.append(make("b", "cut", a.name), make("span", "faint cut", a.about ?? ""), make("span", "sp"), x); E.append(h, ofAgent(a)); } else if (r) { h.append(make("b", "cut", r.name), make("span", "sp"), x); E.append(h, ofResource(r)); } else if (k) { const b = make("div", "body"); h.append(make("b", "cut", k.name), make("span", "faint", `${k.agents.length} agents`), make("span", "sp"), x); b.append(stackRows(k, choose)); E.append(h, b); }
  E.classList.toggle("small", !!r); E.querySelectorAll<HTMLElement>(".cols > div").forEach((d, i) => { d.scrollTop = at[i] ?? 0; });
}
function ofAgent(a: Agent) {
  const c = make("div", "cols agent"), one = make("div"), two = make("div"), none = (t: string) => make("span", "faint", t), fixed = a.fixed.filter(f => f.name !== "kit").map(f => make("span", "tag fixed", f.count > 1 ? `${f.name} (${f.count})` : f.name)), works = make("ol", "works1");
  for (const k of a.steps) { if (k.after) works.append(make("li", "after", `after you approved ${resOf(S!, k.after)?.name ?? ""}`)); for (const w of k.works) works.append(make("li", "", w)); if (k.inside?.length) works.append(insideOf(k)); }
  const back = S!.back.filter(b => b.from === a.id).map(b => agentOf(S!, b.to)).filter(x => !!x) as Agent[];
  one.append(kv(["Works on", a.wants ? `${a.wants}. Until you have it: ${modelName(a.model)}, from stills, without sound` : a.kind === "tool" ? a.made_with ?? "Code, no model" : modelName(a.model) + (a.kind === "crew" ? ", a crew" : "")], ...(a.helps?.length ? [["Sent by", ...a.helps.map(i => who(agentOf(S!, i)!))] as [string, ...(Node | string)[]]] : [["Reads", ...(readsOf(a).length || fixed.length ? [...readsOf(a).map(tag), ...fixed] : [none("nothing")])], ["Gives", ...givesOf(a).map(tag)]] as [string, ...(Node | string)[]][]), S!.agents.some(x => x.helps?.includes(a.id)) ? ["Can send", ...S!.agents.filter(x => x.helps?.includes(a.id)).map(x => who(x))] : null, a.named_in ? ["Works when", make("span", "", "it is named in "), tag(a.named_in)] : null, back.length ? ["Sends back to", ...back.map(who)] : null), make("div", "grp", "Works"), works);
  if (a.checks?.length) { one.append(make("div", "grp", "Checked by")); for (const x of a.checks) one.append(make("p", "", x)); }
  if (a.pieces?.length) {
    two.append(make("div", "grp", `Its kit, ${a.pieces.length} finished ${a.pieces.length === 1 ? "piece" : "pieces"}`)); const K = make("div", "kitlist");
    for (const p of a.pieces) { const d = make("div", "kitpiece"); d.append(make("b", "", p.name), make("span", "faint", p.about)); if (p.ready) { const i = make("img") as HTMLImageElement; i.alt = p.name; i.loading = "lazy"; i.src = `/thing?name=${encodeURIComponent(S!.name)}&of=piece&id=${encodeURIComponent(p.id)}&v=${busy.making ? round : 0}`; i.onclick = () => window.open(i.src); d.append(i); } else d.append(make("span", "faint wait", busy.making ? "being drawn" : "not drawn")); K.append(d); }
    two.append(K);
    if (!busy.making && !busy.now && a.pieces.some(p => !p.ready)) { const b = make("button", "bs", "Draw what is missing"); b.id = "drawmissing"; b.onclick = () => void post("flow/skill/kit", { name: S!.name }); two.append(b); }
  }
  two.append(make("div", "grp", a.kind === "tool" ? "What the code does" : "Skill")); two.append(a.instructions?.trim() ? text(a.instructions) : none(busy.making && a.kind !== "tool" ? "being written" : a.kind === "tool" ? a.code ?? "" : "not written yet")); if (a.rules?.length) { two.append(make("div", "grp", "Learnt rules")); for (const x of a.rules) two.append(make("p", "", x.text)); } c.append(one, two); return c;
}
function ofResource(r: Res) { const c = make("div", "cols two"), a = make("div"), b = make("div"), m = makerOf(S!, r.id), R = S!.agents.filter(x => !x.hidden && readsOf(x).includes(r.id)); a.append(kv(["What it is", r.about || make("span", "faint", "not said")], ["Kind", r.kind])); b.append(kv(m ? ["Made by", who(m)] : ["Given by", "you, for each video"], ["Read by", ...(R.length ? R.map(who) : [make("span", "faint", "nobody")])], r.gate ? ["Stops", `for your approval${r.off ? `; off since ${r.off.since}` : ""}`] : null)); c.append(a, b); return c; }

// ---------- the chat: one, with Opus, for the whole page ----------
const lineOf = (l: Said) => { const you = l.who === "you", d = make("div", `say${you ? " you" : ""}`), t = make("div", "t"); if (!you) d.append(make("div", "w", l.who)); write(t, l.text); d.append(t); return d; };
export function told(o: { name: string; agent: string | null; who: string; text: string }) { if (o.name !== name || o.agent) return; const L = el("talklines"), low = L.scrollHeight - L.scrollTop - L.clientHeight < 60; L.append(lineOf(o)); if (low || o.who === "you") L.scrollTop = 1e6; }
/** the chat works: on what, and whether it can be stopped */
export function works(o: Busy & { name: string }) { if (o.name === name) took(o); }
function took(b: Busy) { busy = b; el("talkbusy").hidden = !b.busy && !b.now; el("talknow").textContent = b.now || "thinking"; el("talkstop").hidden = !b.can_stop; T.maker = b.making ? "works" : ""; T.soon(); if (S && !b.busy) box(); }
async function send() { const t = el<HTMLTextAreaElement>("talksay"), x = t.value.trim(); if (!x || !S) return; t.value = ""; const on = agent() ?? resource(); if (!await post("flow/skill/chat", { name: S.name, branch: "main", agent: null, text: x, ...(on ? { on: on.id } : {}) })) t.value = t.value || x; }
async function maker() { if (!S || S.agents.length && !await question("Make the workflow anew?", "The agents that stand here now are kept in Files.", "Make it anew")) return; if (await post("flow/skill/make", { name: S.name })) { T.maker = "works"; T.soon(); } }

export function start(p: Post, note: (t: string) => void) {
  post = p; const page = el("skillpage"); T = new Taken(el("ref"), { post, note, make: () => void maker(), flow: () => { wide = false; mode(); }, wide: () => { wide = true; mode(); T.draw(true); } });
  G = new Graph(el("sview"), el("smini"), true); G.fixed = true; G.onPick = id => choose(id);
  el("newvideo").onclick = () => S && void list.newVideo(S.name); el("trustb").onclick = async () => { if (await list.trust(name)) await open(name); };
  const n = el<HTMLInputElement>("sname"); n.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); n.blur(); } }; n.onchange = async () => { if (!S) return; const was = S.name, to = n.value.trim(); if (!to || to === was) { n.value = was; return; } const a = await post("flow/skill", { name: was, branch: "main", ops: [{ op: "rename", to }] }); if (!a?.ok) { n.value = was; say(a?.why ?? "Not renamed"); return; } if (T.a) T.a.project = a.skill.name; name = T.project = a.skill.name; S = a.skill; await list.load(); list.go("skill", a.skill.name); };
  el("filesb").onclick = () => { if (S) location.hash = `files/${encodeURIComponent(S.name)}`; };
  el("legendb").onclick = () => { if (legendBox) { legendBox.remove(); legendBox = null; } else { legendBox = legend(G.skill); el("build").append(legendBox); } el("legendb").classList.toggle("on", !!legendBox); };
  el("talksend").onclick = () => void send(); el("talksay").onkeydown = e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); void send(); } }; el("talkstop").onclick = () => void post("flow/skill/chat_stop", { name });
  page.addEventListener("drop", e => { const f = e.dataTransfer?.files?.[0]; if (!f || !S) return; e.preventDefault(); void T.send(f); });
  addEventListener("keydown", e => { if (page.hidden) return; const t = e.target as HTMLElement; if (/INPUT|TEXTAREA/.test(t.tagName) || t.closest("dialog, .menu")) return; if (e.key === "Escape" && G.sel) choose(""); if (page.dataset.mode === "apart" && T.a && (e.key === "ArrowLeft" || e.key === "ArrowRight") && t.tagName !== "VIDEO") { T.jump(T.at + (e.key === "ArrowLeft" ? -1 : 1) * (e.shiftKey ? 1 : .1)); e.preventDefault(); } });
}
/** the page is left: nothing goes on playing behind another one */
export const leave = () => T?.rest();
