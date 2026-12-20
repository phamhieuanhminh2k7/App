// The page "Skills" (the code still says format): one kind of video of one channel, how it is made, what it learnt, and what waits for the owner.
import { make, question } from "./menu.js";
import * as crew from "./crew.js";
import * as smake from "./skillmake.js";
import * as skillrun from "./skillrun.js";
import { cr, credits } from "./credits.js";
import * as sound from "./skillsound.js";
import * as canvas from "./canvas.js";

type Post = (what: string, body: object) => Promise<any | null>;
type Path = { now: string; steps: { id: string; title: string; state: "done" | "now" | "later"; count: string }[]; next: { label: string; do: "learn" | "video" | "ask" | "waiting"; why: string; text: string } };
type Need = { trusted?: boolean; note?: string; id: string; what: string; why: string; kind: string; required: boolean; many: boolean; files: string[]; there: boolean; instead?: string; where?: string };
/** the app sets these: a new video with this skill, and a message for Claude in the chat */
export const hooks = { video: (_name: string) => {}, ask: (_text: string) => {} };
type Price = { flagship: number | null; now: number | null; measured: boolean };
export type Card = { name: string; channel: string; about: string; created: string; stage: "learning" | "flagship" | "trial" | "auto"; stands: string; more: string; examples: number; runs: number; waiting: number; price: Price; version: number; read: boolean; file?: string | null; gone?: boolean; title?: string; path?: Path };
type Finding = { id: string; area: string; what: string; why: string; videos: string; try?: string };
type Example = { n: string; title: string; brief: string; notes: string[]; cost: number | null; seconds: number; project: string; length: number | null; video: string | null };
type Job = { id: string; what: string; who: string; level: string; price: number | null; before: number | null; before_who: string; score: number | null; best: number | null; verdict: string; runs: number; proven?: boolean | null };
type Version = { version: number; why: string; saved: string; who: Record<string, string>; price: number | null; kept?: boolean };
type Rule = { id: string; rule: string; scope: string; jobs: string[]; sure: string; source: { note?: string; video?: string; how?: string }; added: string; active: boolean };
type Item = { id: string; kind: "compare" | "tryout" | "taste" | "watch" | "question" | "listen"; ref?: string | null; question: string; videos: { label: string; path: string }[]; moments: number[]; why: string; made: string; choices?: string[]; scope_question?: boolean; answer: null | { choice: string; note: string; when: string } };
type Made = { id: string; title: string; state: string; worth: number; seconds: number | null; video: string; note: string; until?: string | null; until_at?: number | null; left: number; goes_on: boolean };
type Detail = Card & { kinds?: { name: string; what: string }[]; made?: Made[]; gone?: boolean; privacy?: string[]; about_skill?: string; needs: Need[]; proven: Record<string, boolean>; style: string; reader: string; summary: string; sure: Finding[]; unsure: Finding[]; open: string[]; tryouts: unknown[]; examples: Example[]; jobs: Job[]; versions: Version[]; current: number; rules: Rule[]; queue: Item[] };
export type Work = { id: string; format: string; kind: string; title: string; state: "run" | "done" | "failed" | "stopped"; step: number; steps: number; now: string; started: number; ended: number | null; worth: number };

type Draft = { name: string; title: string; about: string; draft: true; created: string; missing: number };
let post: Post, note: (t: string) => void, page: HTMLElement | null = null, list: { formats: Card[]; drafts?: Draft[]; work: Work[]; waiting: number; problem?: string | null; running?: string | null } = { formats: [], work: [], waiting: 0 };
let current: string | null = null, detail: Detail | null = null, round = 0, dirty = false, making = false;
const works = new Map<string, Work>(), learning = new Map<string, any>();
const TABS: [string, string][] = [["what", "What it is"], ["workflow", "Workflow"], ["needs", "Resources"], ["voice", "Voice"], ["log", "Log"], ["examples", "Examples"], ["learned", "Learned"], ["waiting", "Waiting for you"]];

// ---------- words ----------
/** "meme_short" -> "Meme short" */
export const pretty = (n: string) => { const s = n.replaceAll("_", " ").trim(); return s.charAt(0).toUpperCase() + s.slice(1); };
const usd = (n: number) => cr(n);
const clock = (s: number) => `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, "0")}`;
const day = (s: string) => { const d = new Date(`${s.slice(0, 10)}T12:00`); return isNaN(+d) ? s : d.toLocaleDateString("en-GB", { day: "numeric", month: "short" }); };
const plural = (n: number, one: string, many: string) => `${n} ${n === 1 ? one : many}`;
const prices = (p: Price) => {
  const a = p.flagship === null ? "flagship cost not measured yet" : `${usd(p.flagship)} with the flagship`, b = p.now === null ? "not measured yet" : `${usd(p.now)}${p.measured ? "" : " (estimated)"}`;
  return `One video: ${a}, now ${b}`;
};
const WHO: Record<string, string> = { code: "The app itself (free)", haiku: "Haiku (cheapest)", sonnet: "Sonnet", opus: "Opus (strongest)", fable: "Fable" };
const who = (w: string) => { const t = make("span", `mtag m-${w}`, WHO[w] ?? w); return t; };
const names = (t: string) => t.replace(/\b(haiku|sonnet|opus|fable)( L\d)?\b/gi, (_, m: string) => m.charAt(0).toUpperCase() + m.slice(1).toLowerCase());
function verdict(v: string): [string, string] {
  const k = "much cheaper loses quality", at = v.indexOf(k), first = (at >= 0 ? v.slice(0, at) : v).replace(/[;,.:\s]+$/, ""), rest = at >= 0 ? v.slice(at + k.length).replace(/^[:\s]+/, "") : "";
  const main = first.startsWith("comes down a lot") ? "Comes down a lot at the same quality" : first.startsWith("comes down a little") ? "Comes down a little at the same quality" : first.startsWith("stays with the strong model") ? "Stays with the strong model" : first ? first.charAt(0).toUpperCase() + first.slice(1) : "";
  return [main, at >= 0 ? `Much cheaper is possible, but loses quality: ${names(rest)}` : ""];
}
const btn = (text: string, cls: string, fn: () => void) => { const b = make("button", cls, text); b.onclick = fn; return b; };

// ---------- small markdown: headings, bullets, paragraphs ----------
function inline(to: HTMLElement, t: string) { for (const part of t.split(/(\*\*[^*]+\*\*|`[^`]+`)/)) { if (!part) continue; if (part.startsWith("**") && part.length > 4) to.append(make("b", "", part.slice(2, -2))); else if (part.startsWith("`") && part.length > 2) to.append(make("code", "", part.slice(1, -1))); else to.append(part); } }
function md(text: string) {
  const box = make("div", "fmd"); let ul: HTMLElement | null = null, p: string[] = [], first = true;
  const flush = () => { if (p.length) { const e = make("p"); inline(e, p.join(" ")); box.append(e); p = []; } };
  for (const raw of text.split("\n")) {
    const l = raw.trim(), h = /^(#{1,3})\s+(.*)$/.exec(l), b = /^[-*]\s+(.*)$/.exec(l);
    if (h) { flush(); ul = null; if (!(first && h[1].length === 1)) { const e = make(`h${h[1].length + 2}`); inline(e, h[2]); box.append(e); } }
    else if (b) { flush(); if (!ul) { ul = make("ul"); box.append(ul); } const li = make("li"); inline(li, b[1]); ul.append(li); }
    else if (!l) { flush(); ul = null; } else { ul = null; p.push(l); }
    if (l) first = false;
  }
  flush(); return box;
}

// ---------- the module ----------
export function start(p: Post, n: (t: string) => void) { post = p; note = n; void load().then(() => { if (shown()) paint(); }).catch(() => {}); }
const shown = () => !!page?.isConnected && !!page.querySelector(".formats");
async function load() {
  const r = await fetch("/formats"); if (!r.ok) throw new Error("no"); list = await r.json(); for (const w of list.work) works.set(w.id, w); badge();
}
function badge() { const b = document.querySelector<HTMLElement>("#home .rail [data-view=formats]"); if (!b) return; b.querySelector(".badge")?.remove(); const n = list.waiting; if (n > 0) { const s = make("span", "badge", String(n)); s.title = `${plural(n, "thing waits", "things wait")} for you`; s.setAttribute("aria-label", `${n} waiting for you`); b.append(s); } }
export async function draw(to: HTMLElement) {
  page = to; const mine = ++round; to.replaceChildren(make("div", "formats", "")); to.querySelector(".formats")!.append(make("div", "f-wait", "Reading the skills..."));
  try { await load(); if (current) await loadOne(current); } catch { if (mine === round) to.replaceChildren(wrap(make("h1", "", "Skills"), make("div", "nothing", "The skills could not be read. Is the app's engine still running?"))); return; }
  if (mine === round) paint();
}
function wrap(...c: HTMLElement[]) { const b = make("div", "formats"); b.append(...c); return b; }
async function loadOne(name: string) { const r = await fetch(`/format?name=${encodeURIComponent(name)}`); if (!r.ok) { current = null; detail = null; return; } detail = await r.json(); }
/** news: something about the formats changed */
export async function news() {
  try { await load(); if (current && shown()) await loadOne(current); } catch { return; }
  if (!shown()) return; if (making) { smake.update(); return; }
  const cv = page!.querySelector<HTMLElement>(".skc"); if (cv) { cv.dispatchEvent(new Event("canvas-again")); return; }
  const typing = [...page!.querySelectorAll("textarea")].some(t => t.value.trim()) || [...page!.querySelectorAll("video")].some(v => !v.paused);      // do not take away what the owner is doing
  if (typing || document.querySelector("dialog[open]")) { dirty = true; return; } paint();
}
/** long background work: live lines on the cards and on the format's page */
export function work(w: Work) {
  const was = works.get(w.id); works.set(w.id, w);
  if (was?.state === "run" && w.state !== "run") note(w.state === "done" ? `${w.title}: done.` : w.state === "failed" ? `${w.title}: it did not work out. ${w.now}`.trim() : `${w.title}: stopped.`);
  paintWork();
}
const running = (fmt?: string) => [...works.values()].filter(w => w.state === "run" && (!fmt || w.format === fmt));
function workLine(w: Work, stop = false) {
  const l = make("div", "fwork"), t = make("span", "", `${w.title || "Working"}${w.steps ? ` (${w.step} of ${w.steps})` : ""}${w.now ? `: ${w.now}` : ""}`); l.append(make("i"), t);
  if (stop) { const b = btn("Stop", "quiet", () => void post("format", { do: "stop", id: w.id })); b.title = "Stops it. What is done so far stays"; l.append(b); } return l;
}
function paintWork() {
  if (!shown()) return;
  for (const s of page!.querySelectorAll<HTMLElement>(".fwork-slot")) { const L = running(s.dataset.format || undefined); s.replaceChildren(...L.map(w => workLine(w, s.classList.contains("stoppable")))); s.hidden = !L.length; }
}

// ---------- the list ----------
function paint() {
  if (!page) return; dirty = false; const at = page.scrollTop;
  page.replaceChildren(making ? creating() : current && (detail || isDraft(current)) ? (detail && sessionStorage.getItem("skillView") === "list" ? one(detail) : canvasPage(current)) : many()); page.scrollTop = at; paintWork();
}
function creating() {
  return smake.page({ post, note, back: leave, open: n => { making = false; smake.leave(); smake.reset(); void open(n); }, skillOf: n => { const c = list.formats.find(x => x.name === n); return c ? { waiting: c.waiting, file: c.file ?? null } : null; }, reload: async () => { await load().catch(() => {}); } });
}
function many() {
  const head = make("div", "head"), grid = make("div", "fgrid"), fresh = btn("", "new main", () => void createOne()), have = btn("Open a skill file...", "", async () => { const f = await post("skill", { do: "pick_skill" }); if (!f?.file) return; const a = await post("skill", { do: "open", file: f.file }); if (a?.name) { note(`Opened the skill ${pretty(a.name)}.`); await load().catch(() => {}); await open(a.name); } });
  fresh.innerHTML = `<svg viewBox="0 0 16 16"><path d="M8 3v10M3 8h10"/></svg>`; fresh.append(make("span", "", "Create a skill")); const acts = make("div", "fact"); acts.append(have); head.append(make("h1", "", "Skills"), acts); const start = make("div", "start"); start.append(fresh, make("p", "", "Starts empty at once. Then plug in what it learns from, what it keeps and what each video needs."));
  grid.setAttribute("role", "list"); const top: HTMLElement[] = [];
  if (list.problem) top.push(make("p", "fsaid warn-t", list.problem));
  if (list.running) { const r = make("div", "fbusy"), b = btn("See how far it is", "main", () => void open(list.running!)); r.append(make("span", "", `The skill ${pretty(list.running)} is being made right now.`), b); top.push(r); }
  for (const d of list.drafts ?? []) grid.append(draftCard(d));
  for (const c of list.formats) grid.append(cardOf(c));
  if (!list.formats.length && !list.problem) grid.append(make("div", "nothing", "No skills yet. Make the first one with \"Create a skill\", or open a skill file you already have with \"Open a skill file\"."));
  return wrap(head, start, make("p", "f-about", "A skill is one kind of video of one channel, kept in one file. The first videos are made with the strongest model and your notes; then the cheaper crew learns to make it the same way."), ...top, grid);
}
const pathDots = (p: Path) => { const r = make("span", "fdots"); r.setAttribute("aria-hidden", "true"); for (const x of p.steps) r.append(make("i", `d-${x.state}`)); return r; };
/** the five stages of a skill, where it stands, and one button for the next step */
function pathBox(f: Detail) {
  const p = f.path, box = make("section", "fpath"); if (!p) return box; box.setAttribute("aria-label", "The path of this skill");
  const row = make("ol", "fsteps"); for (const x of p.steps) { const li = make("li", `fstep s-${x.state}`); li.append(make("b", "", x.title), make("small", "", x.count)); if (x.state === "now") li.setAttribute("aria-current", "step"); row.append(li); }
  const n = p.next, go = btn(n.label, "main", async () => {
    if (n.do === "video") { if (p.now === "first") hooks.video(f.name); else void skillrun.open(post, note, f.name, f.title || pretty(f.name)); } else if (n.do === "ask") hooks.ask(n.text); else if (n.do === "waiting") { sessionStorage.setItem("formatsTab", "waiting"); paint(); page?.querySelector(".fitem")?.scrollIntoView({ block: "start" }); }
    else { const a = await post("skill", { do: "pick_videos" }); const got: string[] = a?.files ?? []; if (!got.length) return; const r = await post("format", { do: "learn", name: f.name, videos: got }); if (r?.estimate) { note(r.estimate.words); await news(); } }
  });
  box.append(row, go); if (n.why) box.append(make("small", "fhint", n.why)); return box;
}
const pill = (c: Pick<Card, "stage" | "stands">) => make("span", `fpill st-${c.stage}`, c.stands);
function cardOf(c: Card) {
  const b = make("button", "fcard"), top = make("span", "ftop"), meta = make("span", "fmeta");
  b.setAttribute("role", "listitem"); b.onclick = () => void open(c.name);
  const tt = make("b", "", c.title || pretty(c.name)); tt.title = tt.textContent ?? ""; top.append(tt, pill(c)); b.append(top);
  if (c.channel) b.append(make("small", "fchan", c.channel)); b.append(make("span", "fmore", c.more));
  meta.append(make("span", "", plural(c.examples, "example", "examples")), make("span", "", prices(c.price))); b.append(meta);
  if (c.waiting > 0) b.append(make("span", "pill warn fwait", `${c.waiting} waiting for you`));
  if (c.path) { const st = c.path.steps.find(x => x.id === c.path!.now); b.append(make("span", "fpath-line", st ? `${st.title}: ${st.count}` : "")); b.append(pathDots(c.path)); }
  b.append(make("small", "ffile-path", c.file ?? "No file yet")); if (c.gone) b.append(make("span", "pill warn", "The file is gone from its place"));
  const slot = make("span", "fwork-slot"); slot.dataset.format = c.name; slot.hidden = true; b.append(slot); return b;
}
async function open(name: string) { current = name; round++; detail = null; if (!isDraft(name)) try { await loadOne(name); } catch { note("This skill could not be read."); current = null; } paint(); page?.scrollTo(0, 0); }
const isDraft = (n: string) => !!list.drafts?.some(d => d.name === n) && !list.formats.some(c => c.name === n);
async function createOne() { const a = await post("skill", { do: "canvas_new" }); if (!a?.name) return; await load().catch(() => {}); await open(a.name); }
function draftCard(d: Draft) {
  const b = make("button", "fcard fdraft"), top = make("span", "ftop"); b.setAttribute("role", "listitem"); b.onclick = () => void open(d.name);
  const tt = make("b", "", d.title); tt.title = d.title; top.append(tt, make("span", "fpill st-learning", "Not made yet")); b.append(top);
  b.append(make("span", "fmore", d.about || "Open it to plug in what it learns from."), make("span", d.missing ? "pill warn fwait" : "pill fwait", d.missing ? `${d.missing} thing${d.missing === 1 ? " is" : "s are"} not plugged in yet` : "Ready to build"), make("small", "ffile-path", "No file yet")); return b;
}
function leave() { making = false; smake.leave(); current = null; detail = null; round++; void load().then(() => paint()).catch(() => paint()); }

// ---------- one format ----------
function one(f: Detail) {
  const head = make("div", "head fhead"), back = btn("", "quiet fback", leave); back.innerHTML = `<svg viewBox="0 0 16 16"><path d="M10 3 5 8l5 5"/></svg>`; back.append("Skills"); back.setAttribute("aria-label", "Back to all skills");
  const title = make("div", "ftitle"), h = make("h1", "", f.title || pretty(f.name)); title.append(h, pill(f)); head.append(back, title);
  const sub = make("div", "fsub"), box0: HTMLElement[] = []; if (f.gone) { const g = make("div", "fbusy warn"); g.append(make("span", "", "The file of this skill is gone from its place. The app still has what it learnt."), btn("Write the file again", "main", async () => { if (await post("skill", { do: "save", name: f.name })) { note("The file is written again."); await news(); } })); box0.push(g); } const file = list.formats.find(c => c.name === f.name)?.file; sub.append(make("span", "ffile-path", file ?? "No file yet")); if (f.channel) sub.append(make("span", "", f.channel)); sub.append(make("span", "", prices(f.price))); if ((f.current ?? f.version) != null) sub.append(make("span", "", `Version ${f.current ?? f.version}`));
  const box = wrap(head, make("p", "f-about", f.about_skill || f.more), sub, ...box0);
  const fa = make("div", "row smk-row"); fa.append(...(f.path?.next.do === "video" || f.path?.now === "first" ? [] : [btn("Make a video with this skill...", "main", () => void skillrun.open(post, note, f.name, f.title || pretty(f.name)))]), btn("Show the file in its folder", "", () => void post("skill", { do: "reveal", name: f.name })), btn("Save a copy to...", "", async () => { const p = await post("skill", { do: "pick_save", name: f.name }); if (!p?.file) return; const r = await post("skill", { do: "save", name: f.name, file: p.file }); if (r?.file) note(`Saved a copy: ${r.file}`); }), (() => { const b = btn("Save a copy to share...", "", async () => { const p = await post("skill", { do: "pick_save", name: f.name }); if (!p?.file) return; const r = await post("skill", { do: "save", name: f.name, file: p.file, share: true }); if (r?.file) note(`Saved a copy to share: ${r.file}. It leaves out your own recordings and the words from them.`); }); b.title = "A copy without the paths and words of your own recordings, safe to give to someone"; return b; })()); box.append(fa);
  if (f.privacy?.length) box.append(make("p", "fhint", `Some private words may still be inside this skill: ${f.privacy.join("; ")}. Look before you share it.`));
  const live = make("div", "fwork-slot stoppable"); live.dataset.format = f.name; live.hidden = true; box.append(live);
  const run = learning.get(f.name); if (run) { const c = make("div", "flearn"); c.append(make("div", "caption", "The crew is watching the videos"), crew.card(run)); box.append(c); }
  box.append(pathBox(f));
  const tabs = make("div", "levels ftabs"), body = make("div", "fbody"), want = sessionStorage.getItem("formatsTab") || "what", cur = TABS.some(t => t[0] === want) ? want : "what";
  tabs.setAttribute("role", "tablist");
  const waiting = f.queue.filter(q => !q.answer).length;
  for (const [k, t] of TABS) { const b = make("button", k === cur ? "on" : "", k === "waiting" && waiting ? `${t} (${waiting})` : t); b.setAttribute("role", "tab"); b.setAttribute("aria-selected", String(k === cur)); b.onclick = () => { sessionStorage.setItem("formatsTab", k); paint(); }; tabs.append(b); }
  const sctx = { post, note, again: () => void news(), ask: (t: string) => hooks.ask(t) };
  body.append(cur === "what" ? tabWhat(f) : cur === "workflow" ? tabWorkflow(f) : cur === "needs" ? sound.tabResources(f.name, sctx, f.needs.length ? [...tabNeeds(f).children] as HTMLElement[] : []) : cur === "voice" ? sound.tabVoice(f.name, sctx) : cur === "log" ? sound.tabLog(f.name, sctx) : cur === "examples" ? tabExamples(f) : cur === "learned" ? tabLearned(f) : tabWaiting(f));
  box.append(tabs, body); return box;
}
const sec = (title: string, hint = "") => { const s = make("section", "fsec"); s.append(make("h2", "", title)); if (hint) s.append(make("p", "fhint", hint)); return s; };
function seen(v: string) { const m = /^(\d+)\s*of\s*(\d+)$/.exec(v.trim()); return m ? `Seen in ${m[1]} of ${m[2]} videos` : v ? `Seen in ${v}` : ""; }
function findings(L: Finding[], sure: boolean) {
  const mk = (x: Finding) => { const li = make("div", "ffind"); li.append(make("b", "", x.what)); if (x.why) li.append(make("span", "", x.why)); const s = seen(x.videos); if (s) li.append(make("small", "", s)); if (!sure && x.try) li.append(make("div", "ftry", `Try: ${x.try}`)); return li; };
  const out = make("div", "ffinds"); out.append(...L.slice(0, 8).map(mk));
  if (L.length > 8) { const d = document.createElement("details"), s = make("summary", "", `Show ${L.length - 8} more`); d.append(s, ...L.slice(8).map(mk)); out.append(d); } return out;
}
function tabWhat(f: Detail) {
  const box = make("div", "ftab");
  if (f.summary) { const s = sec("In short"); s.append(make("p", "fsum", f.summary)); box.append(s); }
  if (f.style) { const s = sec("The style, in words"); s.append(md(f.style)); box.append(s); }
  if (f.reader) { const d = document.createElement("details"), s = make("summary", "", "Learnt from the channel's videos"); d.className = "fread"; d.append(s, md(f.reader)); box.append(d); }
  if (f.kinds?.length) { const s = sec("What a video of this kind is made of", "The kinds of moments the skill puts together."); const ul = make("ul", "fkinds"); for (const k of f.kinds) { const li = make("li"); li.append(make("b", "", `${k.name}: `), k.what); ul.append(li); } s.append(ul); box.append(s); }
  if (f.sure.length) { const s = sec("Sure", "Seen again and again, so the crew keeps to it."); s.append(findings(f.sure, true)); box.append(s); }
  if (f.unsure.length) { const s = sec("To try", "Seen only a little. A try-out tells if it is worth keeping."); s.append(findings(f.unsure, false)); box.append(s); }
  if (!box.childElementCount) box.append(make("div", "nothing", "Nothing is written about this skill yet. It grows with every video you keep as an example."));
  return box;
}
function tabWorkflow(f: Detail) {
  const box = make("div", "ftab"), s = sec("Who does what", "Every job of making one video, and who does it now."); box.append(s);
  if (!f.jobs.length) s.append(make("div", "nothing", "The jobs are not set up yet. They come after the first two example videos."));
  else {
    const t = document.createElement("table"), hr = t.createTHead().insertRow(); t.className = "ftable";
    for (const h of ["Job", "Done by", "Before", "Now", "Score of 10", "What came of it"]) hr.append(Object.assign(document.createElement("th"), { textContent: h }));
    const tb = t.createTBody();
    for (const j of f.jobs) {
      const r = tb.insertRow(), c = (...x: (HTMLElement | string)[]) => { const e = r.insertCell(); e.append(...x); return e; }, [v1, v2] = verdict(j.verdict);
      c(j.what, ...(j.proven == null ? [] : [make("small", `fproven ${j.proven ? "yes" : "no"}`, j.proven ? "Proven on a whole video" : "Not proven yet")])); c(who(j.who)); c(j.before === null ? "" : `${usd(j.before)}`, ...(j.before_who ? [make("small", "", WHO[j.before_who]?.replace(/ \(.*/, "") ?? j.before_who)] : []));
      c(j.price === null ? "" : usd(j.price)); c(j.score === null ? "not tested" : j.score.toFixed(1), ...(j.best !== null && j.best !== j.score ? [make("small", "", `best ${j.best.toFixed(1)}`)] : []));
      c(make("span", "", v1), ...(v2 ? [make("small", "", v2)] : []));
      for (const [i, td] of [...r.cells].entries()) td.dataset.label = ["Job", "Done by", "Before", "Now", "Score of 10", "What came of it"][i];
    }
    const w = make("div", "ftable-wrap"); w.append(t); s.append(w);
  }
  const v = sec("Versions", "Every time the way of making it changes, a new version is saved. Newest first.");
  if (!f.versions.length) v.append(make("div", "nothing", "No version yet."));
  for (const x of f.versions) {
    const r = make("div", `fver${x.version === f.current ? " now" : ""}`), w = make("div", "words"), top = make("b", "", `Version ${x.version}`);
    if (x.version === f.current) top.append(make("small", "pill ok", "in use"));
    w.append(top, make("span", "", x.why || "No reason written."), make("small", "", `${day(x.saved)}${x.price === null ? "" : ` · one video: ${usd(x.price)}`}`)); r.append(w);
    if (x.version !== f.current && !x.kept) r.append(btn("Go back to this one", "", async () => {
      if (!await question(`Go back to version ${x.version}?`, `The crew will make videos the way version ${x.version} did. Nothing is lost: the newer versions stay in the list.`, "Go back")) return;
      if (await post("format", { do: "back", name: f.name, version: x.version })) { note(`Went back to version ${x.version}.`); await news(); }
    }));
    v.append(r);
  }
  box.append(v); return box;
}
function tabNeeds(f: Detail) {
  const box = make("div", "ftab"), s = sec("What it needs from you", "The material this kind of video is made from. Give what is missing and the skill uses it."); box.append(s);
  if (!f.needs.length) { s.append(make("div", "nothing", "This skill asks for nothing yet.")); return box; }
  for (const x of f.needs) {
    const r = make("div", `fneed ${x.there ? "there" : "missing"}`), t = make("div", "fneed-t"); t.append(make("b", "", x.what.replace(/\bthe owner's\b/gi, "your"))); if (x.why) t.append(make("small", "", x.why));
    if (x.trusted === false) t.append(make("small", "warn-t", `This file came from another computer: give it again here.${x.note ? ` ${x.note}` : ""}`));
    t.append(make("small", x.there ? "ok-t" : "warn-t", (x.there ? "There" : x.required ? "Missing" : "Missing (not needed)") + (x.files.length ? `: ${x.files.map(p => p.split("/").pop()).join(", ")}` : x.there && x.where ? `: in ${x.where}` : "")));
    if (!x.there && x.instead) t.append(make("small", "", `Until then: ${x.instead}`));
    const give = async (got: string[]) => { if (got.length && await post("skill", { do: "give", name: f.name, id: x.id, files: x.many ? got : got.slice(0, 1) })) { note("Kept."); await news(); } };
    const bs = make("div", "fneed-b"); r.append(t, bs);
    if (x.many) bs.append(btn(x.there ? "Change the folder..." : "Give a folder...", x.there ? "quiet" : "main", async () => { const a = await post("skill", { do: "pick_folder", kind: x.kind }); if (a?.folder) await give([a.folder]); }));
    bs.append(btn(x.many ? "Give one file..." : x.there ? "Change..." : "Give it...", x.there || x.many ? "quiet" : "main", async () => { const a = await post("skill", { do: "pick_files" }); await give(a?.files ?? []); })); s.append(r);
  }
  return box;
}
function tabExamples(f: Detail) {
  const box = make("div", "ftab"), s = sec("Videos it learnt from", "The videos you accepted. The strongest model made them with your notes."); box.append(s);
  const g = make("div", "fex"); s.append(g);
  for (const e of f.examples) {
    const c = make("div", "fexample"), t = make("div", "ftop"), brief = make("div", "fbrief", e.brief);
    t.append(make("b", "", e.title)); c.append(t, make("small", "fmeta2", [e.length ? clock(e.length) : "", e.cost ? `the flagship cost ${usd(e.cost)}` : ""].filter(Boolean).join(" · ")));
    if (e.video) { const v = document.createElement("video"); v.controls = true; v.preload = "metadata"; v.src = `/formatfile?path=${encodeURIComponent(e.video)}`; c.append(v); }
    if (e.brief) { c.append(make("div", "caption", "What you asked"), brief); if (e.brief.length > 260 || e.brief.includes("\n\n")) { const m = btn("Show all", "quiet fmore-btn", () => { const on = brief.classList.toggle("open"); m.textContent = on ? "Show less" : "Show all"; }); c.append(m); } }
    if (e.notes.length) { c.append(make("div", "caption", "Your notes")); const ul = make("ul", "fnotes"); for (const n of e.notes) ul.append(make("li", "", n)); c.append(ul); }
    g.append(c);
  }
  if (!f.examples.length) g.append(make("div", "nothing", "No example yet."));
  s.append(make("p", "fhint", "To add one: open a finished video of this kind, then use \"Keep as an example\" after making its file, or ask Claude."));
  if (f.made?.length) box.append(madeBox(f));
  return box;
}
function ruleLine(f: Detail, r: Rule) {
  const c = make("div", `frule${r.active ? "" : " off"}`), w = make("div", "words"), chips = make("div", "fchips");
  w.append(make("span", "frule-t", r.rule)); const src = [r.source?.note ? `"${r.source.note.length > 160 ? r.source.note.slice(0, 160) + "..." : r.source.note}"` : "", r.source?.video ?? ""].filter(Boolean).join(" · "); if (src) w.append(make("small", "", `From: ${src}`));
  chips.append(make("span", "pill", r.scope === "this video" ? "This video only" : "From now on"), make("span", `pill ${r.sure === "sure" ? "ok" : "warn"}`, r.sure === "sure" ? "Sure" : "Not sure yet"), make("small", "", day(r.added))); if (!r.active) chips.append(make("span", "pill", "removed"));
  w.append(chips); c.append(w);
  if (r.active) c.append(btn("Remove", "quiet", async () => { if (!await question("Remove this rule?", "The crew stops following it. You can tell Claude to add it again.", "Remove")) return; if (await post("format", { do: "drop_rule", name: f.name, id: r.id })) await news(); }));
  return c;
}
function tabLearned(f: Detail) {
  const box = make("div", "ftab"), s = sec("What it learnt from you", "Every note you gave becomes a rule the crew follows."); box.append(s);
  const on = f.rules.filter(r => r.active), off = f.rules.filter(r => !r.active);
  for (const r of on) s.append(ruleLine(f, r)); if (!on.length) s.append(make("div", "nothing", "Nothing yet. Your notes on the videos end up here."));
  if (off.length) { const d = document.createElement("details"); d.className = "fread"; d.append(make("summary", "", `Removed (${off.length})`), ...off.map(r => ruleLine(f, r))); s.append(d); }
  return box;
}

// ---------- waiting for you ----------
function tabWaiting(f: Detail) {
  const order = ["compare", "watch", "listen", "question", "taste", "tryout"], box = make("div", "ftab"), open_ = f.queue.filter(q => !q.answer).sort((a, b) => order.indexOf(a.kind) - order.indexOf(b.kind)), done = f.queue.filter(q => q.answer);
  const s = sec("Waiting for you", open_.length ? "The crew could not decide these alone. Your answer teaches them." : ""); box.append(s);
  if (!open_.length) s.append(make("div", "nothing", "Nothing waits for you."));
  for (const q of open_.slice(0, 1)) s.append(q.kind === "listen" ? listenItem(f, q) : q.kind === "question" ? questionItem(f, q) : item(f, q));
  if (open_.length > 1) s.append(make("small", "fhint", `${open_.length - 1} more ${open_.length === 2 ? "waits" : "wait"} after this one.`));
  if (done.length) { const d = document.createElement("details"); d.className = "fread"; d.append(make("summary", "", `Answered (${done.length})`)); for (const q of done) { const a = make("div", "fanswered"); a.append(make("b", "", q.question), make("small", "", `You said: ${nice(q, q.answer!.choice)}${q.answer!.note ? ` · "${q.answer!.note}"` : ""} · ${day(q.answer!.when)}`)); d.append(a); } s.append(d); }
  return box;
}
/** the words of a choice */
function nice(q: Item, c: string) { if (q.kind === "watch") { if (c === "accept" || c === "Good") return "Good"; if (c === "notes") return "Send my notes"; } if (q.kind === "compare") { if (q.videos.some(v => v.label === c)) return `${c} is better`; if (c.toLowerCase() === "same") return "The same"; } return c.charAt(0).toUpperCase() + c.slice(1); }
function item(f: Detail, q: Item) {
  const c = make("div", "fitem"), choices = q.choices?.length ? q.choices : q.kind === "compare" ? [...q.videos.map(v => v.label), "same"] : q.kind === "watch" ? ["Good"] : ["Yes", "No"];
  c.append(make("div", "fq", q.question)); if (q.why) c.append(make("small", "fwhy", `Why you are asked: ${q.why}`));
  const src = (p: string) => `/formatfile?path=${encodeURIComponent(p)}`;
  if (q.videos.length > 1) c.append(together(q)); else for (const v of q.videos) { const e = document.createElement("video"); e.controls = true; e.preload = "metadata"; e.src = src(v.path); e.className = "fone"; c.append(e); }
  const text = document.createElement("textarea"); text.placeholder = q.kind === "watch" ? "Something to change? Write it here, or press Good" : "Anything to add? (optional)"; text.rows = 2; text.setAttribute("aria-label", "Anything to add"); text.className = "fnote";
  const ask = q.kind === "watch"; let scope: string | null = ask ? null : "from now on"; const sc = make("div", "fscope"); if (q.scope_question && ask) sc.append(make("small", "fhint", "Your note counts for:"));
  if (q.scope_question) { sc.setAttribute("role", "radiogroup"); for (const [k, t] of [["this video", "Only this video"], ["from now on", "From now on"]]) { const b = make("button", "fpick", t) as HTMLButtonElement; b.type = "button"; b.setAttribute("role", "radio"); b.setAttribute("aria-checked", String(k === scope)); b.onclick = () => { scope = k; for (const x of sc.children) if (x.getAttribute("role") === "radio") x.setAttribute("aria-checked", String(x === b)); }; sc.append(b); } }
  const row = make("div", "fchoice-row");
  for (const ch of choices) { const b = make("button", "", nice(q, ch)) as HTMLButtonElement; b.onclick = async () => { if (q.kind === "watch" && ch === "notes" && !text.value.trim()) { note("Write what to change first."); return; } if (q.kind === "watch" && ch === "notes" && !scope) { note("Choose first: does your note count for only this video, or from now on?"); sc.classList.add("fneeds"); return; } for (const x of row.querySelectorAll("button")) (x as HTMLButtonElement).disabled = true; const a = await post("format", { do: "answer", name: f.name, id: q.id, choice: ch, note: text.value.trim(), ...(q.scope_question && scope ? { scope } : {}) }); if (!a) { for (const x of row.querySelectorAll("button")) (x as HTMLButtonElement).disabled = false; return; } note(a.did && a.did.length > 14 ? a.did : `Your answer is kept${a.did ? ` (${a.did})` : ""}.`); await news(); if (shown() && dirty) paint(); }; row.append(b); }
  c.append(row, text); if (q.scope_question) c.append(sc); return c;
}
/** a stretch only ears can judge: it plays with sound, beside what was measured; nothing on this page says the sound is good */
function listenItem(f: Detail, q: Item) {
  const c = make("div", "fitem flisten"), v = q.videos[0]; c.append(make("div", "fq", q.question), make("small", "fwhy", "Only your ears can judge this. Turn the sound on and listen to the stretch."));
  if (v) {
    const e = document.createElement("video"); e.controls = true; e.preload = "metadata"; e.muted = false; e.className = "fone"; e.src = `/formatfile?path=${encodeURIComponent(v.path)}`; e.setAttribute("aria-label", "The stretch to listen to"); c.append(e);
    const at = q.moments[0] ?? 0, from = Math.max(0, at - 2), to = at + 3, row = make("div", "row");
    const stop = () => { if (e.currentTime >= to) { e.pause(); e.removeEventListener("timeupdate", stop); } };
    row.append(btn(`Play the stretch (${clock(from)} to ${clock(to)})`, "main", () => { e.muted = false; e.currentTime = from; e.addEventListener("timeupdate", stop); void e.play().catch(() => note("The sound did not start: press play on the video.")); }), ...q.moments.map(m => btn(`Go to ${clock(m)}`, "quiet", () => { e.currentTime = Math.max(0, m - 1); })));
    c.append(row);
  }
  const m = make("div", "fmeasured"); c.append(m); const rid = /runs\/(\d{4}_\d{6})\//.exec(q.ref ?? "")?.[1];
  if (rid) void post("skill", { do: "sound_check", name: f.name, run: rid }).then(r => { const L: unknown[] = r?.lines ?? []; if (!L.length) return; m.append(make("div", "caption", "What was measured (not what it sounds like)")); const ul = make("ul", "fnotes"); for (const x of L) ul.append(make("li", "", typeof x === "string" ? x : JSON.stringify(x))); m.append(ul); });
  const text = document.createElement("textarea"); text.rows = 2; text.className = "fnote"; text.placeholder = "What is wrong with it? Write it here"; text.setAttribute("aria-label", "What is wrong with it"); const row = make("div", "fchoice-row");
  const answer = async (ch: string) => { if (ch === "notes" && !text.value.trim()) { note("Write what is wrong first."); text.focus(); return; } for (const x of row.querySelectorAll("button")) (x as HTMLButtonElement).disabled = true; const a = await post("format", { do: "answer", name: f.name, id: q.id, choice: ch, note: text.value.trim() }); if (!a) { for (const x of row.querySelectorAll("button")) (x as HTMLButtonElement).disabled = false; return; } note(ch === "fine" ? "Thank you: noted that it sounds right." : "Noted."); await news(); };
  row.append(btn("Sounds right", "main", () => void answer("fine")), btn("Send my note", "", () => void answer("notes"))); c.append(row, text); return c;
}
/** a plain question; over the allowance it has its two ways out */
function questionItem(f: Detail, q: Item) {
  const c = make("div", "fitem fquestion"); c.append(make("div", "fq", q.question)); if (q.why) c.append(make("small", "fwhy", q.why));
  const row = make("div", "fchoice-row"), over = /allowance|room|MB|credits|source/i.test(`${q.question} ${q.why}`);
  const done = async (ch: string) => { const a = await post("format", { do: "answer", name: f.name, id: q.id, choice: ch, note: "" }); if (a) await news(); };
  if (over) row.append(btn("Allow this once", "main", async () => { const r = await post("skill", { do: "allow_once", name: f.name, id: q.id }); if (r) { note(`${r.words} Press "Go on" on the video that stopped.`); await news(); } }), btn("Change the allowance", "", () => { sessionStorage.setItem("formatsTab", "needs"); paint(); }), btn("No", "quiet", () => void done("no")));
  else row.append(btn("Yes", "main", () => void done("yes")), btn("No", "", () => void done("no")));
  c.append(row); return c;
}
/** two (or more) videos that play as one: one button, one scrubber, jump marks */
function together(q: Item) {
  const w = make("div", "fplay"), grid = make("div", "fvids"), vids: HTMLVideoElement[] = [], bar = make("div", "fbar"), play = make("button", "main fplay-b") as HTMLButtonElement, scrub = document.createElement("input"), time = make("span", "ftime", "0:00"), jumps = make("div", "fjumps");
  let drag = false, len = 0;
  q.videos.forEach((v, i) => {
    const fig = make("figure"), e = document.createElement("video"), cap = make("button", "flabel") as HTMLButtonElement; e.src = `/formatfile?path=${encodeURIComponent(v.path)}#t=0.1`; e.preload = "auto"; e.playsInline = true; e.muted = i !== 0; e.setAttribute("aria-label", v.label); vids.push(e);
    cap.type = "button"; cap.innerHTML = `<svg viewBox="0 0 16 16"><path d="M2.5 6v4h2.6L8.5 13V3L5.1 6zM10.8 5.8a3 3 0 0 1 0 4.4M12.7 4a5.6 5.6 0 0 1 0 8"/></svg>`; cap.append(v.label); cap.title = "Click to hear this one"; cap.setAttribute("aria-pressed", String(i === 0));
    cap.onclick = () => { vids.forEach((x, k) => { x.muted = k !== i; }); for (const [k, b] of [...grid.querySelectorAll<HTMLElement>(".flabel")].entries()) { b.setAttribute("aria-pressed", String(k === i)); } };
    fig.append(e, cap); grid.append(fig); e.onclick = () => toggle();
    e.onloadedmetadata = () => { len = Math.min(...vids.map(x => x.duration || Infinity)); if (isFinite(len)) { scrub.max = String(len); show(); } };
  });
  scrub.type = "range"; scrub.min = "0"; scrub.max = "30"; scrub.step = "0.05"; scrub.value = "0"; scrub.setAttribute("aria-label", "Place in both videos");
  const playing = () => vids.some(v => !v.paused), seek = (t: number) => { for (const v of vids) v.currentTime = t; scrub.value = String(t); show(); }, show = () => { time.textContent = `${clock(vids[0].currentTime)} of ${clock(isFinite(len) ? len : 0)}`; };
  const label = () => { play.innerHTML = playing() ? `<svg viewBox="0 0 16 16"><path d="M4 2.5h3v11H4zM9 2.5h3v11H9z" fill="currentColor" stroke="none"/></svg>Pause` : `<svg viewBox="0 0 16 16"><path d="M4.5 2.5v11l9-5.5z" fill="currentColor" stroke="none"/></svg>Play both`; };
  const toggle = () => { if (playing()) { vids.forEach(v => v.pause()); } else { if (isFinite(len) && vids[0].currentTime >= len - 0.05) seek(0); vids.forEach(v => void v.play().catch(() => {})); } label(); };
  play.onclick = toggle; label();
  scrub.oninput = () => { drag = true; seek(+scrub.value); }; scrub.onchange = () => { drag = false; };
  for (const m of q.moments) jumps.append(btn(clock(m), "quiet fjump", () => seek(m)));
  const tick = () => {
    if (!w.isConnected) return; const lead = vids[0];
    if (playing()) { for (const v of vids.slice(1)) if (Math.abs(v.currentTime - lead.currentTime) > 0.15) v.currentTime = lead.currentTime; if (isFinite(len) && lead.currentTime >= len - 0.03) { vids.forEach(v => v.pause()); label(); } if (!drag) scrub.value = String(lead.currentTime); show(); }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
  bar.append(play, scrub, time); w.append(grid, bar); if (q.moments.length) { const j = make("div", "fjump-row"); j.append(make("small", "", "Jump to:"), jumps); w.append(j); } return w;
}

const RUN_WORDS: Record<string, string> = { working: "Being made", done: "Made", "done with problems": "Made, with problems", failed: "Did not work out", stopped: "Stopped", limit: "Waiting for your usage limit", waiting: "Waiting for the voice service", over: "Stopped: over the price or the allowance", "not built": "Not made: the skill is still learning", busy: "Waited: another video was being made" };
/** the videos made with this skill: what became of each, what it cost, and "Go on" where it stopped */
function madeBox(f: Detail) {
  const s = sec("Videos made with this skill", "Newest first. A video that stopped can go on from its last finished step."); s.dataset.s = "made";
  for (const r of f.made ?? []) {
    const row = make("div", "fmade"), w = make("div", "words"), top = make("b", "", r.title || `Video ${r.id}`);
    w.append(top, make("span", `fmade-s st-${r.state.replaceAll(" ", "-")}`, RUN_WORDS[r.state] ?? r.state), make("small", "", [r.worth ? `cost ${usd(r.worth)}` : "", r.seconds ? `${r.seconds} s` : "", r.state === "limit" && (r.until || r.until_at) ? `goes on from ${r.until ?? new Date((r.until_at ?? 0) * 1000).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}` : ""].filter(Boolean).join(" · ")));
    if (r.note && r.state !== "done") w.append(make("small", "", r.note)); row.append(w);
    if (r.video && (r.state === "done" || r.state === "done with problems")) { const v = document.createElement("video"); v.controls = true; v.preload = "metadata"; v.src = `/formatfile?path=${encodeURIComponent(r.video)}`; v.className = "fmade-v"; row.append(v); }
    if (r.state === "over") row.append(btn("Change the allowance", "quiet", () => { sessionStorage.setItem("formatsTab", "needs"); paint(); }));
    if (r.state === "waiting") w.append(make("small", "", "The voice service has a limit for each day. What was made is kept and is not paid twice: press Go on when it has passed."));
    if (r.goes_on) row.append(btn(r.left > 0 ? `Go on (up to about ${usd(r.left)} more)` : "Go on", "main", async () => {
      const a = await post("skill", { do: "run_on_plan", name: f.name, run: r.id }); if (!a) return;
      if (!await question("Go on with this video?", `${a.state === "over" && a.note ? `${a.note} ` : ""}What was finished is kept.${a.state === "over" ? " Going on pays for the rest." : ` Going on costs ${a.left > 0 ? `up to about ${usd(a.left)} more` : "nothing more that was planned"}.`}`, "Go on")) return;
      if (await post("skill", { do: "run_on", name: f.name, run: r.id })) { note("Going on with the video."); await news(); }
    }));
    s.append(row);
  }
  return s;
}

// ---------- the canvas of one skill (preview/canvas.ts draws it; here: the top, the buttons and what each box's panel holds) ----------
let projectsMade: { name: string; title: string; folder: string; example_of: string[] }[] | null = null;
function canvasPage(name: string) {
  const box = make("div", "formats skc-page");
  box.append(canvas.page({ post, note, name, back: leave, renamed: n => { current = n; void load().then(() => paint()); }, list: () => { sessionStorage.setItem("skillView", "list"); paint(); }, top: canvasTop, panel: canvasPanel }));
  return box;
}
const listEach = (L: { label: string }[]) => L.map(x => `- ${x.label}`).join("\n");
function canvasTop(g: canvas.Graph, again: () => void, openBox: (id: string) => void): HTMLElement[] {
  const head = make("div", "skc-head"), back = btn("", "quiet fback", leave); back.innerHTML = `<svg viewBox="0 0 16 16"><path d="M10 3 5 8l5 5"/></svg>`; back.append("Skills"); back.setAttribute("aria-label", "Back to all skills"); head.append(back);
  if (g.draft) {
    const nm = make("input", "skc-name") as HTMLInputElement; nm.value = g.title; nm.maxLength = 60; nm.setAttribute("aria-label", "Name of the skill"); nm.title = "Its name: click to change it";
    const save = async () => { const t = nm.value.trim(); if (!t || t === g.title) { nm.value = g.title; return; } const r = await post("skill", { do: "canvas_set", name: g.name, title: t }); if (r?.name) { if (r.name !== g.name) { current = r.name; await load().catch(() => {}); paint(); } else again(); } else nm.value = g.title; };
    nm.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); nm.blur(); } if (e.key === "Escape") { nm.value = g.title; nm.blur(); } }; nm.onblur = () => void save(); head.append(nm, make("span", "fpill st-learning", "Not made yet"));
  } else { const h = make("h1", "", g.title); head.append(h); const c = list.formats.find(x => x.name === g.name); if (c) head.append(pill(c)); if (g.version) head.append(make("span", "fhint", `Version ${g.version}`)); }
  head.append(make("span", "grow"));
  const live = make("div", "fwork-slot stoppable"); live.dataset.format = g.name; live.hidden = true;
  // Build: plan and cost first
  const build = btn(g.creating === "working" ? "Building..." : g.built ? "Built" : "Build", g.built || !g.build.ok ? "" : "main", async () => {
    if (!g.build.ok) { note(`Not plugged in yet:\n${listEach(g.build.missing)}`); if (g.build.missing[0]) openBox(g.build.missing[0].id); return; }
    if (g.draft) {
      const pl = await post("skill", { do: "plan", ...g.body }); if (!pl) return; if (!pl.estimate) { note(pl.why || "No plan could be made."); return; }
      const e = pl.estimate, steps = (pl.steps ?? []).filter((x: any) => x.state !== "skipped").map((x: any) => `- ${x.title}`).join("\n"), cost = e.high <= 0 ? "It costs nothing." : `It costs about ${usd(e.low)} to ${usd(e.high)}.`;
      if (!await question("Build this skill?", `${steps}\n\n${cost}${e.why ? ` ${e.why}` : ""}${pl.payback ? `\n${pl.payback}` : ""}\n\nNothing is paid before you press Build.`, e.high <= 0 ? "Build (free)" : `Build: about ${usd(e.high)} at most`)) return;
      const r = await post("skill", { do: "start", ...g.body }); if (r?.create) { note(`Building the skill ${g.title}.`); await load().catch(() => {}); again(); }
    } else hooks.ask(`Build the skill ${g.title}. Tell me the cost first.`);
  }) as HTMLButtonElement;
  build.disabled = g.built || g.creating === "working"; build.setAttribute("aria-disabled", String(!g.build.ok)); if (!g.build.ok) { build.classList.add("off"); build.title = `Not plugged in yet:\n${listEach(g.build.missing)}`; }
  if (g.creating && g.creating !== "working") { const go = btn("Go on building", "", async () => { const r = await post("skill", { do: "go_on", name: g.name }); if (r?.create) again(); }); go.title = "What was finished is kept; going on does the rest."; head.append(go); }
  if (g.creating === "working") head.append(btn("Stop building", "", async () => { await post("skill", { do: "stop", name: g.name }); again(); }));
  // Make a video: only when everything is plugged in
  const learning = !g.built && !g.draft && g.follow.ok;
  const mk = btn(learning ? "Make a video in the chat" : "Make a video", g.run.ok || learning ? "main" : "", () => {
    if (learning) { hooks.video(g.name); return; }
    if (!g.run.ok) { note(`Not plugged in yet:\n${listEach(g.run.missing)}`); if (g.run.missing[0]) openBox(g.run.missing[0].id); return; }
    void skillrun.open(post, note, g.name, g.title);
  }) as HTMLButtonElement;
  if (!g.run.ok && !learning) { mk.classList.add("off"); mk.setAttribute("aria-disabled", "true"); mk.title = `Not plugged in yet:\n${listEach(g.run.missing)}`; }
  if (!g.built) head.append(build); head.append(mk);
  const lv = btn("List view", "quiet", () => { sessionStorage.setItem("skillView", "list"); paint(); }); lv.title = "The same skill as pages of tabs"; if (!g.draft) head.append(lv);
  if (g.draft) head.append(btn("Throw it away", "quiet", async () => { if (!await question("Throw this skill away?", "Nothing was made yet: only what you plugged in here is removed.", "Throw it away")) return; if (await post("skill", { do: "canvas_drop", name: g.name })) leave(); }));
  const about = make("p", "f-about", g.about || (g.draft ? "Plug in what it learns from on the left. Everything it needs is drawn; what is missing is said in the bar." : ""));
  return [head, ...(about.textContent ? [about] : []), live];
}
function canvasPanel(b: canvas.Box, g: canvas.Graph, again: () => void): HTMLElement {
  const box = make("div", "skc-panel"), st = make("div", "skc-state"); box.append(st);
  st.append(make("b", "", g.states[b.state] ?? b.state)); if (b.line) st.append(make("span", "", b.line));
  if (b.missing.length && (b.state === "needs" || b.state === "unbuilt")) st.append(make("span", "warn-t", `Missing: ${b.missing.join("; ")}`));
  if (b.changed) st.append(make("small", "fhint", b.changed));
  if (b.can_without && (b.state === "needs" || b.state === "without")) {
    const on = b.state === "without", w = make("div", "row");
    w.append(make("small", "fhint", `${on ? "It runs without it" : "If you run without it"}, the skill does this instead: ${b.fallback || "nothing in its place"}.`), btn(on ? "Plug it in again" : "Run without it", "", async () => {
      const cur = (await post("skill", { do: "canvas_get", name: g.name }))?.without ?? []; const L = on ? cur.filter((x: string) => x !== b.id) : [...cur, b.id];
      if (await post("skill", { do: "canvas_set", name: g.name, without: L })) again();
    })); box.append(w);
  }
  const sctx = { post, note, again: () => { void news(); again(); }, ask: (t: string) => hooks.ask(t) }, f = detail && detail.name === g.name ? detail : null, P = b.panel;
  const set = async (k: string, v: any) => { if (await post("skill", { do: "canvas_set", name: g.name, [k]: v })) again(); };
  if (P === "wfjob") { box.append(wfPanel(b, g, again)); return box; }
  if (b.state === "add" && P === "voice") { box.append(make("p", "fhint", "This skill has no voice yet. Claude adds one: who speaks, with which voice, and what each says."), btn("Ask Claude to add a voice", "main", () => hooks.ask(`Add a voice to the skill ${g.title}: who speaks and what. Tell me what it costs first.`))); return box; }
  if (g.draft) {
    const body = g.body ?? {};
    if (P === "learn_from" || P === "what") {
      const L = make("div", "ffiles"); for (const p of body.videos ?? []) { const r = make("div", "ffile"); r.append(make("span", "", String(p).split("/").pop()), btn("×", "quiet", () => void set("videos", body.videos.filter((x: string) => x !== p)))); L.append(r); }
      box.append(make("p", "fhint", "Videos that are already made: your old ones, or another channel's. The crew watches them and writes down how they are made."), L, btn((body.videos ?? []).length ? "Choose more videos..." : "Choose videos...", "main", async () => { const r = await post("skill", { do: "pick_videos" }); const got: string[] = r?.files ?? []; if (got.length) await set("videos", [...new Set([...(body.videos ?? []), ...got])]); }));
    } else if (P === "examples" || P === "made") {
      const L = make("div", "skc-plist"); box.append(make("p", "fhint", "Videos made in this app. Tick the ones it learns from: two make it ready to build."), L);
      void (async () => { if (!projectsMade) try { projectsMade = (await (await fetch("/skillmake")).json()).projects ?? []; } catch { projectsMade = []; }
        if (!projectsMade!.length) L.append(make("p", "fhint", "There are no videos made here yet."));
        for (const p of projectsMade!) { const l = document.createElement("label"), c = document.createElement("input"); c.type = "checkbox"; c.checked = (body.examples ?? []).includes(p.folder); c.onchange = () => void set("examples", c.checked ? [...(body.examples ?? []), p.folder] : (body.examples ?? []).filter((x: string) => x !== p.folder)); l.append(c, make("span", "", p.title)); L.append(l); } })();
    } else if (P === "learned") {
      const t = document.createElement("textarea"); t.value = body.words ?? ""; t.placeholder = "For example: always a caption on the first second. Never music under the voice. I like fast cuts; I do not like zooms."; t.setAttribute("aria-label", "Your own words");
      let tm = 0; t.oninput = () => { clearTimeout(tm); tm = window.setTimeout(() => void post("skill", { do: "canvas_set", name: g.name, words: t.value }), 500); }; t.onblur = () => { clearTimeout(tm); void set("words", t.value); };
      box.append(make("p", "fhint", "What it must always do, never do, what you like and what you do not."), t);
    } else if (P === "allowance") {
      const al = g.allowance ?? { storage_mb: 1000, source: "free_licence", credits_per_video: 500 };
      void post("skill", { do: "allowance" }).then(a => { if (!a) return; box.append(smake.allowForm(g.allowance ?? a.allowance, a.free_mb ?? null, a.sources ?? [], v => { void post("skill", { do: "canvas_set", name: g.name, allowance: v }); })); }); void al;
    } else if (P === "services") box.append(make("p", "fhint", "The Claude models do the jobs through your Claude Code. They are plugged in once for the whole app."));
    else box.append(make("p", "fhint", "This part comes when the skill is built. Plug in what it learns from first, then press Build."));
    return box;
  }
  if (!f) { box.append(make("p", "fhint", "Reading the skill...")); void loadOne(g.name).then(() => again()); return box; }
  const needs = () => f.needs.length ? [...tabNeeds(f).children] as HTMLElement[] : [];
  const tab = P === "what" ? tabWhat(f) : P === "learned" ? tabLearned(f) : P === "examples" || P === "made" ? tabExamples(f) : P === "workflow" || P === "build" || P === "services" ? tabWorkflow(f) : P === "voice" ? sound.tabVoice(g.name, sctx) : P === "allowance" || P === "resources" ? sound.tabResources(g.name, sctx, needs()) : P === "waiting" ? tabWaiting(f) : P === "learn_from" ? tabWhat(f) : P === "make" ? makePanel(g) : P === "log" ? sound.tabLog(g.name, sctx) : tabWhat(f);
  if (P === "learn_from") box.append(btn("Learn from more finished videos...", "", async () => { const a = await post("skill", { do: "pick_videos" }); const got: string[] = a?.files ?? []; if (!got.length) return; const r = await post("format", { do: "learn", name: g.name, videos: got }); if (r?.estimate) { note(r.estimate.words); await news(); } }));
  if (P === "services") box.append(make("p", "fhint", "The Claude models are plugged in once for the whole app, through your Claude Code. Below: which model does which job of this skill."));
  box.append(tab); return box;
}
// ---------- a box of the skill's own workflow: what the job is, its model (a change is a draft until a whole video proves it), try-outs, its runs; a stop: the owner's answer ----------
const MODEL_NAME: Record<string, string> = { haiku: "Haiku", sonnet: "Sonnet", opus: "Opus", fable: "Fable" };
const STOP_CHOICES: Record<string, string[]> = { approve: ["approved", "stop"], record: ["done", "stop"], look: ["accept", "notes"], other: ["done", "stop"] };
const PROOF_WORDS: Record<string, string> = { "whole video": "Proven on a whole video.", "tested alone": "Tested alone only: not proven on a whole video yet." };
function wfPanel(b: canvas.Box, g: canvas.Graph, again: () => void): HTMLElement {
  const box = make("div", "ftab");
  if (!b.job) { box.append(make("p", "fhint", "Every box in \"Making one video\" is one step of this skill's own workflow: an agent (its model on the box), a step done by code, a service, or a stop where you are asked. The crew of the app runs it. A skill file made on another PC is shown, but it runs only after it is adopted again here.")); return box; }
  box.append(make("p", "fhint", "Reading..."));
  void (async () => {
    const j = await post("skill", { do: "wf_job", name: g.name, job: b.job }); box.replaceChildren(); if (!j) return;
    if (j.about) box.append(make("p", "", j.about));
    if (j.kind === "stop") {
      const said = make("p", "", (b.state === "waiting" && b.asks) || j.stop?.asks || ""); said.style.whiteSpace = "pre-line"; box.append(said);     // what was asked this time (with the list of side footage)
      if (b.state === "waiting" && b.queue) {
        const row = make("div", "row");
        for (const c of j.stop?.choices ?? STOP_CHOICES[b.stop_kind ?? "other"] ?? ["done", "stop"]) row.append(btn(c[0].toUpperCase() + c.slice(1), c === "stop" || c === "notes" ? "" : "main", async () => {
          if (!await post("format", { do: "answer", name: g.name, id: b.queue, choice: c })) return;
          note(c === "stop" ? "The video stops here." : c === "notes" ? "Noted. Tell Claude in the chat what to change." : "Answered."); if (c !== "stop" && c !== "notes" && b.run) await goOn(g.name, b.run); again();
        }));
        box.append(row);
      } else box.append(make("p", "fhint", "When a video reaches this stop, it waits for you here and in your waiting list. Nothing goes on before you answer."));
      return;
    }
    if (j.kind === "agent") {
      const st = make("div", "fsec"); st.append(make("h3", "", "Model"));
      const sel = document.createElement("select"); sel.setAttribute("aria-label", "Model of this job");
      for (const m of j.models) { const o = document.createElement("option"); o.value = m; o.textContent = MODEL_NAME[m] ?? m; sel.append(o); }
      sel.value = j.draft?.model ?? j.model;
      sel.onchange = async () => { if (await post("skill", { do: "wf_model", name: g.name, job: b.job, model: sel.value })) { note(sel.value === j.model ? "Back to the proven model." : `${MODEL_NAME[sel.value]} is a draft: the job runs with ${MODEL_NAME[j.model]} until a whole video proves it. Try it below.`); again(); } };
      st.append(sel, make("p", "fhint", j.draft ? `Runs with ${MODEL_NAME[j.model]} now. ${MODEL_NAME[j.draft.model]} is a draft until a whole video proves it.` : `Runs with ${MODEL_NAME[j.model]}. ${PROOF_WORDS[j.proven] ?? "Not tested yet."}`));
      box.append(st);
      const tr = make("div", "fsec"); tr.append(make("h3", "", "Try it with other models"));
      for (const t of j.tryouts ?? []) tr.append(make("p", "fhint", t.words));
      if (!j.base) tr.append(make("p", "fhint", "A try-out does this job again on the inputs of a video where its stage was done. Make one video first."));
      else {
        const picks: string[] = [], row = make("div", "row");
        for (const m of j.models.filter((x: string) => x !== j.model)) { const l = document.createElement("label"), c = document.createElement("input"); c.type = "checkbox"; c.checked = m === j.draft?.model; if (c.checked) picks.push(m); c.onchange = () => { const i = picks.indexOf(m); if (c.checked && i < 0) picks.push(m); if (!c.checked && i >= 0) picks.splice(i, 1); }; l.append(c, make("span", "", MODEL_NAME[m] ?? m)); row.append(l); }
        tr.append(row, make("small", "fhint", "The same inputs, once per model; the checks score it. When the stage makes a whole video, the two videos are compared blind by two judges; only that proves a model."), btn("Try it...", "", async () => {
          if (!picks.length) { note("Tick one model or more."); return; }
          const pl = await post("skill", { do: "wf_tryout_plan", name: g.name, job: b.job, models: picks, base: j.base }); if (!pl) return;
          if (!await question("Try this job with other models?", `${(pl.steps ?? []).map((x: any) => `- ${x.title}`).join("\n")}\n\n${pl.words ?? ""}\n\nNothing is paid before you press Try.`, "Try")) return;
          if (await post("skill", { do: "wf_tryout_go", name: g.name, job: b.job, models: picks, base: j.base })) { note("The try-out runs. Its result lands on this box."); again(); }
        }));
      }
      box.append(tr);
    }
    if ((j.runs ?? []).length) { const r = make("div", "fsec"), L = make("div", "skc-runs"); r.append(make("h3", "", "Its last runs")); for (const x of j.runs.slice().reverse()) L.append(make("span", "", `${x.when ?? ""}: ${MODEL_NAME[x.model] ?? x.model ?? "code"}, ${usd(x.dollars ?? 0)}, ${x.seconds ?? "?"} s${x.tryout ? " (try-out)" : ""}${x.state && x.state !== "done" ? `, ${x.state}` : ""}`)); r.append(L); box.append(r); }
    if (j.record?.rows?.length) { const r = make("div", "fsec"), L = make("div", "skc-runs"); r.append(make("h3", "", "What it did in the last video")); for (const x of j.record.rows) L.append(make("span", "", `${x.step}: ${x.changed && x.changed !== "-" ? `${x.changed}. ` : ""}${x.said}`)); r.append(L); if (j.record.file) r.append(make("small", "fhint", `The whole record: ${j.record.file}`)); box.append(r); }
    if (j.instructions || j.task) { const d = document.createElement("details"), sm = document.createElement("summary"); sm.textContent = "Its instructions, word for word"; d.append(sm, ...(j.task ? [make("p", "", `Its job: ${j.task}`)] : []), ...(j.instructions ? [make("pre", "skc-instr", j.instructions)] : [])); box.append(d); }
    if (j.from) box.append(make("small", "fhint", `From ${j.from}.`));
  })();
  return box;
}
async function goOn(name: string, rid: string) {
  const a = await post("skill", { do: "run_on_plan", name, run: rid }); if (!a) return;
  if (!await question("Go on with this video?", `What was finished is kept. Going on costs ${a.left > 0 ? `up to about ${usd(a.left)} more` : "what the next part costs"}; it stops again at the next place where you are asked.`, "Go on")) return;
  if (await post("skill", { do: "run_on", name, run: rid })) note("Going on with the video.");
}
function makePanel(g: canvas.Graph) {
  const box = make("div", "ftab"); box.append(make("p", "fhint", "Given in the form of every video: you choose these when you make one."));
  const b = btn("Make a video...", g.run.ok ? "main" : "", () => { if (!g.run.ok) { note(`Not plugged in yet:\n${listEach(g.run.missing)}`); return; } void skillrun.open(post, note, g.name, g.title); }); if (!g.run.ok) b.classList.add("off"); box.append(b); return box;
}
