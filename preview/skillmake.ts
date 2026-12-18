// The page "Create a skill": a name, what it learns from, the plan and the cost, the progress, the file. Nothing paid starts before the owner's click.
import { make } from "./menu.js";

type Post = (what: string, body: object) => Promise<any | null>;
type Step = { id: string; title: string; state: "waiting" | "working" | "done" | "failed" | "skipped" | "stopped"; cost: number | null; note: string };
export type Create = { name: string; state: "waiting" | "working" | "done" | "failed" | "stopped"; steps: Step[]; estimate?: { low: number; high: number; why: string }; file: string | null; spent: number; kind?: string | null };
type Plan = { steps: { id?: string; title: string; cost?: number | null; low?: number | null }[]; estimate: { low: number; high: number; why: string }; payback?: string };
type Made = { name: string; title: string; folder: string; example_of: string[] };
type Ctx = { post: Post; note: (t: string) => void; back: () => void; open: (name: string) => void; skillOf: (name: string) => { waiting: number; file: string | null } | null; reload: () => Promise<void> };

const S = { name: "", about: "", videos: [] as string[], made: new Set<string>(), words: "", plan: null as Plan | null, planWhy: "", create: null as Create | null, key: "" };
let ctx: Ctx, root: HTMLElement | null = null, projects: Made[] | null = null, videoOpen = false, ticker = 0, asked = 0, seeded = false;
const usd = (n: number) => n === 0 ? "free" : `$${n.toFixed(n < 0.1 ? 3 : 2)}`;
const btn = (text: string, cls: string, fn: () => void) => { const b = make("button", cls, text) as HTMLButtonElement; b.type = "button"; b.onclick = fn; return b; };
const slug = (t: string) => t.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "");
const base = (p: string) => p.split(/[\\/]/).filter(Boolean).pop() ?? p;
const sec = (n: number, title: string, hint = "") => { const s = make("section", "fsec smk"), h = make("h2"); h.append(make("span", "smk-n", String(n)), title); s.append(h); if (hint) s.append(make("p", "fhint", hint)); return s; };

/** the page; what the owner typed stays when it is painted again */
export function page(c: Ctx): HTMLElement {
  ctx = c; const box = make("div", "formats smake"); root = box; draw(); void load(); watch(); return box;
}
export function leave() { root = null; clearInterval(ticker); ticker = 0; }
export function reset() { Object.assign(S, { name: "", about: "", videos: [], made: new Set<string>(), words: "", plan: null, planWhy: "", create: null, key: "" }); seeded = false; }
async function load() {
  try { const a = await (await fetch(`/skillmake${S.name ? `?name=${encodeURIComponent(slug(S.name))}` : ""}`)).json(); projects = a.projects ?? []; videoOpen = !!a.open; if (!seeded) { seeded = true; for (const p of projects!) if (p.example_of.length) S.made.add(p.folder); } if (a.create && !S.create) S.create = a.create; } catch { projects = projects ?? []; }
  if (root?.isConnected) draw();
}
/** the progress is written by a tool in the background: look at it every two seconds while it works */
function watch() {
  clearInterval(ticker);
  ticker = window.setInterval(async () => {
    if (!root?.isConnected) { leave(); return; } if (!S.create || (S.create.state !== "working" && S.create.state !== "waiting")) return;
    const a = await ctx.post("skill", { do: "status", name: slug(S.name) }); if (a?.create) { const was = S.create?.state; S.create = a.create; progress(); if (was === "working" && a.create.state !== "working") { void ctx.reload(); if (a.create.state === "done") ctx.note(`The skill ${S.name} is made.`); } }
  }, 2000);
}
const ready = () => !!slug(S.name) && (S.videos.length > 0 || S.made.size > 0 || !!S.words.trim());
const body = () => ({ name: slug(S.name), about: S.about.trim(), videos: S.videos, examples: [...S.made], words: S.words.trim() });
function replan() {
  const n = ++asked; S.plan = null; S.planWhy = ""; paintPlan(); if (!ready()) return;
  void ctx.post("skill", { do: "plan", ...body() }).then(a => { if (n !== asked) return; if (a?.estimate) S.plan = a; else if (a?.why) S.planWhy = a.why; paintPlan(); });
}

// ---------- the page ----------
function draw() {
  if (!root) return; const at = root.parentElement?.scrollTop ?? 0, field = document.activeElement as HTMLInputElement | null, was = field?.dataset.f, from = field?.selectionStart ?? null;
  const head = make("div", "head"), back = btn("", "quiet fback", ctx.back); back.innerHTML = `<svg viewBox="0 0 16 16"><path d="M10 3 5 8l5 5"/></svg>`; back.append("Skills"); back.setAttribute("aria-label", "Back to all skills"); head.append(back, make("h1", "", "Create a skill"));
  root.replaceChildren(head, make("p", "f-about", "A skill is one file that holds how one kind of video is made. Tell Claude what it learns from; it learns, and you get the file."), one(), two(), three(), make("div", "smk-live"));
  progress(); paintPlan(); if (root.parentElement) root.parentElement.scrollTop = at;
  if (was) { const e = root.querySelector<HTMLInputElement>(`[data-f=${was}]`); if (e) { e.focus(); if (from !== null) try { e.setSelectionRange(from, from); } catch { /* a field without a cursor */ } } }
}
const locked = () => S.create?.state === "working";
function one() {
  const s = sec(1, "What is it called?"), name = make("input") as HTMLInputElement, about = make("input") as HTMLInputElement;
  name.dataset.f = "name"; name.placeholder = "Its name, for example Meme short"; name.maxLength = 60; name.value = S.name; name.setAttribute("aria-label", "Name of the skill"); name.disabled = locked();
  about.dataset.f = "about"; about.placeholder = "One sentence: what kind of video is it?"; about.maxLength = 160; about.value = S.about; about.setAttribute("aria-label", "What kind of video it is"); about.disabled = locked();
  name.oninput = () => { S.name = name.value; S.create = S.create && slug(S.name) === S.create.name ? S.create : null; replan(); };
  about.oninput = () => { S.about = about.value; };
  s.append(name, about); return s;
}
function two() {
  const s = sec(2, "What does it learn from?", "Use any mix of the three. Two videos are enough for most rules.");
  const lock = locked();
  // finished videos
  const a = make("div", "smk-src"), ha = make("h3", "", "Finished videos"); a.append(ha, make("p", "fhint", "Videos that are already made: your old ones, or another channel's. The crew watches them and writes down how they are made."));
  const pick = btn(S.videos.length ? "Choose more videos..." : "Choose videos...", "", async () => { (pick as HTMLButtonElement).disabled = true; pick.textContent = "Choosing..."; const r = await ctx.post("skill", { do: "pick_videos" }); const got: string[] = r?.files ?? []; if (got.length) S.videos = [...new Set([...S.videos, ...got])]; draw(); replan(); }) as HTMLButtonElement; pick.disabled = lock; a.append(pick);
  if (S.videos.length) { const ul = make("div", "ffiles"); for (const p of S.videos) { const r = make("div", "ffile"), x = btn("×", "quiet", () => { S.videos = S.videos.filter(y => y !== p); draw(); replan(); }); x.setAttribute("aria-label", `Remove ${base(p)}`); x.title = p; (x as HTMLButtonElement).disabled = lock; r.append(make("span", "", base(p)), x); ul.append(r); } a.append(ul); }
  // videos made here
  const b = make("div", "smk-src"); b.append(make("h3", "", "Videos made in this app"), make("p", "fhint", "The ones you kept as examples are ticked. Tick the others you want it to learn from."));
  if (projects === null) b.append(make("p", "fhint", "Looking for your videos...")); else if (!projects.length) b.append(make("p", "fhint", "There are no videos made here yet."));
  else { const ul = make("div", "smk-list"); for (const p of projects) { const l = document.createElement("label"), c = document.createElement("input"); c.type = "checkbox"; c.checked = S.made.has(p.folder); c.disabled = lock; c.onchange = () => { c.checked ? S.made.add(p.folder) : S.made.delete(p.folder); replan(); }; l.append(c, make("span", "", p.title)); if (p.example_of.length) l.append(make("small", "pill ok", "kept as an example")); ul.append(l); } b.append(ul); }
  // the owner's words
  const c = make("div", "smk-src"), t = document.createElement("textarea"); t.dataset.f = "words"; t.rows = 4; t.value = S.words; t.disabled = lock; t.setAttribute("aria-label", "Your own words"); t.placeholder = "For example: always a caption on the first second. Never music under the voice. I like fast cuts; I do not like zooms.";
  t.oninput = () => { S.words = t.value; ready() ? (clearTimeout(timer), timer = window.setTimeout(replan, 500)) : replan(); };
  c.append(make("h3", "", "Your own words"), make("p", "fhint", "What it must always do, never do, what you like and what you do not."), t);
  s.append(a, b, c); return s;
}
let timer = 0;
function three() {
  const s = sec(3, "What this will do and cost"); s.dataset.s = "plan"; return s;
}
function paintPlan() {
  const s = root?.querySelector<HTMLElement>("[data-s=plan]"); if (!s) return; for (const e of [...s.children].slice(1)) e.remove();
  if (S.create && S.create.state !== "waiting") { s.append(make("p", "fhint", S.create.state === "done" ? "It is made: look below." : "It is started: look below.")); return; }
  if (!ready()) { s.append(make("p", "fhint", "Give it a name and something to learn from, and the plan appears here.")); return; }
  if (S.planWhy) { s.append(make("p", "fsaid", S.planWhy)); return; }
  if (!S.plan) { s.append(make("p", "fhint", "Working out the plan...")); return; }
  const ul = make("ol", "smk-plan"); for (const x of S.plan.steps) { const li = make("li", "", x.title); if (x.cost !== undefined && x.cost !== null) li.append(make("small", "", !x.cost ? " free" : x.low ? ` ${usd(x.low)} to ${usd(x.cost)}` : ` free, or up to ${usd(x.cost)}`)); ul.append(li); }
  const e = S.plan.estimate, cost = make("p", "fsaid", e.high <= 0 ? "It costs nothing." : `It costs about ${usd(e.low)} to ${usd(e.high)}.`); if (e.why) cost.append(" ", e.why);
  const pay = S.plan.payback ? make("p", "fpay", S.plan.payback) : null;
  const go = btn(e.high <= 0 ? "Start" : `Start (about ${usd(e.low)} to ${usd(e.high)})`, "main", () => void start()); (go as HTMLButtonElement).disabled = locked();
  s.append(ul, cost, ...(pay ? [pay] : []), go, make("small", "fhint", "Nothing is paid before you press this. This is the start: after it come first videos, the build and the trial."));
}
async function start() {
  if (!ready()) return; const r = await ctx.post("skill", { do: "start", ...body() }); if (!r?.create) return; S.create = r.create; ctx.note(`Creating the skill ${S.name}.`); draw(); watch(); void ctx.reload();
}
// ---------- progress and result ----------
const ICON: Record<string, string> = { waiting: "Waiting", working: "Working", done: "Done", failed: "Did not work", skipped: "Skipped", stopped: "Stopped" };
function progress() {
  const live = root?.querySelector<HTMLElement>(".smk-live"); if (!live) return; const c = S.create; live.replaceChildren(); if (!c || c.state === "waiting") return;
  const s = sec(4, c.state === "done" ? "It is made" : "Progress"); s.setAttribute("aria-live", "polite"); const ul = make("div", "smk-steps");
  for (const x of c.steps) { const r = make("div", `smk-step st-${x.state}`), t = make("span", "smk-t"); t.append(make("b", "", x.title)); if (x.note) t.append(make("small", "", x.note)); r.append(make("span", "smk-s", ICON[x.state] ?? x.state), t, make("span", "smk-c", x.cost === null || x.cost === undefined ? "" : usd(x.cost))); ul.append(r); }
  const total = make("div", "smk-total", `So far: ${usd(c.spent ?? 0)}${c.estimate && c.estimate.high > 0 ? ` of about ${usd(c.estimate.low)} to ${usd(c.estimate.high)}` : ""}`), row = make("div", "row smk-row");
  if (c.state === "working") row.append(btn("Stop", "", async () => { const r = await ctx.post("skill", { do: "stop", name: c.name }); if (r?.create) { S.create = r.create; draw(); } }));
  if (c.state === "stopped" || c.state === "failed") row.append(btn("Go on", "main", async () => { const r = await ctx.post("skill", { do: "go_on", ...body() }); if (r?.create) { S.create = r.create; draw(); watch(); } }), make("small", "fhint", c.state === "stopped" ? "What is done is kept." : "What is done is kept. Going on tries the rest again."));
  s.append(ul, total, row); live.append(s); if (c.state === "done") live.append(result(c));
}
function result(c: Create) {
  const s = sec(5, "Your skill"), file = c.file ?? "", mine = ctx.skillOf(c.name);
  s.append(make("p", "", "The skill is one file:"), make("code", "smk-file", file || "(the file is not written yet)"));
  const row = make("div", "row smk-row");
  if (file) row.append(btn("Show the file in its folder", "", () => void ctx.post("skill", { do: "reveal", name: c.name, file })), btn("Save a copy to...", "", async () => { const p = await ctx.post("skill", { do: "pick_save", name: c.name }); if (!p?.file) return; const r = await ctx.post("skill", { do: "save", name: c.name, file: p.file }); if (r?.file) ctx.note(`Saved a copy: ${r.file}`); }));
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
