// The page "Create a skill": a name, what it learns from, the plan and the cost, the progress, the file. Nothing paid starts before the owner's click.
import { make, question } from "./menu.js";
import { cr } from "./credits.js";

type Post = (what: string, body: object) => Promise<any | null>;
type Step = { id: string; title: string; state: "waiting" | "working" | "done" | "failed" | "skipped" | "stopped"; cost: number | null; note: string };
export type Create = { name: string; state: "waiting" | "working" | "done" | "failed" | "stopped" | "limit" | "over"; steps: Step[]; estimate?: { low: number; high: number; why: string; from?: string; real?: number }; file: string | null; spent: number; kind?: string | null; starting?: boolean; interrupted?: boolean; problem?: string; until?: string | null; until_at?: number | null; asks?: string };
type Plan = { steps: { id?: string; title: string; cost?: number | null; low?: number | null }[]; estimate: { low: number; high: number; why: string; from?: string }; payback?: string; lines?: { what: string; words: string; mb?: number; credits?: number }[] };
export type Allow = { storage_mb: number; source: string; credits_per_video: number };
export type Source = { id: string; label: string; about: string };
type Made = { name: string; title: string; folder: string; example_of: string[] };
type Ctx = { post: Post; note: (t: string) => void; back: () => void; open: (name: string) => void; skillOf: (name: string) => { waiting: number; file: string | null } | null; reload: () => Promise<void> };

const S = { name: "", about: "", videos: [] as string[], made: new Set<string>(), words: "", plan: null as Plan | null, planWhy: "", create: null as Create | null, key: "", allow: { storage_mb: 1000, source: "free_licence", credits_per_video: 500 } as Allow };
let sources: Source[] = [], freeMb: number | null = null;
const DRAFT = "skillmake.draft";
/** what was typed is kept in the browser until the creation starts or the owner clears it: a reload or a visit to another page loses nothing */
const keep = () => { try { if (S.name || S.about || S.videos.length || S.made.size || S.words) localStorage.setItem(DRAFT, JSON.stringify({ name: S.name, about: S.about, videos: S.videos, made: [...S.made], words: S.words, allow: S.allow })); else localStorage.removeItem(DRAFT); } catch { /* storage is off: nothing is kept */ } };
const wipe = () => { try { localStorage.removeItem(DRAFT); } catch { /* nothing to remove */ } };
/** puts the draft back (when the page is empty) */
export function restore() { if (S.name || S.words || S.videos.length || S.made.size) return; try { const d = JSON.parse(localStorage.getItem(DRAFT) ?? "null"); if (d) { S.name = String(d.name ?? ""); S.about = String(d.about ?? ""); S.videos = Array.isArray(d.videos) ? d.videos.map(String) : []; S.made = new Set<string>((d.made ?? []).map(String)); S.words = String(d.words ?? ""); if (d.allow && typeof d.allow.storage_mb === "number") S.allow = { storage_mb: d.allow.storage_mb, source: String(d.allow.source ?? "free_licence"), credits_per_video: Number(d.allow.credits_per_video ?? 500) }; seeded = true; } } catch { /* a broken draft is no draft */ } }
let ctx: Ctx, root: HTMLElement | null = null, projects: Made[] | null = null, videoOpen = false, ticker = 0, asked = 0, seeded = false;
const usd = (n: number) => cr(n);
const btn = (text: string, cls: string, fn: () => void) => { const b = make("button", cls, text) as HTMLButtonElement; b.type = "button"; b.onclick = fn; return b; };
const slug = (t: string) => t.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "");
const base = (p: string) => p.split(/[\\/]/).filter(Boolean).pop() ?? p;
const sec = (n: number, title: string, hint = "") => { const s = make("section", "fsec smk"), h = make("h2"); if (n) h.append(make("span", "smk-n", String(n))); h.append(title); s.append(h); if (hint) s.append(make("p", "fhint", hint)); return s; };

/** the page; what the owner typed stays when it is painted again */
export function page(c: Ctx): HTMLElement {
  ctx = c; const box = make("div", "formats smake"); root = box; restore(); draw(); void load(); watch(); if (ready() && !S.create) replan();
  box.onkeydown = e => { if (e.key === "Escape" && !e.defaultPrevented && !document.querySelector("dialog[open]") && !document.querySelector(".menu")) { e.preventDefault(); if (typed()) ctx.note("What you typed is kept: come back to go on."); ctx.back(); } };
  return box;
}
export function leave() { root = null; clearInterval(ticker); ticker = 0; if (S.create?.state === "done") reset(); }
export function reset() { Object.assign(S, { name: "", about: "", videos: [], made: new Set<string>(), words: "", plan: null, planWhy: "", create: null, key: "", allow: { storage_mb: 1000, source: "free_licence", credits_per_video: 500 } }); seeded = false; wipe(); }
const typed = () => !!(S.name.trim() || S.about.trim() || S.videos.length || S.words.trim() || [...S.made].some(f => !(projects ?? []).find(p => p.folder === f)?.example_of.length));
let problem = "";
async function load() {
  try {
    let a = await (await fetch(`/skillmake${S.name ? `?name=${encodeURIComponent(slug(S.name))}` : ""}`)).json();
    if (!S.name && a.running) { S.name = a.running; a = await (await fetch(`/skillmake?name=${encodeURIComponent(a.running)}`)).json(); }        // a creation is going on: come back to its progress
    projects = a.projects ?? []; videoOpen = !!a.open; problem = ""; sources = a.sources ?? sources; freeMb = a.free_mb ?? freeMb; if (!localStorage.getItem(DRAFT) && !S.create && a.allowance) S.allow = { storage_mb: a.allowance.storage_mb, source: a.allowance.source, credits_per_video: a.allowance.credits_per_video }; if (!seeded) { seeded = true; for (const p of projects!) if (p.example_of.length) S.made.add(p.folder); } if (a.create && (!S.create || a.create.name === S.create.name)) S.create = a.create;
  } catch { projects = projects ?? []; problem = "The app does not answer. Is it still running?"; }
  if (root?.isConnected) { draw(); if (S.create) watch(); }
}
/** the progress is written by a tool in the background: look at it every two seconds while it works */
function watch() {
  clearInterval(ticker);
  ticker = window.setInterval(async () => {
    if (!root?.isConnected) { leave(); return; } if (!S.create || (S.create.state !== "working" && S.create.state !== "waiting")) return;
    let a: any; try { a = await ctx.post("skill", { do: "status", name: S.create.name }); problem = ""; } catch { problem = "The app does not answer. Is it still running?"; progress(); return; }
    if (a?.create) { const was = S.create?.state; S.create = a.create; progress(); paintPlan(); if (was === "working" && a.create.state !== "working") { void ctx.reload(); if (a.create.state === "done") ctx.note(`The skill ${S.create!.name.replaceAll("_", " ")} is made.`); } }
  }, 2000);
}
const ready = () => !!slug(S.name) && (S.videos.length > 0 || S.made.size > 0 || !!S.words.trim());
const body = () => ({ name: slug(S.name), about: S.about.trim(), videos: S.videos, examples: [...S.made], words: S.words.trim(), allowance: S.allow });
function replan() {
  const n = ++asked; S.plan = null; S.planWhy = ""; paintPlan(); if (!ready()) return;
  void ctx.post("skill", { do: "plan", ...body() }).then(a => { if (n !== asked) return; if (a?.estimate) S.plan = a; else if (a?.why) S.planWhy = a.why; paintPlan(); });
}

// ---------- the page ----------
function draw() {
  if (!root) return; const at = root.parentElement?.scrollTop ?? 0, field = document.activeElement as HTMLInputElement | null, was = field?.dataset.f, from = field?.selectionStart ?? null;
  const head = make("div", "head"), back = btn("", "quiet fback", ctx.back); back.innerHTML = `<svg viewBox="0 0 16 16"><path d="M10 3 5 8l5 5"/></svg>`; back.append("Skills"); back.setAttribute("aria-label", "Back to all skills"); head.append(back, make("h1", "", "Create a skill"));
  root.replaceChildren(head, make("p", "f-about", "A skill is one file that holds how one kind of video is made. Tell Claude what it learns from; it learns, and you get the file."), ...(S.create && S.create.state !== "waiting" || S.create?.starting ? [make("div", "smk-live"), one(), two(), allow(), three()] : [one(), two(), allow(), three(), make("div", "smk-live")]));
  progress(); paintPlan(); if (root.parentElement) root.parentElement.scrollTop = at;
  if (was) { const e = root.querySelector<HTMLInputElement>(`[data-f=${was}]`); if (e) { e.focus(); if (from !== null) try { e.setSelectionRange(from, from); } catch { /* a field without a cursor */ } } }
}
const locked = () => S.create?.state === "working";
const note1 = (t: string) => ctx.note(t);
function one() {
  const s = sec(1, "What is it called?"), name = make("input") as HTMLInputElement, about = make("input") as HTMLInputElement;
  name.dataset.f = "name"; name.placeholder = "Its name, for example Meme short"; name.maxLength = 60; name.value = S.name; name.setAttribute("aria-label", "Name of the skill"); name.disabled = locked();
  about.dataset.f = "about"; about.placeholder = "One sentence: what kind of video is it?"; about.maxLength = 160; about.value = S.about; about.setAttribute("aria-label", "What kind of video it is"); about.disabled = locked();
  name.oninput = () => { S.name = name.value; keep(); if (!locked() && !(S.create && S.create.state === "working")) S.create = S.create && slug(S.name) === S.create.name ? S.create : null; replan(); };
  about.oninput = () => { S.about = about.value; keep(); };
  for (const f of [name, about]) f.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); if (f === name) about.focus(); else if (S.plan && !locked()) void start(); else if (!ready()) note1("Give it a name and something to learn from first."); } };
  s.append(name, about);
  if (typed() && !locked() && !S.create) s.append(btn("Clear what I typed", "quiet smk-clear", async () => { if (!await question("Clear what you typed?", "The name, the videos you chose and your words are removed. This cannot be undone.", "Clear it")) return; reset(); draw(); void load(); }));
  return s;
}
function two() {
  const s = sec(2, "What does it learn from?", "Use any mix of the three. Two videos are enough for most rules.");
  const lock = locked();
  // finished videos
  const a = make("div", "smk-src"), ha = make("h3", "", "Finished videos"); a.append(ha, make("p", "fhint", "Videos that are already made: your old ones, or another channel's. The crew watches them and writes down how they are made."));
  const pick = btn(S.videos.length ? "Choose more videos..." : "Choose videos...", "", async () => { (pick as HTMLButtonElement).disabled = true; pick.textContent = "Choosing..."; const r = await ctx.post("skill", { do: "pick_videos" }); const got: string[] = r?.files ?? []; if (got.length) S.videos = [...new Set([...S.videos, ...got])]; keep(); draw(); replan(); }) as HTMLButtonElement; pick.disabled = lock; a.append(pick);
  if (S.videos.length) { const ul = make("div", "ffiles"); for (const p of S.videos) { const r = make("div", "ffile"), x = btn("×", "quiet", () => { S.videos = S.videos.filter(y => y !== p); keep(); draw(); replan(); }); x.setAttribute("aria-label", `Remove ${base(p)}`); x.title = p; (x as HTMLButtonElement).disabled = lock; r.append(make("span", "", base(p)), x); ul.append(r); } a.append(ul); }
  // videos made here
  const b = make("div", "smk-src"); b.append(make("h3", "", "Videos made in this app"), make("p", "fhint", "The ones you kept as examples are ticked. Tick the others you want it to learn from."));
  if (projects === null) b.append(make("p", "fhint", "Looking for your videos...")); else if (!projects.length) b.append(make("p", "fhint", "There are no videos made here yet."));
  else { const ul = make("div", "smk-list"); for (const p of projects) { const l = document.createElement("label"), c = document.createElement("input"); c.type = "checkbox"; c.checked = S.made.has(p.folder); c.disabled = lock; c.onchange = () => { c.checked ? S.made.add(p.folder) : S.made.delete(p.folder); keep(); replan(); }; l.append(c, make("span", "", p.title)); if (p.example_of.length) l.append(make("small", "pill ok", "kept as an example")); ul.append(l); } b.append(ul); }
  // the owner's words
  const c = make("div", "smk-src"), t = document.createElement("textarea"); t.dataset.f = "words"; t.rows = 4; t.value = S.words; t.disabled = lock; t.setAttribute("aria-label", "Your own words"); t.placeholder = "For example: always a caption on the first second. Never music under the voice. I like fast cuts; I do not like zooms.";
  t.oninput = () => { S.words = t.value; keep(); ready() ? (clearTimeout(timer), timer = window.setTimeout(replan, 500)) : replan(); };
  c.append(make("h3", "", "Your own words"), make("p", "fhint", "What it must always do, never do, what you like and what you do not."), t);
  s.append(a, b, c); return s;
}
let timer = 0;
const mbWords = (mb: number) => mb >= 1000 ? `${+(mb / 1000).toFixed(2)} GB` : `${Math.round(mb)} MB`;
/** step 3: what the skill may keep, fetch and spend. It is asked before anything is built, and can be changed later on the skill's page */
export function allowForm(al: Allow, free: number | null, srcs: Source[], change: (a: Allow) => void, lock = false): HTMLElement {
  const box = make("div", "smk-allow"), gb = al.storage_mb >= 1000 && al.storage_mb % 100 === 0;
  const num = document.createElement("input"), unit = document.createElement("select"), room = make("p", "fhint"), cap = document.createElement("input");
  num.type = "number"; num.min = "0"; num.step = "any"; num.inputMode = "decimal"; num.value = String(gb ? al.storage_mb / 1000 : al.storage_mb); num.setAttribute("aria-label", "Storage in the unit beside it"); num.disabled = lock; num.dataset.f = "storage";
  for (const [v, t] of [["1", "MB"], ["1000", "GB"]]) { const o = document.createElement("option"); o.value = v; o.textContent = t; o.selected = (v === "1000") === gb; unit.append(o); } unit.setAttribute("aria-label", "MB or GB"); unit.disabled = lock;
  const mb = () => Math.max(0, parseFloat(num.value || "0") * +unit.value || 0);
  const said = () => { room.textContent = free === null ? "" : mb() > free ? `That is more than the ${mbWords(free)} free on this drive.` : `${mbWords(free)} are free on this drive.`; room.classList.toggle("warn-t", free !== null && mb() > free); };
  const fire = () => { said(); change({ ...al, storage_mb: mb(), credits_per_video: Math.max(0, parseFloat(cap.value || "0") || 0) }); };
  num.oninput = fire; unit.onchange = fire;
  const r1 = make("div", "smk-field"), l1 = make("label", "caption", "How much storage may this skill use?"); l1.append(); r1.append(l1, make("div", "smk-inline"), room); r1.querySelector(".smk-inline")!.append(num, unit); said();
  const r2 = make("div", "smk-field"); r2.append(make("div", "caption", "Where may it fetch sounds, pictures and clips from?"));
  const grp = make("div", "smk-radios"); grp.setAttribute("role", "radiogroup"); grp.setAttribute("aria-label", "Where it may fetch from");
  for (const x of srcs) { const l = document.createElement("label"), c = document.createElement("input"); c.type = "radio"; c.name = "src-" + (lock ? "l" : "c"); c.value = x.id; c.checked = al.source === x.id; c.disabled = lock; c.onchange = () => { al = { ...al, source: x.id }; change({ ...al, storage_mb: mb(), credits_per_video: Math.max(0, parseFloat(cap.value || "0") || 0) }); }; const w = make("span", "smk-opt"); w.append(make("b", "", x.label), make("small", "", x.about)); l.append(c, w); grp.append(l); }
  r2.append(grp);
  const r3 = make("div", "smk-field"); cap.type = "number"; cap.min = "0"; cap.step = "any"; cap.inputMode = "decimal"; cap.value = String(al.credits_per_video); cap.disabled = lock; cap.setAttribute("aria-label", "Most credits one video may cost"); cap.dataset.f = "cap"; cap.oninput = fire;
  const l3 = make("div", "caption", "How many credits may one video cost at most?"), in3 = make("div", "smk-inline"); in3.append(cap, make("span", "", "credits")); r3.append(l3, in3, make("p", "fhint", "The voice and everything fetched for one video counts. Over it, the work stops and asks you."));
  box.append(r1, r2, r3); return box;
}
function allow() {
  const s = sec(3, "What it may use", "Asked now, before anything is built. You can change all three later on the skill's page."); s.dataset.s = "allow";
  s.append(allowForm(S.allow, freeMb, sources, a => { S.allow = a; keep(); clearTimeout(timer); timer = window.setTimeout(replan, 400); }, locked())); return s;
}
function three() {
  const s = sec(4, "What this will do and cost"); s.dataset.s = "plan"; return s;
}
function paintPlan() {
  const s = root?.querySelector<HTMLElement>("[data-s=plan]"); if (!s) return; for (const e of [...s.children].slice(1)) e.remove();
  if (S.create && S.create.state !== "waiting") { s.append(make("p", "fhint", S.create.state === "done" ? "It is made: look below." : "It is started: look below.")); return; }
  if (!ready()) { s.append(make("p", "fhint", "Give it a name and something to learn from, and the plan appears here.")); return; }
  if (S.planWhy) { s.append(make("p", "fsaid", S.planWhy)); return; }
  if (!S.plan) { s.append(make("p", "fhint", "Working out the plan...")); return; }
  const ul = make("ol", "smk-plan"); for (const x of S.plan.steps) { const li = make("li", "", x.title); if (x.cost !== undefined && x.cost !== null) li.append(make("small", "", !x.cost ? " free" : x.low ? ` ${usd(x.low)} to ${usd(x.cost)}` : ` free, or up to ${usd(x.cost)}`)); ul.append(li); }
  const e = S.plan.estimate, cost = make("p", "fsaid", e.high <= 0 ? "It costs nothing." : `It costs about ${usd(e.low)} to ${usd(e.high)}${e.from ? ` (${e.from === "measured" ? "worked out from what earlier jobs cost" : "a first guess, not measured yet"})` : ""}.`); if (e.why) cost.append(" ", e.why);
  const pay = S.plan.payback ? make("p", "fpay", S.plan.payback) : null, extra = make("ul", "smk-lines"); for (const x of S.plan.lines ?? []) { const li = make("li"); li.append(make("b", "", `${x.what}: `), x.words); extra.append(li); }
  const go = btn(e.high <= 0 ? "Start (free)" : `Start: it costs about ${usd(e.low)} to ${usd(e.high)}`, "main", () => void start()); (go as HTMLButtonElement).disabled = locked() || starting; if (starting) go.textContent = "Starting...";
  s.append(ul, ...(S.plan.lines?.length ? [extra] : []), cost, ...(pay ? [pay] : []), go, make("small", "fhint", "Nothing is paid before you press this. This is the start: after it come first videos, the build and the trial."));
}
let starting = false;
async function start() {
  if (!ready() || starting) return; starting = true; paintPlan();
  try { const r = await ctx.post("skill", { do: "start", ...body() }); if (!r?.create) return; S.create = r.create; wipe(); ctx.note(`Creating the skill ${S.name}.`); draw(); watch(); void ctx.reload(); }
  catch { problem = "The app does not answer. Nothing was started."; progress(); }
  finally { starting = false; paintPlan(); }
}
// ---------- progress and result ----------
const ICON: Record<string, string> = { waiting: "Waiting", working: "Working", done: "Done", failed: "Did not work", skipped: "Skipped", stopped: "Stopped" };
const when = (t: string) => { const m = /^(\d{4})-(\d\d)-(\d\d)[ T](\d\d):(\d\d)/.exec(t); if (!m) return t; const d = new Date(+m[1], +m[2] - 1, +m[3], +m[4], +m[5]), today = new Date(), same = d.toDateString() === today.toDateString(); return `${same ? "today" : d.toLocaleDateString("en-GB", { day: "numeric", month: "short" })} at ${m[4]}:${m[5]}`; };
function progress() {
  const live = root?.querySelector<HTMLElement>(".smk-live"); if (!live) return; const c = S.create; live.replaceChildren(); if (!c || (c.state === "waiting" && !c.starting)) return;
  const s = sec(0, c.state === "done" ? "It is made" : c.state === "stopped" ? "Stopped" : c.state === "failed" ? "It did not work out" : c.state === "limit" ? "Waiting for your usage limit" : c.state === "over" ? "Stopped: it cost more than planned" : "Progress"); s.setAttribute("aria-live", "polite"); const ul = make("div", "smk-steps");
  if (problem) s.append(make("p", "fsaid warn-t", problem));
  if (c.starting) s.append(make("p", "fhint", "Getting ready: the hidden copy of the app that does the work is starting. This takes a few seconds."));
  else if (c.state === "limit") { const at = c.until ?? (c.until_at ? new Date(c.until_at * 1000).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" }) : ""); s.append(make("p", "fsaid", `Your usage limit is reached, so it is waiting${at ? `. It can go on from ${at}` : ""}. What was finished is kept and nothing is paid meanwhile.`)); }
  else if (c.state === "over") s.append(make("p", "fsaid", `It stopped because it cost more than planned. ${c.asks ?? "Going on pays for the rest."}`));
  else if (c.state === "stopped" && c.interrupted) s.append(make("p", "fsaid", "The app was closed while this was working. What was finished is kept; going on does the rest."));
  else if (c.state === "failed") s.append(make("p", "fsaid", c.problem ? `What went wrong: ${c.problem}` : "Look at the step that says it did not work."));
  for (const x of c.steps) { const r = make("div", `smk-step st-${x.state}`), t = make("span", "smk-t"); t.append(make("b", "", x.title)); if (x.note) t.append(make("small", "", x.note)); r.append(make("span", "smk-s", ICON[x.state] ?? x.state), t, make("span", "smk-c", x.cost === null || x.cost === undefined ? "" : usd(x.cost))); ul.append(r); }
  const left = c.estimate && c.estimate.high > 0 ? Math.max(0, c.estimate.high - (c.spent ?? 0)) : 0;
  const total = make("div", "smk-total", `So far: ${c.spent ? usd(c.spent) : "nothing paid"}${c.estimate && c.estimate.high > 0 ? ` of about ${usd(c.estimate.low)} to ${usd(c.estimate.high)}${c.estimate.from ? ` (${c.estimate.from === "measured" ? "from earlier costs" : "a first guess"})` : ""}` : ""}${c.state === "done" && c.estimate?.real ? `. It really cost ${usd(c.estimate.real)}.` : ""}`), row = make("div", "row smk-row");
  if (c.state === "working") row.append(btn("Stop", "", async () => { const r = await ctx.post("skill", { do: "stop", name: c.name }); if (r?.create) { S.create = r.create; draw(); } }), make("small", "fhint", "Stops after the step it is at. What is done is kept."));
  if (c.state === "stopped" || c.state === "failed" || c.state === "limit" || c.state === "over") row.append(btn(left > 0 ? `Go on (up to about ${usd(left)} more)` : "Go on", "main", async () => { const r = await ctx.post("skill", { do: "go_on", name: c.name }); if (r?.create) { S.create = r.create; draw(); watch(); } }), make("small", "fhint", c.state === "failed" ? "What is done is kept. Going on tries the rest again." : "What is done is kept."));
  s.append(ul, total, row); live.append(s); if (c.state === "done") live.append(result(c));
}
function result(c: Create) {
  const s = sec(0, "Your skill"), file = c.file ?? "", mine = ctx.skillOf(c.name);
  s.append(make("p", "", "The skill is one file:"), make("code", "smk-file", file || "(the file is not written yet)"));
  const row = make("div", "row smk-row");
  if (file) row.append(btn("Show the file in its folder", "", () => void ctx.post("skill", { do: "reveal", name: c.name, file })), btn("Save a copy to...", "", async () => { const p = await ctx.post("skill", { do: "pick_save", name: c.name }); if (!p?.file) return; const r = await ctx.post("skill", { do: "save", name: c.name, file: p.file }); if (r?.file) ctx.note(`Saved a copy: ${r.file}`); }), btn("Save a copy to share...", "", async () => { const p = await ctx.post("skill", { do: "pick_save", name: c.name }); if (!p?.file) return; const r = await ctx.post("skill", { do: "save", name: c.name, file: p.file, share: true }); if (r?.file) ctx.note(`Saved a copy to share: ${r.file}`); }));
  row.append(btn("Open this skill", "main", () => ctx.open(c.name)));
  if (videoOpen) row.append(btn("Use it on the open video", "", async () => { const r = await ctx.post("skill", { do: "use", name: c.name }); if (r?.ok) ctx.note(`The open video uses the skill ${S.name}.`); }));
  s.append(row);
  const w = mine?.waiting ?? 0; s.append(make("p", "fhint", w > 0 ? `${w} thing${w === 1 ? " waits" : "s wait"} for you: open the skill, then "Waiting for you".` : "Nothing waits for you right now."));
  if (c.kind === "rules") s.append(make("p", "fsaid", "This skill holds your words as rules for Claude. Make a video, keep it as an example, then ask Claude to build the skill."));
  else if (c.kind === "learning" || (!c.kind && S.videos.length && !S.made.size)) s.append(make("p", "fsaid", "This skill is still learning. Make one or two videos with it, then come back to the skill and press \"Build\" to automate it."));
  return s;
}
/** the skill page shows this after something changed elsewhere (the list reloaded) */
export function update() { if (!root?.isConnected) return; void load(); }
