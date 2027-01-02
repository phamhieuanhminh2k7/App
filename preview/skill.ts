// The page of a project: it begins blank, with the chat (Opus) at the side. He sends it files and videos and says what to learn from them; the chat builds the workflow, and its drawing
// comes to stand here to be looked at. Nobody adds, deletes or changes an agent or a resource by hand: whoever wants something else tells the chat.
import { make } from "./menu.js";
import { write } from "./chat.js";
import { Graph, isUpdate, stackOf, stacksOf, stackRows, insideOf, modelName, helpersOf, resOf, agentOf, makerOf, givesOf, readsOf, legend } from "./graph.js";
import type { Skill, Agent, Res, Version } from "./graph.js";
import * as list from "./list.js";
import { credits } from "./credits.js";

type Post = (what: string, body: object) => Promise<any | null>;
type Said = { who: string; text: string; files?: string[] };
type Up = { id: string; name: string; kind: string; size: number; thumb?: string };
type Busy = { busy: boolean; now: string; can_stop: boolean; making?: boolean };
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
let post: Post, S: Skill | null = null, G: Graph, name = "", legendBox: HTMLElement | null = null, round = 0, ups: Up[] = [], coming = 0, later = false, busy: Busy = { busy: false, now: "", can_stop: false };
export const shown = () => name;

// ---------- opening, and what the server says ----------
export async function open(n: string) {
  const other = n !== name, mine = ++round; name = n; if (other) { S = null; G.sel = ""; G.set(null); ups = []; later = false; chips(); took({ busy: false, now: "", can_stop: false }); el("talklines").replaceChildren(); box(); mode(); }
  const get = async (u: string) => { const r = await fetch(`/flow/${u}?name=${encodeURIComponent(n)}`); if (!r.ok) throw new Error(await r.text()); return r.json(); };
  try {
    const [s, c] = await Promise.all([get("skill"), get("skill/chat")]); if (mine !== round) return; say(""); take(s.skill); took(c.busy ?? busy); if (other) { mode(); G.home(); }
    el("talklines").replaceChildren(...(c.lines as Said[]).map(lineOf)); el("talklines").scrollTop = 1e6;
  } catch (e) { if (mine === round) say((e as Error).message || "The app does not answer"); }
}
/** which face the page has: blank with the chat, or the drawing with the chat */
function mode() {
  const n = S?.agents.length ?? 0, m = !S ? "none" : n ? "flow" : "empty", p = el("skillpage"), was = p.dataset.mode; p.dataset.mode = m; if (m !== was && m === "flow") requestAnimationFrame(() => G.home()); el("edit").hidden = m !== "flow" || !(agent() || resource() || stack());
}
function take(s: Skill) {
  const had = S?.name === s.name ? S.agents.length : -1; S = s; G.set(s); const h = el<HTMLInputElement>("sname"); if (document.activeElement !== h) h.value = s.name; el("trustb").hidden = !(s.trusted === false && s.outside); el("legendb").hidden = !s.agents.length;
  if (!el("trustb").hidden) say("Not trusted yet"); else if (el("sstatus").textContent === "Not trusted yet") say(""); mode(); box(); if (had >= 0 && had !== s.agents.length) G.home();
}
let soon = 0;
/** the workflow was changed: by the chat, or in another window */
export function news(n: string) { if (n !== name) return; clearTimeout(soon); soon = window.setTimeout(async () => { const r = await fetch(`/flow/skill?name=${encodeURIComponent(name)}`).catch(() => null); if (r?.ok && n === name) take((await r.json()).skill); }, 120); }
const say = (t: string) => { el("sstatus").textContent = t; };

// ---------- looking at one agent ----------
const agent = () => S && G.sel ? agentOf(S, G.sel) : undefined, resource = () => S && G.sel ? resOf(S, G.sel) : undefined, stack = () => S && G.sel ? stackOf(S, G.sel) : undefined;
function choose(id: string) { G.sel = id; G.paint(); box(); mode(); if (id) requestAnimationFrame(() => G.show(id)); }
const tag = (id: string) => { const r = resOf(S!, id), t = make("button", `tag ${r?.type ?? ""}`, r?.name ?? id); t.onclick = () => choose(id); return t; }, who = (a: Agent) => { const t = make("button", "tag", a.name); t.onclick = () => choose(a.id); return t; };
function kv(...L: ([string, ...(Node | string)[]] | null)[]) { const d = make("div", "kv"); for (const x of L) { if (!x || x.length < 2) continue; const [k, ...v] = x, c = make("div"); c.append(...v); d.append(make("div", "", k), c); } return d; }
const heading = (t: string, ...more: Node[]) => { const d = make("div", "grp", t); d.append(...more); return d; }, day = (at: number) => new Date(at * 1000).toLocaleString("en", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", hour12: false });
/** a long text to read, over the page: the skill the chat builds with, or an earlier version of what an agent wrote */
function sheet(title: string, t: string, ...more: Node[]) {
  document.getElementById("sheet")?.remove(); const d = make("dialog") as HTMLDialogElement, h = make("div", "head"), x = make("button", "quiet", "×"), b = make("div", "body"); d.id = "sheet"; x.setAttribute("aria-label", "Close"); x.onclick = () => d.close(); d.onclose = () => d.remove(); h.append(make("b", "cut", title), make("span", "sp"), ...more, x); b.append(text(t)); d.append(h, b); document.body.append(d); d.showModal(); return d;
}
/** one line for each version of an agent's own part, newest first */
function versions(a: Agent) {
  const box = make("div", "versions");
  for (const v of a.own?.versions ?? []) {
    const d = make("div", `ver${v.v === a.own!.now ? " on" : ""}`), top = make("div", "vt"), go = make("button", "quiet", "Read") as HTMLButtonElement; d.dataset.v = String(v.v);
    const back = (after?: () => void) => { const b = make("button", "quiet", "Go back to this") as HTMLButtonElement; b.onclick = async () => { b.disabled = true; const r = await post("flow/skill/own", { name, agent: a.id, v: v.v }); b.disabled = false; if (r?.ok) after?.(); }; return b; };
    go.onclick = async () => { const r = await fetch(`/flow/skill/own?name=${encodeURIComponent(name)}&agent=${encodeURIComponent(a.id)}&v=${v.v}`).catch(() => null); if (r?.ok) { const s = sheet(`${a.name}, ${v.v ? `version ${v.v}` : "as it was before"}`, (await r.json()).text, ...(v.v === a.own!.now ? [] : [back(() => s.close())])); } };
    top.append(make("b", "", v.v ? `Version ${v.v}` : "Before"), make("span", "faint", [v.video, day(v.at), v.steps ? `${v.steps} steps` : "", v.credits ? credits(v.credits) : "", v.program ? "with a program" : ""].filter(Boolean).join(" · ")), make("span", "sp"), ...(v.v === a.own!.now ? [make("span", "faint", "in use")] : [back()]), go); d.append(top); if (v.changed) d.append(text(v.changed)); box.append(d);
  } return box;
}
/** the box Update: how far the skill of each agent is, and what changed last */
function ofUpdate() {
  const c = make("div", "cols one"), one = make("div"), b = make("button", "", "Update now") as HTMLButtonElement; b.id = "updateb"; b.onclick = async () => { b.disabled = true; const r = await post("flow/skill/update", { name }); b.disabled = false; if (r?.ok) say("The agents bring their skills up to date"); }; one.append(S!.update_off ? make("p", "faint", "Off for now") : b);
  for (const a of S!.agents.filter(a => a.hands && !a.rests)) { const v = a.own?.versions.find(x => x.v === a.own!.now) as Version | undefined, d = make("div", "ver"), top = make("div", "vt"); top.append(who(a), make("span", "faint", !v || !v.v ? a.two_parts ? "no part of its own yet" : "its skill is still in one piece" : [`version ${v.v}`, v.video, v.steps ? `${v.steps} steps` : "", v.credits ? credits(v.credits) : "", v.program ? "with a program" : ""].filter(Boolean).join(" · "))); d.append(top); if (v?.v && v.changed) d.append(text(v.changed)); one.append(d); }
  c.append(one); return c;
}
const text = (t: string) => { const d = make("div", "skilltext"); write(d, t); return d; };
function box() {
  const E = el("edit"), key = `${name}|${G?.sel ?? ""}`, at = E.dataset.of === key ? [...E.querySelectorAll<HTMLElement>(".cols > div")].map(d => d.scrollTop) : []; E.dataset.of = key; E.replaceChildren(); if (!S) return; const a = agent(), r = resource(), k = stack(), h = make("div", "head"), x = make("button", "quiet", "×"); x.setAttribute("aria-label", "Close"); x.id = "eclose"; x.onclick = () => choose("");
  if (a) { const up = k && G.stacked ? make("button", "quiet up", `‹ ${k.name}`) : null; if (up) { up.onclick = () => choose(k!.id); h.append(up); } h.append(make("b", "cut", a.name), make("span", "faint cut", a.about ?? ""), make("span", "sp"), x); E.append(h, ofAgent(a)); } else if (r) { h.append(make("b", "cut", r.name), make("span", "sp"), x); E.append(h, ofResource(r)); } else if (k) { const b = make("div", "body"); h.append(make("b", "cut", k.name), make("span", "faint", `${k.agents.length} agents`), make("span", "sp"), x); b.append(stackRows(k, choose)); E.append(h, b); }
  E.classList.toggle("small", !!r); E.querySelectorAll<HTMLElement>(".cols > div").forEach((d, i) => { d.scrollTop = at[i] ?? 0; });
}
function ofAgent(a: Agent) {
  if (isUpdate(a)) return ofUpdate();
  const c = make("div", "cols agent"), one = make("div"), two = make("div"), none = (t: string) => make("span", "faint", t), fixed = a.fixed.filter(f => f.name !== "kit").map(f => make("span", "tag fixed", f.count > 1 ? `${f.name} (${f.count})` : f.name)), works = make("ol", "works1");
  for (const k of a.steps) { if (k.after) works.append(make("li", "after", `after you approved ${resOf(S!, k.after)?.name ?? ""}`)); for (const w of k.works) works.append(make("li", "", w)); if (k.inside?.length) works.append(insideOf(k)); }
  const back = S!.back.filter(b => b.from === a.id).map(b => agentOf(S!, b.to)).filter(x => !!x) as Agent[];
  one.append(kv(["Works on", a.wants ? a.rests ? `${a.wants}. Not used until you have it` : a.wants : a.kind === "tool" ? a.made_with ?? "Code, no model" : modelName(a.model) + (a.kind === "crew" ? ", a crew" : "") + (helpersOf(a) ? `, ${helpersOf(a)}` : "")], ...(a.helps?.length ? [["Sent by", ...a.helps.map(i => who(agentOf(S!, i)!))] as [string, ...(Node | string)[]]] : [["Reads", ...(readsOf(a).length || fixed.length ? [...readsOf(a).map(tag), ...fixed] : [none("nothing")])], ...(a.later?.length ? [["Begins without", ...a.later.map(tag), none("and fits its work to it when it is there")] as [string, ...(Node | string)[]]] : []), ["Gives", ...givesOf(a).map(tag)], ...(a.side_by_side ? [["Videos at once", "several"] as [string, ...(Node | string)[]]] : [])] as [string, ...(Node | string)[]][]), S!.agents.some(x => x.helps?.includes(a.id)) ? ["Can send", ...S!.agents.filter(x => x.helps?.includes(a.id)).map(x => who(x))] : null, a.named_in ? ["Works when", make("span", "", "it is named in "), tag(a.named_in)] : null, back.length ? ["Sends back to", ...back.map(who)] : null), make("div", "grp", "Works"), works);
  if (a.checks?.length) { one.append(make("div", "grp", "Checked by")); for (const x of a.checks) one.append(make("p", "", x)); }
  if (a.pieces?.length) {
    two.append(make("div", "grp", `Its kit, ${a.pieces.length} finished ${a.pieces.length === 1 ? "piece" : "pieces"}`)); const K = make("div", "kitlist");
    for (const p of a.pieces) { const d = make("div", "kitpiece"); d.append(make("b", "", p.name), make("span", "faint", p.about)); if (p.ready) { const i = make("img") as HTMLImageElement; i.alt = p.name; i.loading = "lazy"; i.src = `/thing?name=${encodeURIComponent(S!.name)}&of=piece&id=${encodeURIComponent(p.id)}&v=${busy.making ? round : 0}`; i.onclick = () => window.open(i.src); d.append(i); } else d.append(make("span", "faint wait", busy.making ? "being drawn" : "not drawn")); K.append(d); }
    two.append(K);
  }
  const parts = !!a.hands && !a.rests; two.append(make("div", "grp", a.kind === "tool" ? "What the code does" : parts && a.two_parts ? "Yours: what the work is, and what you want" : "Skill")); two.append(a.instructions?.trim() ? text(a.instructions) : none(busy.making && a.kind !== "tool" ? "being written" : a.kind === "tool" ? a.code ?? "" : "not written yet")); if (a.rules?.length) { two.append(make("div", "grp", "Learnt rules")); for (const x of a.rules) two.append(make("p", "", x.text)); } c.append(one, two);
  if (parts) { const o = a.own, three = make("div"); c.classList.add("three"); three.append(heading("Its own: how it does the work", ...(o?.now ? [make("span", "faint", ` ${o.text.length.toLocaleString("en")} of ${o.limit.toLocaleString("en")} letters`)] : []))); three.append(o?.now ? text(o.text) : none("written after its next video")); if (o?.versions.length) three.append(heading("What changed"), versions(a)); c.append(three); } return c;
}
function ofResource(r: Res) { const c = make("div", "cols two"), a = make("div"), b = make("div"), m = makerOf(S!, r.id), R = S!.agents.filter(x => !x.hidden && readsOf(x).includes(r.id)); a.append(kv(["What it is", r.about || make("span", "faint", "not said")], ["Kind", r.kind])); b.append(kv(m ? ["Made by", who(m)] : ["Given by", "you, for each video"], ["Read by", ...(R.length ? R.map(who) : [make("span", "faint", "nobody")])], r.gate ? ["Stops", `for your approval${r.off ? `; off since ${r.off.since}` : ""}`] : null)); c.append(a, b); return c; }

// ---------- the chat: one, with Opus, for the whole page ----------
const lineOf = (l: Said) => { const you = l.who === "you", d = make("div", `say${you ? " you" : ""}`), t = make("div", "t"); if (!you) d.append(make("div", "w", l.who)); if (l.files?.length) { const f = make("div", "sent"); f.append(...l.files.map(x => make("span", "tag", x))); d.append(f); } if (l.text) { write(t, l.text); d.append(t); } return d; };
export function told(o: { name: string; agent: string | null; who: string; text: string; files?: string[] }) { if (o.name !== name || o.agent) return; const L = el("talklines"), low = L.scrollHeight - L.scrollTop - L.clientHeight < 60; L.append(lineOf(o)); if (low || o.who === "you") L.scrollTop = 1e6; }
/** the chat works: on what, and whether it can be stopped */
export function works(o: Busy & { name: string }) { if (o.name === name) took(o); }
function took(b: Busy) { busy = b; el("talkbusy").hidden = !b.busy && !b.now; el("talknow").textContent = b.now || "thinking"; el("talkstop").hidden = !b.can_stop; if (S && !b.busy) box(); }
const big = (n: number) => n > 1e9 ? `${(n / 1e9).toFixed(1)} GB` : n > 1e6 ? `${Math.round(n / 1e6)} MB` : `${Math.max(1, Math.round(n / 1e3))} KB`;
/** the files that go with the next message */
function chips() {
  const B = el("talkfiles"); B.hidden = !ups.length && !coming; B.replaceChildren(...ups.map(u => { const c = make("span", "up"), x = make("button", "quiet", "×"); if (u.thumb) { const i = make("img") as HTMLImageElement; i.alt = ""; i.onerror = () => i.remove(); i.src = `/mark/${encodeURIComponent(u.thumb)}`; c.append(i); } x.setAttribute("aria-label", `Take out ${u.name}`); x.onclick = () => { ups = ups.filter(y => y !== u); chips(); }; const n = make("span", "cut", u.name); n.title = u.name; c.append(n, make("small", "", big(u.size)), x); return c; }), ...(coming ? [make("span", "up faint", (coming > 1 ? `Adding ${coming} files` : "Adding the file") + (later ? ", then it is sent" : ""))] : []));
  el<HTMLButtonElement>("talksend").disabled = later;
}
async function add(L: File[]) {
  const n = name; if (!L.length || !S) return; let bad = false; coming += L.length; chips();
  for (const f of L) { const r = await fetch("/upload", { method: "POST", headers: { "Content-Type": "application/octet-stream", "X-Chat": encodeURIComponent(n), "X-Name": encodeURIComponent(f.name) }, body: f }).catch(() => null); if (r?.ok) { const u = await r.json() as Up; if (n === name) ups.push(u); } else { bad = true; say(r ? await r.text() : `${f.name} could not be added`); } coming--; if (bad) later = false; chips(); }      // counted as in only when it stands above the message: else a message leaves without it, and it sticks to the next one
  if (later && !coming && n === name) { later = false; chips(); void send(); }
}
async function send() { const t = el<HTMLTextAreaElement>("talksay"), x = t.value.trim(), F = ups; if (!x && !F.length && !coming || !S) return; if (coming) { later = true; chips(); return; }      // sent by itself as soon as the files are in
  t.value = ""; ups = []; chips(); const on = agent() ?? resource(); if (!await post("flow/skill/chat", { name: S.name, branch: "main", agent: null, text: x, files: F.map(f => f.id), ...(on ? { on: on.id } : {}) })) { t.value = t.value || x; ups = [...F, ...ups]; chips(); } }

export function start(p: Post, note: (t: string) => void) {
  post = p; const page = el("skillpage"), pick = el<HTMLInputElement>("talkpick");
  G = new Graph(el("sview"), el("smini"), true); G.fixed = true; G.onPick = id => choose(id);
  el("newvideo").onclick = () => S && void list.newVideo(S.name); el("trustb").onclick = async () => { if (await list.trust(name)) await open(name); };
  const n = el<HTMLInputElement>("sname"); n.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); n.blur(); } }; n.onchange = async () => { if (!S) return; const was = S.name, to = n.value.trim(); if (!to || to === was) { n.value = was; return; } const a = await post("flow/skill", { name: was, branch: "main", ops: [{ op: "rename", to }] }); if (!a?.ok) { n.value = was; say(a?.why ?? "Not renamed"); return; } name = a.skill.name; S = a.skill; await list.load(); list.go("skill", a.skill.name); };
  el("filesb").onclick = () => { if (S) location.hash = `files/${encodeURIComponent(S.name)}`; };
  el("guideb").onclick = async () => { const r = await fetch("/flow/building").catch(() => null); if (r?.ok) sheet("How a workflow is built", (await r.json()).text); };
  el("legendb").onclick = () => { if (legendBox) { legendBox.remove(); legendBox = null; } else { legendBox = legend(G.skill); el("build").append(legendBox); } el("legendb").classList.toggle("on", !!legendBox); };
  el("talksend").onclick = () => void send(); el("talksay").onkeydown = e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); void send(); } }; el("talkstop").onclick = () => void post("flow/skill/chat_stop", { name });
  el("talkadd").onclick = () => pick.click(); pick.onchange = () => { void add([...pick.files ?? []]); pick.value = ""; };
  const files = (e: DragEvent) => !!e.dataTransfer?.types.includes("Files"); let over = 0; page.addEventListener("dragenter", e => { if (files(e)) { over++; page.classList.add("over"); } }); page.addEventListener("dragleave", e => { if (files(e) && --over <= 0) { over = 0; page.classList.remove("over"); } }); page.addEventListener("dragover", e => { if (files(e)) e.preventDefault(); });
  page.addEventListener("drop", e => { over = 0; page.classList.remove("over"); const L = [...e.dataTransfer?.files ?? []]; if (!L.length) return; e.preventDefault(); void add(L); });
  el("talksay").addEventListener("paste", e => { const L = [...e.clipboardData?.files ?? []]; if (L.length) { e.preventDefault(); void add(L); } });
  addEventListener("keydown", e => { if (page.hidden) return; const t = e.target as HTMLElement; if (/INPUT|TEXTAREA/.test(t.tagName) || t.closest("dialog, .menu")) return; if (e.key === "Escape" && G.sel) choose(""); });
}
