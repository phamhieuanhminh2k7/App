// The crew: a team of cheaper Claudes that make a Short together. Who waits for whom is fixed in a flow.
// The page "Crew" shows the flow and lets the owner change an agent; a run is followed live in a card in the chat
// and in a big view over the editor. All text is put in as text, never as page code.
import { make, question } from "./menu.js";
import { write } from "./chat.js";

type Model = "haiku" | "sonnet" | "opus" | "fable";
export type Step = { id: string; title: string; about: string; agent: string | null; code: boolean; needs: string[]; each: string | null; back_to: string | null; rounds: number; off: boolean; optional?: boolean };
export type Flow = { id: string; name: string; about: string; steps: Step[]; likely?: number | null; range?: [number, number] | null };
export type Agent = { id: string; title: string; about: string; model: Model; effort: "low" | "medium" | "high"; looks: boolean; writes: boolean; prompt: string; last: { worth: number; seconds: number } | null; own: boolean; changed?: boolean };
type JobState = "wait" | "run" | "done" | "failed" | "stopped" | "skipped";
export type Job = { id: string; step: string; title: string; agent: string | null; model: string | null; state: JobState; round: number; now: string; started: number | null; ended: number | null; worth: number; uses: number; steps: { text: string; says?: boolean; bad?: boolean }[]; report: string; issues: Issue[]; task?: string; part?: number | null } & PlanJob;
/** what a job of a plan has more: its kind, who and why, what it waits for, the brief and the layers of instructions above it */
type PlanJob = { kind?: string; level?: string | null; why?: string; needs?: string[]; brief?: string; layers?: string[]; for?: string | null; writes_for?: string | null; target?: string | null; between?: [number, number] | null; use?: { new: number; read: number; out: number }; fixed_chars?: number };
type Part = { n: number; id: string; a: number; b: number; branch: string; title: string; beats: [number, string][] };
type Kind = { title: string; tools?: string[]; cards?: string[]; check?: boolean; builds?: boolean; role?: string; about?: string; code?: string };
type Branch = { about: string; jobs?: { kind: string; needs: string[] }[]; flow?: string };
type Kinds = { kinds: Record<string, Kind>; branches: Record<string, Branch>; tiers?: string[]; needs_of?: Record<string, string> };
type Cells = Record<string, Record<string, [number | null, number, number]>>;
type Capability = { about?: string; uses: Record<string, string>; kinds: Record<string, { source?: string; cells?: Cells; fixed?: { model: string; level?: string } }> };
type Issue = { at: number | null; text: string; fixed: boolean };
export type Run = { id: string; flow: string; video: string; title: string; state: "run" | "done" | "failed" | "stopped"; started: number; ended: number | null; worth: number; percent: number | null; jobs: Job[]; report: string; kind?: string; by?: string | null; parts?: Part[] };
type Past = { id: string; flow: string; video: string; state: Run["state"]; started: number; ended: number | null; worth: number; percent: number | null; title?: string };
type Data = { flows: Flow[]; agents: Agent[]; runs: Past[]; run: Run | null; kinds: Kinds; capability: Capability };
type Post = (what: string, body: object) => Promise<any | null>;

/** what the page asks of the rest of the app: a ready sentence for the chat */
export const hooks = { ask: (_text: string) => {}, video: (): string | null => null };

let post: Post = async () => null, note: (t: string) => void = () => {}, jump: (s: number) => void = () => {};
let data: Data | null = null, loading: Promise<void> | null = null, latest: Run | null = null;
let opened = false, draft: { agent: string; text: string } | null = null, page: HTMLElement | null = null, flowId = localStorage.getItem("crewFlow") || "", picked = "", graphs = 0;
const cards = new Map<string, Set<HTMLElement>>();

{ if (!document.querySelector('link[href="/crew.css"]')) { const l = document.createElement("link"); l.rel = "stylesheet"; l.href = "/crew.css"; document.head.append(l); } }

// ---------- words ----------
const MODEL: Record<string, string> = { haiku: "Haiku", sonnet: "Sonnet", opus: "Opus", fable: "Fable" };
const MODEL_ABOUT: Record<string, string> = { haiku: "Quick and the cheapest. Good for checking and simple work", sonnet: "Careful and still cheap. Good for most work", opus: "The best judge and planner. Costs much more", fable: "The strongest. Costs about twice as much as Opus" };
const STATE: Record<string, string> = { wait: "Waits", run: "Working", done: "Done", failed: "Went wrong", stopped: "Stopped", skipped: "Left out" };
const RUN: Record<string, string> = { run: "At work", done: "Finished", failed: "Went wrong", stopped: "Stopped" };
const money = (w: number) => w <= 0 ? "free" : w < 0.01 ? "under $0.01" : `$${w.toFixed(w < 10 ? 2 : 0)}`;
/** rounded first, then split: never "3 min 60 s". Above 3 minutes only whole minutes */
const long = (x: number) => { const s = Math.max(0, Math.round(x)), m = Math.round(s / 60); return s < 60 ? `${s} s` : s < 180 ? (s % 60 ? `${Math.floor(s / 60)} min ${s % 60} s` : `${s / 60} min`) : m < 60 ? `${m} min` : `${Math.floor(m / 60)} h${m % 60 ? ` ${m % 60} min` : ""}`; };
const clock = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
const now = () => Date.now() / 1000;
const took = (a: number | null, b: number | null) => a ? long((b ?? now()) - a) : "";
/** the owner thinks in "% of my 5-hour limit": about $0.50 of tokens is 1% of it. Measured (percent) only when no price is known */
const pct = (p: number) => p < 1 ? "under 1%" : `about ${Math.round(p)}%`;
const part = (r: { percent: number | null; worth: number }, short = false) => r.worth > 0 ? (short ? pct(r.worth / 0.5) : `${pct(r.worth / 0.5)} · ${money(r.worth)} of tokens`) : r.percent != null ? `${pct(r.percent)}${short ? "" : " of the 5-hour limit"}` : "";
const partTitle = "Of your 5-hour limit. About $0.50 of tokens is 1% of it";
const pc = (w: number) => w / 0.5 < 1 ? "under 1%" : `${Math.round(w / 0.5)}%`;
/** what a run of a crew costs: the span over past runs, and the last full one */
function costLine(f: Flow) {
  const r = f.range, last = f.likely ? ` · last time ${money(f.likely)}` : "";
  if (r && r[1] > r[0] * 1.15 && pc(r[0]) === pc(r[1])) return `A run costs ${pc(r[1])} of a 5-hour limit (${money(r[0])} to ${money(r[1])} of tokens)${last}`;
  if (r && r[1] > r[0] * 1.15) return `A run costs about ${pc(r[0]) === "under 1%" ? "under 1%" : pc(r[0])} to ${pc(r[1])} of a 5-hour limit (${money(r[0])} to ${money(r[1])} of tokens)${last}`;
  const w = r ? (r[0] + r[1]) / 2 : f.likely!; return `A run costs about ${pc(w)} of a 5-hour limit (${money(w)} of tokens)${r ? last : ", from the last run"}`;
}
/** what a model choice does to cost and time, from runs measured on a 164 s video */
const BUILD: Record<string, string> = {
  haiku: "Haiku builders: about $0.49 and 8 min for a 164 s video. The cheapest.",
  sonnet: "Sonnet builders: about $1.44 and 4 min for a 164 s video. About 3 times the tokens of Haiku, twice as fast.",
  opus: "Opus builders were not measured. One Opus making a whole 164 s video alone took about $3.56 and 17 min: 7 times the tokens of Haiku builders, and slower.",
  fable: "Fable was not measured as a builder. It costs about twice as much as Opus.",
};
const RATIO: Record<string, number> = { haiku: 1, sonnet: 3, opus: 6, fable: 12 };
function effect(ag: Agent, builder: boolean) {
  if (builder) return BUILD[ag.model] ?? "";
  const n = RATIO[ag.model] ?? 1; return ag.model === "haiku" ? "Haiku: the cheapest and quickest." : `${MODEL[ag.model]}: about ${n} times the tokens of Haiku for the same work${ag.model === "sonnet" ? ", and more careful" : ag.model === "opus" ? ", and the best judge" : ""}.`;
}
const times = (n: number) => n === 1 ? "once" : n === 2 ? "twice" : `${n} times`;
function day(s: number) {
  const d = new Date(s * 1000), n = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(d).setHours(0, 0, 0, 0)) / 864e5), hm = d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
  return n === 0 ? `Today at ${hm}` : n === 1 ? `Yesterday at ${hm}` : `${d.toLocaleDateString("en-GB", { day: "numeric", month: "short" })} at ${hm}`;
}
function tag(model: string | null | undefined, code = false, off = false) {
  const t = make("small", `mtag ${code ? "m-code" : `m-${model ?? "none"}`}${off ? " off" : ""}`, code ? "App" : MODEL[model ?? ""] ?? (model || "")); t.title = code ? "Done by the app itself, not by an AI. Costs nothing" : MODEL_ABOUT[model ?? ""] ?? ""; return t;
}
function btn(text: string, cls: string, k: string, run: () => void) { const b = make("button", cls, text) as HTMLButtonElement; b.type = "button"; b.dataset.k = k; b.onclick = e => { e.stopPropagation(); run(); }; return b; }
/** draws again without losing the keyboard's place */
function keep(root: HTMLElement, draw: () => void) {
  const a = document.activeElement as HTMLElement | null, k = a && root.contains(a) ? a.dataset.k : undefined; draw();
  if (k) root.querySelector<HTMLElement>(`[data-k="${CSS.escape(k)}"]`)?.focus({ preventScroll: true });
}

// ---------- the data ----------
async function load(force = false) {
  if (data && !force) return; if (loading && !force) return loading;
  loading = (async () => { const vs = fetch("/videos").then(x => x.ok ? x.json() : []).then((L: { name: string; title: string }[]) => { for (const v of L) titles.set(v.name, v.title); }).catch(() => {}); const r = await fetch("/crew"); await vs; if (!r.ok) throw new Error(String(r.status)); const d: Data = await r.json(); data = { flows: d.flows ?? [], agents: d.agents ?? [], runs: d.runs ?? [], run: d.run ?? null, kinds: d.kinds ?? { kinds: {}, branches: {} }, capability: d.capability ?? { uses: {}, kinds: {} } }; if (latest && (!data.run || data.run.id === latest.id)) data.run = latest; else if (data.run) latest = data.run; })();
  try { await loading; } finally { loading = null; }
}
const titles = new Map<string, string>();
/** what the owner calls the video of a run: its title, not the folder (a run's own title is often just the crew's name) */
const videoName = (r: { video: string; title?: string; flow: string }) => { const n = r.video.split("/").pop() ?? r.video; return titles.get(r.video) ?? titles.get(n) ?? (r.title && r.title !== flowOf(r.flow)?.name ? r.title : n.replaceAll("_", " ")); };
/** a run that says "at work" but is not the one this app runs was cut off (the app was closed meanwhile) */
const stateNow = (r: { id: string; state: Run["state"] }) => r.state === "run" && data && data.run?.id !== r.id && latest?.id !== r.id ? "stopped" : r.state;
/** a run of one agent alone (not of a flow): its name is the agent's, and its title is the task it was given */
const lone = (r: Run) => !flowOf(r.flow) && r.jobs.length <= 1;
const runName = (r: Run) => isPlan(r) ? "Any video" : lone(r) ? (r.jobs[0] ? jobName(r.jobs[0]).main : "One agent") : flowOf(r.flow)?.name ?? "The crew";
/** what a single agent was asked, in the owner's words */
const taskOf = (r: Run) => { const j = r.jobs[0], t = j?.task || (r.title && r.title !== runName(r) && r.title !== j?.title ? r.title : ""); return t; };
const flowOf = (id: string) => data?.flows.find(f => f.id === id);
const agentOf = (id: string | null) => id ? data?.agents.find(a => a.id === id) : undefined;
const jobsOf = (r: Run, s: string) => r.jobs.filter(j => j.step === s);
function stateOf(L: Job[], off = false): JobState {
  if (off) return "skipped"; if (!L.length) return "wait"; const has = (s: JobState) => L.some(j => j.state === s);
  return has("run") ? "run" : has("failed") ? "failed" : L.every(j => j.state === "done" || j.state === "skipped") ? (L.every(j => j.state === "skipped") ? "skipped" : "done") : has("stopped") ? "stopped" : has("done") ? "run" : "wait";
}
/** the steps of a run in their order: from its flow, else from its jobs */
function stepsOf(r: Run): Step[] {
  const f = flowOf(r.flow); if (f) return f.steps; const seen: Step[] = [];
  for (const j of r.jobs) if (!seen.some(s => s.id === j.step)) seen.push({ id: j.step, title: j.title.split(":")[0], about: "", agent: j.agent, code: !j.model, needs: [], each: null, back_to: null, rounds: 0, off: false });
  return seen;
}
const may = (f: Flow, s: Step) => s.optional ?? (!s.code && (!!s.back_to || !f.steps.some(x => x.needs.includes(s.id))));
const cut = (t: string, n: number) => { t = t.replace(/\s+/g, " ").trim(); return t.length > n ? t.slice(0, n - 1).trimEnd() + "…" : t; };
/** one name everywhere: where a step has an agent, the agent's title; the step's own title only as a small line when it says more */
const near = (a: string, b: string) => b.toLowerCase().includes(a.toLowerCase().slice(0, 4));
function stepName(s: Step) { const ag = s.code ? undefined : agentOf(s.agent); if (!ag) return { main: s.title, sub: "" }; return { main: ag.title, sub: s.each ? "for each part" : near(s.title, ag.title) ? "" : s.title }; }
function jobName(j: Job) { if (j.kind) return planName(j); const ag = agentOf(j.agent); if (ag && NOTES.includes(ag.id)) return { main: j.title, sub: "" }; if (!ag) return { main: j.title, sub: j.task ? cut(j.task, 90) : "" }; const i = j.title.indexOf(": "); return { main: ag.title, sub: j.task ? cut(j.task, 90) : i > 0 ? j.title.slice(i + 2) : near(j.title, ag.title) ? "" : j.title }; }
/** the agents of the owner's notes: their jobs are called by what they do and where ("Change: 0 to 30 s") */
const NOTES = ["note_fixer", "note_checker"];
const both = (n: { main: string; sub: string }) => n.sub ? `${n.main} (${n.sub})` : n.main;
/** an agent that checks: it can send work back somewhere, or is called so */
const checks = (id: string | null) => !!id && (!!data?.flows.some(f => f.steps.some(s => s.agent === id && s.back_to)) || /check|review|critic/i.test(`${id} ${agentOf(id)?.title ?? ""}`));
const jsonish = (t: string) => /^\s*[[{]/.test(t);
/** the problems a job found: from the server, else read out of an answer it gave as JSON */
function issuesOf(j: Job): Issue[] {
  const byTime = (L: Issue[]) => [...L].sort((a, b) => (a.at ?? 1e9) - (b.at ?? 1e9));
  if (j.issues.length) return byTime(j.issues);
  for (const t of [j.report, ...j.steps.filter(s => s.says).map(s => s.text).reverse()]) {
    if (!jsonish(t)) continue; try { const o = JSON.parse(t), L = Array.isArray(o) ? o : o?.issues; if (Array.isArray(L)) return L.map((x: any) => ({ at: typeof x?.at === "number" ? x.at : null, text: String(x?.problem ?? x?.text ?? "") + (x?.fix ? ` -> ${x.fix}` : ""), fixed: !!x?.fixed })).filter(x => x.text).sort((a, b) => (a.at ?? 1e9) - (b.at ?? 1e9)); } catch { /* cut short */ }
  }
  return [];
}
const problems = (n: number) => n === 1 ? "1 problem found" : `${n} problems found`;
/** what a step that is an answer in JSON says, in words */
const stepText = (s: { text: string; says?: boolean }) => {
  if (!s.says || !jsonish(s.text)) return s.text;
  try { const o = JSON.parse(s.text), L = Array.isArray(o) ? o : o?.issues; return Array.isArray(L) ? `Gave its answer: ${L.length ? problems(L.length) : "no problems"}` : "Gave its answer"; }
  catch { const n = (s.text.match(/"problem"\s*:/g) ?? []).length; return n ? `Gave its answer: ${problems(n)}` : "Gave its answer"; }
};
/** a moment of the video: a button that shows it in the preview when this video is open, else only its time */
function momentBtn(r: Run, i: Issue, k: string, after?: () => void) {
  if (i.at == null) return null; const here = hooks.video() === r.video && !document.body.classList.contains("at-home");
  if (!here) { const t = make("span", "at", clock(i.at)); t.title = "Open this video to go to this moment"; return t; }
  const b = btn(clock(i.at), "at", k, () => { jump(i.at!); after?.(); }); b.title = "Show this moment in the preview"; b.setAttribute("aria-label", `Show ${clock(i.at)} in the preview`); return b;
}
/** a problem as the owner reads it: what is wrong, and what would fix it */
function issueLine(r: Run, i: Issue, k: string, full: boolean, after?: () => void) {
  const li = make("li", i.fixed ? "fixed" : ""), at = momentBtn(r, i, k, after), [what, fix] = i.text.split(/\s*->\s*/, 2); if (at) li.append(at);
  const w = make("span", "", full ? what : cut(what, 140)); if (full && fix) w.append(make("small", "fix", `Fix: ${fix}`)); else if (!full) w.title = i.text; li.append(w); if (i.fixed) li.append(make("small", "pill ok", "Fixed")); return li;
}
const count = (r: Run) => ({ done: r.jobs.filter(j => j.state === "done").length, all: r.jobs.filter(j => j.state !== "skipped").length, bad: r.jobs.filter(j => j.state === "failed").length, run: r.jobs.filter(j => j.state === "run") });

// ---------- the flow as a graph ----------
function depths(f: Flow) {
  const d = new Map<string, number>(), at = (s: Step, seen: Set<string>): number => {
    if (d.has(s.id)) return d.get(s.id)!; if (seen.has(s.id)) return 0; seen.add(s.id);
    const n = Math.max(-1, ...s.needs.map(id => { const x = f.steps.find(y => y.id === id); return x ? at(x, seen) : -1; })) + 1; d.set(s.id, n); return n;
  };
  for (const s of f.steps) at(s, new Set()); return d;
}
type Graph = { run?: Run; picked?: string; pick: (s: Step, j?: Job) => void };
const W = 190, H = 112, GX = 52, GY = 26;
function graph(f: Flow, o: Graph) {
  const d = depths(f), cols: Step[][] = []; for (const s of f.steps) (cols[d.get(s.id)!] ??= []).push(s);
  const backs = f.steps.filter(s => s.back_to && f.steps.some(x => x.id === s.back_to)), targets = [...new Set(backs.map(s => s.back_to!))], top = targets.length ? 34 + targets.length * 24 : 12, most = Math.max(1, ...cols.map(c => c?.length ?? 0));
  const at = new Map<string, { x: number; y: number; c: number; r: number }>();
  cols.forEach((c, ci) => (c ?? []).forEach((s, ri) => at.set(s.id, { x: 12 + ci * (W + GX), y: top + ((most - c.length) * (H + GY)) / 2 + ri * (H + GY), c: ci, r: ri })));
  const wide = 24 + cols.length * (W + GX) - GX, high = top + most * (H + GY) - GY + 22, id = `cg${++graphs}`;
  const box = make("div", "cg-in"); box.style.width = `${wide}px`; box.style.height = `${high}px`;
  const NS = "http://www.w3.org/2000/svg", svg = document.createElementNS(NS, "svg"); svg.setAttribute("width", String(wide)); svg.setAttribute("height", String(high)); svg.setAttribute("aria-hidden", "true"); svg.classList.add("cg-lines"); svg.style.width = `${wide}px`; svg.style.height = `${high}px`;
  const p = (cls: string, dd: string, end = true) => { const e = document.createElementNS(NS, "path"); e.setAttribute("d", dd); e.setAttribute("class", cls); if (end) e.setAttribute("marker-end", `url(#${id}-${cls.includes("back") ? "b" : cls.includes("lit") ? "l" : "a"})`); svg.append(e); };
  svg.innerHTML = `<defs>${["a", "l", "b"].map(k => `<marker id="${id}-${k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="head-${k}" d="M1 1 9 5 1 9z"/></marker>`).join("")}</defs>`;
  const live = (s: string) => o.run ? stateOf(jobsOf(o.run, s), f.steps.find(x => x.id === s)?.off) : null;
  for (const s of f.steps) for (const n of s.needs) {
    const a = at.get(n), b = at.get(s.id); if (!a || !b) continue; const x1 = a.x + W + 2, y1 = a.y + H / 2, x2 = b.x - 4, y2 = b.y + H / 2, m = (x1 + x2) / 2, st = live(n);
    p(`edge${st === "done" ? " lit" : ""}${o.run && st !== "done" ? " later" : ""}`, `M${x1} ${y1} C${m} ${y1} ${m} ${y2} ${x2} ${y2}`);
  }
  // who can send work back: one level and one label for each step that gets work back
  targets.forEach((to, k) => {
    const L = backs.filter(s => s.back_to === to), b = at.get(to)!, y = top - 20 - k * 24, x2 = b.x + W / 2 + 14 - k * 12, r = 8; let far = x2, sent = 0;
    for (const s of L) {
      const a = at.get(s.id)!, x1 = a.x + W / 2 + 14 + k * 6, n = o.run ? jobsOf(o.run, s.id).reduce((m, j) => m + Math.max(0, j.round - 1), 0) : 0; sent += n; far = Math.max(far, x1);
      p(`back${n ? " used" : ""}`, `M${x1} ${a.y - 2} V${y + r} Q${x1} ${y} ${x1 - r} ${y} H${x2 + r} Q${x2} ${y} ${x2} ${y + r} V${b.y - 4}`);
    }
    const t = document.createElementNS(NS, "text"); t.setAttribute("x", String((far + x2) / 2)); t.setAttribute("y", String(y - 5)); t.setAttribute("text-anchor", "middle"); t.setAttribute("class", `back-t${sent ? " used" : ""}`);
    const who = L.length === 1 ? stepName(L[0]).main : `${L.length} ${L.every(s => /review/i.test(stepName(s).main)) ? "reviewers" : "checkers"}`, most_ = Math.max(...L.map(s => s.rounds)), tn = stepName(f.steps.find(x => x.id === to)!).main;
    t.textContent = sent ? `Work went back to ${tn} ${times(sent)}` : `${who} can send work back to ${tn}, at most ${times(most_)}${L.some(s => s.each) ? " for each part" : ""}`;
    const tip = document.createElementNS(NS, "title"); tip.textContent = L.map(s => `${stepName(s).main}: at most ${times(s.rounds)}`).join("\n"); t.append(tip); svg.append(t);
  });
  box.append(svg);
  for (const s of f.steps) {
    const q = at.get(s.id)!, node = make("div", "cn"), ag = agentOf(s.agent), L = o.run ? jobsOf(o.run, s.id) : [], st = live(s.id);
    node.style.left = `${q.x}px`; node.style.top = `${q.y}px`; node.style.width = `${W}px`; node.style.height = `${H}px`;
    node.classList.toggle("code", s.code); node.classList.toggle("off", s.off); node.classList.toggle("each", !!s.each && (!o.run || L.length > 1)); node.classList.toggle("on", o.picked === s.id || (!!o.picked && L.some(j => j.id === o.picked))); if (st) node.classList.add(`s-${st}`);
    const main = make("button", "cn-main") as HTMLButtonElement; main.type = "button"; main.dataset.k = `step:${s.id}`; main.dataset.c = String(q.c); main.dataset.r = String(q.r);
    const nm = stepName(s), left = s.off || (L.length > 0 && L.every(j => j.state === "skipped")), head = make("span", "cn-top"), b = make("b", "", nm.main); b.title = both(nm); head.append(b, tag(L.find(j => j.model)?.model ?? ag?.model, s.code, left)); main.append(head); if (nm.sub) main.append(make("span", "cn-sub2", nm.sub));
    const title = (id: string) => { const x = f.steps.find(y => y.id === id); return x ? stepName(x).main : ""; }, needs = s.needs.map(title).filter(Boolean), gives = f.steps.filter(x => x.needs.includes(s.id)).map(x => stepName(x).main);
    if (!o.run) {
      main.append(make("span", "cn-about", s.about || ag?.about || ""));
      const foot = make("span", "cn-foot"); if (s.off) foot.append(make("span", "", "Left out"));
      if (ag?.last) foot.append(make("span", "cost", part({ worth: ag.last.worth, percent: null }, true))); else if (s.code) foot.append(make("span", "cost", "free")); main.append(foot);
      main.setAttribute("aria-label", `${both(nm)}. ${s.code ? "Done by the app." : `${MODEL[ag?.model ?? ""] ?? ""}.`} ${(s.about || ag?.about || "").replace(/([^.!?])$/, "$1.")} ${needs.length ? `Needs ${needs.join(", ")}.` : "Starts first."} ${gives.length ? `Gives its work to ${gives.join(", ")}.` : ""}${s.off ? " Left out." : ""}`);
    } else {
      const c = L.filter(j => j.state === "done" || j.state === "skipped").length, bad = L.filter(j => j.state === "failed").length, one = L.length === 1 ? L[0] : null;
      const why = L.find(j => j.state === "skipped" && j.report)?.report, line = left ? (why ? `Left out: ${why}` : "Left out") : one ? (one.state === "run" ? one.now || "Working" : one.state === "done" && one.round > 1 ? `Done on try ${one.round}` : STATE[one.state]) : L.length && L.every(j => j.state === "stopped" || j.state === "skipped") ? STATE[stateOf(L)] : L.length ? `${c} of ${L.length} done${bad ? `, ${bad} went wrong` : ""}` : "Waits";
      main.append(make("span", `cn-now${one?.state === "run" ? " live" : ""}`, o.run.state !== "run" && (line === "Waits" || line === STATE.wait) ? "Did not start" : line));
      const foot = make("span", "cn-foot"), spent = L.reduce((n, j) => n + j.worth, 0), t0 = Math.min(...L.map(j => j.started ?? Infinity)), t1 = L.some(j => j.state === "run" || j.state === "wait") ? null : Math.max(0, ...L.map(j => j.ended ?? 0));
      foot.append(make("span", "", isFinite(t0) ? took(t0, t1) : ""), make("span", "cost", s.code ? "" : spent ? part({ worth: spent, percent: null }, true) : "")); main.append(foot);
      main.setAttribute("aria-label", `${both(nm)}: ${line}.`);
      if (L.length > 1) {
        const marks = make("span", "cn-jobs"); for (const j of L) { const m = btn("", `jm s-${j.state}${j.round > 1 ? " again" : ""}${o.picked === j.id ? " on" : ""}`, `job:${j.id}`, () => o.pick(s, j)); m.title = `${both(jobName(j))}: ${STATE[j.state]}${j.round > 1 ? ` (try ${j.round})` : ""}`; m.setAttribute("aria-label", m.title); marks.append(m); }
        node.append(marks);
      }
    }
    main.onclick = () => o.pick(s, o.run ? (L.find(j => j.state === "failed") ?? L.find(j => j.state === "run") ?? (L.length === 1 ? L[0] : undefined)) : undefined);
    node.prepend(main); box.append(node);
  }
  box.onkeydown = e => {
    const t = e.target as HTMLElement; if (!t.classList.contains("cn-main") || !["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(e.key)) return;
    const c = +t.dataset.c!, r = +t.dataset.r!, L = [...box.querySelectorAll<HTMLElement>(".cn-main")], y = t.getBoundingClientRect().top;
    const to = e.key === "ArrowUp" || e.key === "ArrowDown" ? L.find(b => +b.dataset.c! === c && +b.dataset.r! === r + (e.key === "ArrowDown" ? 1 : -1))
      : L.filter(b => +b.dataset.c! === c + (e.key === "ArrowRight" ? 1 : -1)).sort((a, b) => Math.abs(a.getBoundingClientRect().top - y) - Math.abs(b.getBoundingClientRect().top - y))[0];
    if (to) { e.preventDefault(); to.focus(); to.scrollIntoView({ block: "nearest", inline: "nearest" }); }
  };
  box.dataset.wide = String(wide); const g = make("div", "cg"); g.setAttribute("role", "group"); g.setAttribute("aria-label", "The crew. Arrows: who gives its work to whom. Arrow keys move between the steps"); g.append(box); return g;
}

// ---------- the page "Crew" ----------
/** a wide crew is made a little smaller to fit, down to 4/5 of its size; more than that scrolls */
function fit() { for (const b of document.querySelectorAll<HTMLElement>(".cg-in")) { const big_ = b.closest<HTMLElement>(".cl-graph"), room = (big_ ?? b.parentElement!).clientWidth - (big_ ? 44 : 40); b.style.zoom = String(Math.max(big_ ? 0.6 : 0.8, Math.min(1, room / +b.dataset.wide!))); } }
addEventListener("resize", fit);
// Esc closes the agent's panel wherever the keyboard is on the page (not while a question or the big view is open)
addEventListener("keydown", e => { if (e.key !== "Escape" || !shown() || !picked || document.querySelector("dialog[open]") || e.defaultPrevented) return; const f = data && (flowOf(flowId) ?? data.flows[0]), s = f?.steps.find(x => x.id === picked); if (s) { e.preventDefault(); void pick(s); } });
export const runOf = (id: string) => latest?.id === id ? latest : null;
export function start(p: Post, n: (t: string) => void, j: (second: number) => void) { post = p; note = n; jump = j; }
export async function draw(to: HTMLElement) {
  if (page !== to || !shown()) { picked = ""; opened = false; }      // coming back to the page: no agent's panel opens by itself
  page = to; const box = make("div", "crew"); box.append(make("div", "crew-wait", "Reading the crew...")); to.replaceChildren(box);
  try { await load(true); } catch { if (page === to) box.replaceChildren(make("h1", "", "Crew"), make("div", "nothing", "The crew could not be read. Is the app's engine still running?")); return; }
  if (page === to) paint();
}
const shown = () => !!page?.isConnected && !!page.querySelector(".crew");
function paint() {
  if (!page || !data) return; const root = page.querySelector<HTMLElement>(".crew") ?? make("div", "crew"); if (!root.isConnected) page.replaceChildren(root);
  const sc = page.scrollTop, gx = root.querySelector(".cg")?.scrollLeft ?? 0;
  keep(root, () => {
    root.replaceChildren(); const head = make("div", "head"), newer = btn("Make a new agent or crew", "", "new", () => hooks.ask("I want to change my crew. Make a new agent that ... It needs the work of ... and gives its work to ... Use Haiku or Sonnet if that is enough."));
    newer.title = "Writes a sentence for Claude in the chat, for you to finish"; head.append(make("h1", "", "Crew"), newer); root.append(head);
    if (flowId === ANY) { tabs(root); planPage(root); root.classList.remove("has-side"); return; }
    if (!data!.flows.length) { root.append(make("div", "nothing", "No crew yet. A crew is a team of quick, cheap Claudes that make a video together, with checkers and one careful reviewer at the end. Start one with \"Make a new agent or crew\".")); drawRuns(root); return; }
    const f = flowOf(flowId) ?? data!.flows[0]; flowId = f.id;
    tabs(root);
    const r = data!.run; if (r && r.state === "run") { const c = count(r), live = make("div", "crew-now"); live.append(make("i"), make("span", "", `The crew is at work on "${r.title || r.video}": ${c.done} of ${c.all} done`), btn("Watch", "main", "watch", () => open(r))); root.append(live); }
    const about = make("p", "crew-about"); about.append(make("b", "", f.name), f.about ? ` · ${f.about}` : ""); root.append(about);
    if (f.likely || f.range) { const l = make("p", "likely", costLine(f)); l.title = partTitle; root.append(l); }
    const legend = make("div", "crew-legend"); legend.append(make("span", "lg-a", "gives its work to"), make("span", "lg-b", "checks and can send it back"), make("span", "lg-s", "one for each part, side by side")); root.append(legend);
    const g = graph(f, { picked, pick: s => { void pick(s); } }); root.append(g); fit(); g.scrollLeft = gx;
    if (picked) { const s = f.steps.find(x => x.id === picked); if (s) { const p_ = side(f, s); if (!opened) { p_.classList.add("enter"); opened = true; requestAnimationFrame(() => { const n = g.querySelector<HTMLElement>(".cn.on"); if (n) { const a = n.getBoundingClientRect(), v = g.getBoundingClientRect(); if (a.right > v.right || a.left < v.left) g.scrollLeft += a.left - v.left - (v.width - a.width) / 2; } }); } root.append(p_); } }
    root.classList.toggle("has-side", !!picked && !!f.steps.find(x => x.id === picked));
    drawRuns(root);
  });
  page.scrollTop = sc;
}
/** the ready-made flows, and "Any video": plans made on the fly */
const ANY = "@any";
function tabs(root: HTMLElement) {
  const L = make("div", "levels crew-flows"); L.setAttribute("aria-label", "Crew"); const on = flowId === ANY ? ANY : (flowOf(flowId) ?? data!.flows[0])?.id;
  for (const [id, name] of [...data!.flows.map(x => [x.id, x.name]), [ANY, "Any video"]]) { const b = btn(name, id === on ? "on" : "", `flow:${id}`, () => { flowId = id; localStorage.setItem("crewFlow", id); picked = ""; paint(); }); b.setAttribute("aria-pressed", String(id === on)); if (id === ANY) { b.classList.add("any"); b.title = "Plans made for any video: parts, branches, who does each job and why"; } L.append(b); }
  root.append(L);
}
async function pick(s: Step) {
  const t = page?.querySelector<HTMLTextAreaElement>(".crew-side textarea"); if (t && t.dataset.was !== t.value && !await question("Your changes are not saved", "The new instructions for this agent are thrown away.", "Throw them away")) return;
  draft = null; if (picked !== s.id) opened = false; picked = picked === s.id ? "" : s.id; paint(); page?.querySelector<HTMLElement>(picked ? ".crew-side h2" : `[data-k="step:${CSS.escape(s.id)}"]`)?.focus();
}
function side(f: Flow, s: Step) {
  const box = make("aside", "crew-side"), ag = agentOf(s.agent), nm = stepName(s), name = (id: string) => { const x = f.steps.find(y => y.id === id); return x ? stepName(x).main : id; }; box.setAttribute("aria-label", nm.main);
  const shut = btn("×", "quiet x", "shut", () => { void pick(s); }); shut.setAttribute("aria-label", "Close"); shut.title = "Close (Esc)";
  const h = make("h2", "", nm.main); h.tabIndex = -1; const top = make("div", "cs-top"); top.append(h, shut); box.append(top); if (nm.sub) box.append(make("div", "cs-sub", `Step: ${s.title}${s.each ? ", one for each part" : ""}`));
  const chips = make("div", "cs-chips"); chips.append(tag(ag?.model, s.code)); if (ag) { chips.append(make("small", "pill", ag.looks ? "Looks at pictures" : "Reads only text"), make("small", "pill", ag.writes ? "Changes the video" : "Does not change the video")); if (ag.own) chips.append(make("small", "pill mine", "Made by you")); else if (ag.changed) chips.append(make("small", "pill mine", "Changed by you")); } box.append(chips);
  box.append(make("p", "cs-about", s.about || ag?.about || (s.code ? "Done by the app itself. It costs nothing." : "")));
  const rel = make("dl", "cs-rel"), dd = (t: string, v: string) => rel.append(make("dt", "", t), make("dd", "", v)), gives = f.steps.filter(x => x.needs.includes(s.id)).map(x => stepName(x).main);
  dd("Needs", s.needs.length ? s.needs.map(name).join(", ") : "Nothing: it starts first"); dd("Gives its work to", gives.length ? gives.join(", ") : "Nobody: it is the end");
  if (s.each) dd("How many", "One for each part of the story, side by side"); if (s.back_to) dd("Sends back", `To ${name(s.back_to)} when something is wrong, at most ${times(s.rounds)}`);
  if (ag?.last) dd("Last time", `${long(ag.last.seconds)}, ${part({ worth: ag.last.worth, percent: null })}`);
  const mine = ag ? [...(data?.runs ?? [])].filter(r => r.flow === "task" && r.title === ag.title).sort((a, b) => b.started - a.started)[0] : undefined;
  if (mine) { const st = stateNow(mine), b = btn(`${day(mine.started)} on ${videoName(mine)}: ${st !== mine.state ? "cut off" : RUN[st].toLowerCase()}${mine.worth ? `, ${money(mine.worth)}` : ""}`, "quiet link", "lastalone", async () => { const a = await post("crew", { do: "run", id: mine.id }); if (a?.run) open(a.run); }); b.title = "Open what it did"; rel.append(make("dt", "", "Alone"), (d => (d.append(b), d))(make("dd"))); }
  box.append(rel);
  if (ag && !s.code) {
    const v = hooks.video(), vn = v ? titles.get(v) ?? v.split("/").pop()!.replaceAll("_", " ") : "", tr = btn("Try it on the open video", "", "try", async () => {
      if (!hooks.video()) { note("Open a video first: then this agent can do its job on it."); return; }
      const a = await post("crew", { do: "start", agent: ag.id, task: "Do your job on the whole video and say what you found." }); if (a?.run) { live(a.run); open(a.run); }
    }); tr.title = v ? `${ag.title} does its job on "${vn}" and says what it found. It costs about what "Last time" says` : "Open a video first"; const r = make("div", "row left cs-try"); r.append(tr, make("small", "", v ? `On "${vn}"` : "No video is open")); box.append(r);
  }
  if (may(f, s)) {
    const sw = btn("", "switch", "off", async () => { const off = !s.off; s.off = off; paint(); if (await post("crew", { do: "step", flow: f.id, step: s.id, off }) === null) s.off = !off; await again(); });
    sw.setAttribute("role", "switch"); sw.setAttribute("aria-checked", String(!s.off)); sw.setAttribute("aria-label", "Use this step");
    const r = make("div", "cs-row"), w = make("div", "words"); w.append(make("b", "", "Use this step"), make("small", "", s.off ? "Left out: the crew is quicker and cheaper, but nobody checks this." : "You can leave it out to save usage.")); r.append(w, sw); box.append(r);
  }
  if (ag && !s.code) {
    const set = async (k: string, v: string) => { (ag as any)[k] = v; ag.changed = true; paint(); await post("crew", { do: "set", agent: ag.id, [k]: v }); await again(); };
    box.append(make("div", "caption", "Which Claude"));
    const models = make("div", "cs-models"); models.setAttribute("role", "radiogroup"); models.setAttribute("aria-label", "Which Claude");
    for (const m of ["haiku", "sonnet", "opus", "fable"] as Model[]) { const b = btn("", `cs-model m-${m}`, `model:${m}`, () => void set("model", m)); b.setAttribute("role", "radio"); b.setAttribute("aria-checked", String(ag.model === m)); b.setAttribute("aria-label", `${MODEL[m]}: ${MODEL_ABOUT[m]}`); b.title = effect({ ...ag, model: m }, !!s.each && !s.back_to && ag.writes); b.append(make("b", "", MODEL[m]), make("small", "", MODEL_ABOUT[m])); models.append(b); }
    const fx = make("p", "cs-effect", effect(ag, !!s.each && !s.back_to && ag.writes)); fx.setAttribute("aria-live", "polite");
    box.append(models, fx, make("div", "caption", "How long it thinks"));
    const ef = make("div", "levels"); for (const [k, t] of [["low", "Short"], ["medium", "Medium"], ["high", "Long"]]) { const b = btn(t, ag.effort === k ? "on" : "", `effort:${k}`, () => void set("effort", k)); b.setAttribute("aria-pressed", String(ag.effort === k)); ef.append(b); } box.append(ef);
    const t = document.createElement("textarea"), row = make("div", "row"), save = btn("Save", "main", "save", async () => { if (await post("crew", { do: "set", agent: ag.id, prompt: t.value }) !== null) { ag.prompt = t.value; t.dataset.was = t.value; draft = null; save.disabled = true; note("Saved. The next run uses the new instructions."); await again(); } }) as HTMLButtonElement;
    t.value = t.dataset.was = ag.prompt; if (draft?.agent === ag.id) t.value = draft.text; t.spellcheck = true; t.dataset.k = "prompt"; t.setAttribute("aria-label", `Instructions for ${ag.title}`); t.rows = 12; save.disabled = t.value === t.dataset.was; t.oninput = () => { save.disabled = t.value === t.dataset.was; draft = save.disabled ? null : { agent: ag.id, text: t.value }; };
    t.onkeydown = e => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") { e.preventDefault(); if (!save.disabled) save.click(); } };
    const orig = btn("Back to the original", "quiet", "reset", async () => { if (!await question(`Back to the original ${ag.title}?`, "Your own model choice and instructions for this agent are thrown away.", "Back to the original")) return; draft = null; await post("crew", { do: "reset", agent: ag.id }); await again(); page?.querySelector<HTMLElement>(".crew-side h2")?.focus(); note(`${ag.title} is as it came with the app again.`); });
    orig.hidden = !ag.changed; orig.title = "Its model, thinking time and instructions as they came with the app"; row.append(orig, save); box.append(make("div", "caption", "Its instructions"), t, row);
  }
  box.onkeydown = e => { if (e.key === "Escape" && !document.querySelector("dialog[open]")) { e.preventDefault(); void pick(s); } };
  return box;
}
async function again() { try { await load(true); } catch { /* keeps what it has */ } if (shown()) paint(); }
function drawRuns(root: HTMLElement) {
  const sec = make("section", "crew-runs"); sec.append(make("h2", "", "Runs"));
  const L = [...(data?.runs ?? [])].sort((a, b) => b.started - a.started);
  if (!L.length) sec.append(make("div", "nothing", "No runs yet. Ask Claude in a video's chat, for example: \"Let the crew make this video\". Every run shows up here with its time and cost."));
  for (const r of L) sec.append(runRow(r));
  root.append(sec);
}
function runRow(r: Past) {
  {
    const b = btn("", `run-row r-${r.state}`, `run:${r.id}`, async () => { const a = await post("crew", { do: "run", id: r.id }); if (a?.run) open(a.run); });
    const st = stateNow(r), w = make("span", "words"); w.append(make("b", "", videoName(r)), make("small", "", `${r.flow === "plan" ? "Any video: a plan made for it" : flowOf(r.flow)?.name ?? (r.title ? `${cut(r.title, 70)} alone` : "One agent alone")} · ${day(r.started)}`));
    const c = make("span", "num", part(r)); c.title = partTitle;
    b.className = `run-row r-${st}`; b.append(make("span", `dot s-${st === "run" ? "run" : st === "done" ? "done" : st === "failed" ? "failed" : "stopped"}`), w, make("span", "state", st !== r.state ? "Cut off" : RUN[st] ?? st), make("span", "num", st === "run" ? took(r.started, null) : r.ended ? took(r.started, r.ended) : ""), c);
    b.title = st !== r.state ? "The app was closed while this crew worked. Open it to see how far it came" : "Open this run"; return b;
  }
}

// ---------- a run, live ----------
export function live(r: Run) {
  const ended = r.state !== "run" && (latest?.id === r.id ? latest.state === "run" : data?.runs.find(x => x.id === r.id)?.state === "run");
  latest = r; if (data) { data.run = r; const i = data.runs.findIndex(x => x.id === r.id), p: Past = { id: r.id, flow: r.flow, video: r.video, title: r.title, state: r.state, started: r.started, ended: r.ended, worth: r.worth, percent: r.percent }; if (i >= 0) data.runs[i] = p; else data.runs.push(p); }
  for (const c of cards.get(r.id) ?? []) { if (c.isConnected) fillCard(c, r); else cards.get(r.id)!.delete(c); }
  if (big && big.run.id === r.id) { big.run = r; fillBig(); }
  else if (big && r.state === "run" && big.run.state !== "run" && r.started >= big.run.started) { big.run = r; big.job = lone(r) ? r.jobs[0]?.id ?? "" : ""; big.sideKey = ""; fillBig(); }      // "Do it again" starts a new run: the view follows it
  if (ended) void again();      // the agents' "last time" and the crews' costs are new
  if (shown()) { const n = page!.querySelector(".crew-now span"), c = count(r), row = page!.querySelector<HTMLElement>(`[data-k="${CSS.escape(`run:${r.id}`)}"]`); if (row) keep(page!, () => row.replaceWith(runRow(data!.runs.find(x => x.id === r.id)!))); if (n && r.state === "run") n.textContent = `The crew is at work on "${r.title || r.video}": ${c.done} of ${c.all} done`; else if (!!n !== (r.state === "run") && !page!.querySelector(".crew-side textarea:focus")) paint(); }
}
/** a run read from its file that still says "at work", while this app does not run it: it was cut off */
function settle(r: Run): Run { return stateNow(r) === r.state ? r : { ...r, state: "stopped", jobs: r.jobs.map(j => j.state === "run" || j.state === "wait" ? { ...j, state: "stopped", now: "" } : j) }; }
// the clocks of a run at work go on between its news
setInterval(() => { const r = latest; if (!r || r.state !== "run" || document.hidden) return; for (const c of cards.get(r.id) ?? []) if (c.isConnected) fillCard(c, r); if (big && big.run.id === r.id) fillBig(); }, 1000);
/** a small card for the chat: one row per step, one mark per job */
export function card(r: Run): HTMLElement {
  r = settle(r);   const c = make("div", "ccard"); c.setAttribute("role", "group"); c.setAttribute("aria-label", "The crew at work"); (cards.get(r.id) ?? cards.set(r.id, new Set()).get(r.id)!).add(c);
  c.onclick = e => { if (!(e.target as HTMLElement).closest("button")) open(c.dataset.run ? (latest?.id === c.dataset.run ? latest : r) : r); };
  fillCard(c, r); if (!data) void load().then(() => { if (c.isConnected) fillCard(c, settle(latest?.id === r.id ? latest : r)); }).catch(() => {}); return c;
}
function fillCard(c: HTMLElement, r: Run) {
  c.dataset.run = r.id; const n = count(r), f = flowOf(r.flow), run = r.state === "run", mine = r.flow === "apply_notes";
  keep(c, () => {
    c.replaceChildren(); c.className = `ccard r-${r.state}`;
    const one = lone(r), j0 = r.jobs[0], head = make("div", "cc-head"), t = make("span", "words");
    t.append(make("b", "", one ? runName(r) : mine ? "Your notes" : `Crew: ${runName(r)}`), make("small", "", one ? (run ? `Working · ${took(r.started, null)}` : `${RUN[r.state]} in ${took(r.started, r.ended)}`) : run ? `${n.done} of ${n.all} done · ${took(r.started, null)}` : `${RUN[r.state]} · ${n.done} of ${n.all} done in ${took(r.started, r.ended)}`));
    const pc = make("span", "cost", part(r, true)); pc.title = `${part(r)}. ${partTitle}`; head.append(make("span", `dot s-${run ? "run" : r.state === "done" ? "done" : r.state === "failed" ? "failed" : "stopped"}`), t, pc);
    if (run) { const s = btn("Stop", "", "stop", () => void stopAll(r)); s.title = one ? "Stop it. What it did so far stays" : "Stop the whole crew. What is done stays"; head.append(s); } c.append(head);
    if (one) { const task = taskOf(r); if (task) { const k = make("div", "cc-task", cut(task, 160)); k.title = task; c.append(k); } }
    if (one && j0 && !run) {
      const L = issuesOf(j0), left = L.filter(i => !i.fixed);
      if (L.length) {
        c.append(make("div", "cc-said warn", left.length < L.length ? `${problems(L.length)}, ${L.length - left.length} fixed` : problems(L.length))); const ul = make("ul", "cl-issues cc-issues");
        L.slice(0, 3).forEach((i, k) => ul.append(issueLine(r, i, `cat:${k}`, false))); c.append(ul); if (L.length > 3) c.append(make("small", "cc-more", `and ${L.length - 3} more`));
      } else if (j0.state === "done" && checks(j0.agent)) c.append(make("div", "cc-said ok", "Found no problems"));
      else { const said = jsonish(j0.report) ? "" : j0.report.split("\n").map(l => l.replace(/[*#`]/g, "").trim()).find(Boolean) ?? ""; if (said) c.append(make("div", `cc-said${j0.state === "failed" ? " bad" : ""}`, said)); }
    }
    if (!one) { const bar = make("i", "cc-bar"), b = make("b"); b.style.width = `${n.all ? (100 * n.done) / n.all : 0}%`; bar.append(b); c.append(bar); }
    const lanes = make("div", "cc-lanes"); lanes.setAttribute("aria-hidden", "true");
    for (const s of stepsOf(r)) { const L = jobsOf(r, s.id); if (!L.length && !s.off) continue; const st = stateOf(L, s.off), l = make("div", `cc-lane s-${st}`), nm = mine ? { main: s.title, sub: "" } : stepName(s); l.append(make("span", "", nm.main)); const m = make("span", "marks"); for (const j of L) m.append(make("i", `s-${j.state}${j.round > 1 ? " again" : ""}`)); if (st === "skipped") m.append(make("small", "", "left out")); l.append(m); lanes.append(l); }
    if (!one) c.append(isPlan(r) ? planLanes(r) : lanes);
    const L = make("div", "cc-who"); for (const j of n.run.slice(0, 3)) { const w = make("div", "cc-job"), jn = jobName(j); w.append(tag(j.model, !j.model), make("b", "", one ? "Now" : isPlan(r) ? both(jn) : jn.main), make("span", "", j.now || (!one && jn.sub) || "Working")); L.append(w); }
    if (n.run.length > 3) L.append(make("small", "", `and ${n.run.length - 3} more at work`)); if (L.childElementCount) c.append(L);
    if (mine && !run) notesDone(c, r);
    const bad = r.jobs.filter(j => j.state === "failed"), open_ = one || (mine && !run) ? 0 : r.jobs.reduce((k, j) => k + j.issues.filter(i => !i.fixed).length, 0);
    if ((bad.length && !one) || open_) c.append(make("div", `cc-bad${bad.length ? "" : " soft"}`, [bad.length ? `${[...new Set(bad.map(j => jobName(j).main))].join(", ")} went wrong` : "", open_ ? `${open_} ${open_ === 1 ? "problem" : "problems"} ${run ? "found so far" : "left open: see what each one did"}` : ""].filter(Boolean).join(". ")));
    const more = btn(run ? (one ? "Watch it" : "Watch the crew") : one ? "See what it did" : "See what each one did", "quiet more", "open", () => open(latest?.id === r.id ? latest : r)); c.append(more);
    c.setAttribute("aria-label", `The crew: ${RUN[r.state]}, ${n.done} of ${n.all} done`);
  });
}
/** the owner's notes, done: one line for what each fixer changed, then what the checker still found */
function notesDone(c: HTMLElement, r: Run) {
  const fixes = jobsOf(r, "fix").filter(j => j.state !== "wait" && j.state !== "skipped"), ul = make("ul", "cc-notes");
  for (const j of fixes) {
    const first = jsonish(j.report) ? "" : j.report.split("\n").map(l => l.replace(/[*#`]/g, "").replace(/^\s*(?:[-•]|\d+[.)])\s*/, "").trim()).filter(Boolean).join(" · "), li = make("li", j.state === "failed" ? "bad" : "");
    li.append(make("b", "", j.title.replace(/^[^:]*:\s*/, "")), make("span", "", first || STATE[j.state])); if (j.report) li.title = j.report; ul.append(li);
  }
  if (fixes.length) c.append(ul);
  const last = new Map<string, Job>(); for (const j of jobsOf(r, "check")) { const k = String(j.part ?? j.title), o = last.get(k); if (!o || j.round >= o.round) last.set(k, j); }
  const checks = [...last.values()], left = checks.flatMap(j => issuesOf(j).filter(i => !i.fixed));
  if (left.length) { c.append(make("div", "cc-said warn", `The checker still found ${left.length === 1 ? "one thing" : `${left.length} things`}`)); const L = make("ul", "cl-issues cc-issues"); left.slice(0, 3).forEach((i, k) => L.append(issueLine(r, i, `left:${k}`, false))); c.append(L); if (left.length > 3) c.append(make("small", "cc-more", `and ${left.length - 3} more`)); }
  else if (checks.length && checks.every(j => j.state === "done")) c.append(make("div", "cc-said ok", "The checker found every note done"));
}
async function stopAll(r: Run) { if (await question(lone(r) ? `Stop ${runName(r)}?` : "Stop the whole crew?", lone(r) ? "It stops now. What it changed so far stays (you can undo it)." : "Every agent stops now. What is done so far stays.", lone(r) ? "Stop it" : "Stop the crew")) await post("crew", { do: "stop" }); }

// the big view over the editor
let big: { box: HTMLDialogElement; run: Run; job: string; sideKey: string; count: string; free: number } | null = null;
/** the big live view. Without a run: the newest one */
export function open(r?: Run) {
  const go = (x: Run | null) => {
    if (x) x = settle(x);
    if (!x) { note("The crew has not run yet."); return; }
    const first = lone(x) ? x.jobs[0]?.id ?? "" : "";      // one agent alone: what it did is the whole story
    if (big) { big.run = x; big.job = first; fillBig(); return; }
    const d = document.createElement("dialog"); d.className = "clive"; d.setAttribute("aria-label", "The crew at work"); document.body.append(d);
    big = { box: d, run: x, job: first, sideKey: "", count: "", free: 0 }; d.onclose = () => { d.remove(); big = null; }; d.oncancel = e => { if (big?.job && !lone(big.run)) { e.preventDefault(); big.job = ""; fillBig(); big.box.querySelector<HTMLElement>(".cl-side")?.focus(); } };
    d.onclick = e => { if (e.target === d) d.close(); }; d.onkeydown = e => { if (e.key === "Escape" && big?.job && !lone(big.run)) { e.preventDefault(); e.stopPropagation(); const k = big.job; big.job = ""; fillBig(); (d.querySelector<HTMLElement>(`[data-k="${CSS.escape(`pick:${k}`)}"]`) ?? d.querySelector<HTMLElement>(".cl-side"))?.focus(); } };
    fillBig(); d.showModal(); d.querySelector<HTMLElement>(".cl-x")?.focus();
  };
  if (r) { if (!data) void load().then(() => big && fillBig()).catch(() => {}); go(r); return; }
  if (latest) { go(latest); return; } void load().then(() => go(data?.run ?? null)).catch(() => note("The crew could not be read."));
}
let shownJob = "";
function fillBig() {
  if (!big) return; const { box, run: r } = big, n = count(r), f = flowOf(r.flow) ?? { id: r.flow, name: "Crew", about: "", steps: stepsOf(r) }, running = r.state === "run";
  box.classList.toggle("alone", lone(r));      // one agent alone: what it did is the whole story, no graph
  let head = box.querySelector<HTMLElement>(".cl-head"), body = box.querySelector<HTMLElement>(".cl-body");
  if (!head || !body) { head = make("div", "cl-head"); body = make("div", "cl-body"); const g = make("div", "cl-graph"), s = make("section", "cl-side"); g.onwheel = g.onpointerdown = () => { if (big) big.free = now() + 10; }; s.tabIndex = -1; s.setAttribute("aria-label", "Details"); body.append(g, s); const say = make("div", "cl-say sr"); say.setAttribute("aria-live", "polite"); box.append(head, body, say); }
  keep(head, () => {
    head!.replaceChildren(); const t = make("div", "words"); t.append(make("h2", "", videoName(r)), make("small", "", `${lone(r) ? `${runName(r)} alone` : runName(r)} · ${RUN[r.state]} · ${running ? `${took(r.started, null)} so far` : took(r.started, r.ended)}`));
    const facts = make("div", "cl-facts"), iss = lone(r) && r.jobs[0] ? issuesOf(r.jobs[0]).length : 0; facts.append(make("span", "", lone(r) ? (running ? "Working" : iss ? problems(iss) : "") : `${n.done} of ${n.all} done`)); if (n.bad) facts.append(make("span", "bad", `${n.bad} went wrong`)); { const pc = make("span", "cost", part(r)); pc.title = partTitle; facts.append(pc); }
    const bar = make("i", "cc-bar"), b = make("b"); b.style.width = `${n.all ? (100 * n.done) / n.all : 0}%`; bar.append(b);
    head!.append(make("span", `dot s-${running ? "run" : r.state === "done" ? "done" : r.state === "failed" ? "failed" : "stopped"}`), t, facts);
    if (running) head!.append(btn(lone(r) ? "Stop it" : "Stop the crew", "", "stopall", () => void stopAll(r)));
    const x = btn("×", "quiet cl-x", "close", () => big?.box.close()); x.setAttribute("aria-label", "Close"); x.title = "Close (Esc)"; head!.append(x, bar);
  });
  const say = box.querySelector<HTMLElement>(".cl-say")!, words = `${n.done} of ${n.all} done${n.bad ? `, ${n.bad} went wrong` : ""}. ${RUN[r.state]}.`; if (big.count !== words) { big.count = words; say.textContent = words; }
  const gbox = body.querySelector<HTMLElement>(".cl-graph")!, sx = gbox.scrollLeft, sy = gbox.scrollTop;
  const pickJ = (j?: Job) => { if (!big) return; big.job = j?.id ?? ""; fillBig(); if (j) box.querySelector<HTMLElement>(".cl-side")?.focus({ preventScroll: true }); };
  keep(gbox, () => gbox.replaceChildren(isPlan(r) ? planGraph(r, big!.job, pickJ) : graph(f, { run: r, picked: big!.job, pick: (_s, j) => pickJ(j) })));
  fit(); gbox.scrollLeft = sx; gbox.scrollTop = sy;
  const at = gbox.querySelector<HTMLElement>(big.job ? ".cn.on" : ".cn.s-run"); if (at && (big.job ? big.job !== shownJob : now() > big.free)) { const a = at.getBoundingClientRect(), v = gbox.getBoundingClientRect(); if (a.left < v.left || a.right > v.right) gbox.scrollLeft += a.left - v.left - (v.width - a.width) / 2; if (isPlan(r) && (a.top < v.top || a.bottom > v.bottom)) gbox.scrollTop += a.top - v.top - (v.height - a.height) / 2; }
  shownJob = big.job; const side = body.querySelector<HTMLElement>(".cl-side")!, job = r.jobs.find(j => j.id === big!.job), key = JSON.stringify(job ?? [r.state, r.report, r.jobs.map(j => [j.id, j.state, j.now, j.issues.length])]) + (job ? Math.floor(now()) : "");
  if (key === big.sideKey) return; big.sideKey = key; const sc = side.scrollTop, lists = [...side.querySelectorAll<HTMLElement>("[data-scroll]")].map(e => [e.dataset.scroll!, e.scrollTop] as const);
  keep(side, () => { side.replaceChildren(); if (job && job.kind) planJobView(side, r, job); else if (job) jobView(side, r, job); else overview(side, r); });
  side.scrollTop = sc; for (const [k, t] of lists) { const e = side.querySelector<HTMLElement>(`[data-scroll="${k}"]`); if (e) e.scrollTop = t; }
}
function overview(to: HTMLElement, r: Run) {
  const n = count(r), pickJob = (j: Job) => btn("", `cl-line s-${j.state}`, `pick:${j.id}`, () => { if (!big) return; big.job = j.id; fillBig(); to.focus({ preventScroll: true }); });
  const line = (j: Job, text: string) => { const b = pickJob(j), jn = jobName(j); b.append(make("span", `dot s-${j.state}`), tag(j.model, !j.model)); const w = make("span", "words"), h = make("b", "", jn.main); if (jn.sub) h.append(make("small", "cn-sub", jn.sub)); w.append(h, make("small", "", text)); b.append(w); return b; };
  if (r.state === "stopped" || r.state === "failed") {
    if (r.state === "stopped") to.append(make("p", "cl-nowline stopped", "The crew was stopped. What it did so far stays in the video."));
    const L = make("ul", "cl-done"); for (const s of stepsOf(r)) { const J = jobsOf(r, s.id).filter(j => j.state !== "skipped"); if (!J.length) continue; const d = J.filter(j => j.state === "done").length, li = make("li", d === J.length ? "all" : d ? "some" : "none"); li.append(make("b", "", stepName(s).main), ` ${J.length === 1 ? (d ? "done" : "not done") : `${d} of ${J.length} done`}`); L.append(li); }
    if (L.childElementCount) to.append(make("h3", "", "What was done"), L);
    const here = hooks.video() === r.video && latest?.id === r.id, go = btn("Start it again from here", "main", "goon", async () => { const a = await post("crew", { do: "again" }); if (a) { if (a.run) live(a.run); note("The crew goes on. It makes only what is still missing."); } }) as HTMLButtonElement;
    go.disabled = !here || !flowOf(r.flow); go.title = !flowOf(r.flow) ? "This crew is not there any more" : here ? "The same crew goes on: what is done stays, only the missing parts are made" : "Only the newest run of the open video can go on"; const row = make("div", "row left"); row.append(go); if (!here) row.append(make("small", "quiet-p", hooks.video() === r.video ? "Ask Claude in the chat to let the crew go on" : "Open this video first")); to.append(row);
  }
  if (r.state !== "run" && r.report) { const d = make("div", "report"); write(d, r.report); to.append(make("h3", "", r.state === "done" ? "What the reviewer says" : "Why it stopped"), d); }
  if (n.run.length) { to.append(make("h3", "", "Working now")); for (const j of n.run) to.append(line(j, j.now || "Working")); }
  const bad = r.jobs.filter(j => j.state === "failed" || j.issues.some(i => !i.fixed));
  to.append(make("h3", "", "Problems")); if (!bad.length) to.append(make("p", "quiet-p", r.state === "run" ? "None so far." : "None."));
  for (const j of bad) to.append(line(j, j.state === "failed" ? (j.steps.filter(s => s.bad).at(-1)?.text ?? "It did not work") : (n => `${n === 1 ? "1 problem" : `${n} problems`} not fixed, like: ${cut(j.issues.find(i => !i.fixed)!.text.split(/\s*->\s*/)[0], 120)}`)(j.issues.filter(i => !i.fixed).length)));
  if (r.state === "run" && !n.run.length && !bad.length) to.append(make("p", "quiet-p", "Starting..."));
  if (isPlan(r)) planTotals(to, r);
  to.append(make("p", "quiet-p hint", isPlan(r) ? "Click a job, or a model under it (who wrote its brief), to see what it did and why." : "Click a step or one of its marks to see what that agent did."));
}
function jobView(to: HTMLElement, r: Run, j: Job) {
  const top = make("div", "cs-top"), backb = btn("All of the crew", "quiet back", "back", () => { if (big) { big.job = ""; fillBig(); to.focus({ preventScroll: true }); } });
  const jn = jobName(j), h = make("h3", "", jn.main); if (!lone(r)) top.append(backb); to.append(top, h); if (jn.sub) { const t = make("p", "cs-sub", jn.sub); if (j.task) t.title = j.task; to.append(t); }
  const chips = make("div", "cs-chips"); chips.append(make("small", `pill st s-${j.state}`, STATE[j.state]), tag(j.model, !j.model, j.state === "skipped")); const checker = !!flowOf(r.flow)?.steps.find(s => s.id === j.step)?.back_to; if (j.round > 1) chips.append(make("small", "pill warn", checker ? `Checked ${times(j.round)}: again after the fix` : `Try ${j.round}: sent back to be fixed`)); to.append(chips);
  if (j.state === "run" && j.now) to.append(make("p", "cl-nowline", j.now));
  const facts = make("dl", "cs-rel"), dd = (t: string, v: string) => { if (v) facts.append(make("dt", "", t), make("dd", "", v)); };
  dd("Time", j.started ? `${took(j.started, j.ended)}${j.state === "run" ? " so far" : ""}` : "Not started"); dd("Cost", j.model ? part({ worth: j.worth, percent: null }) : "nothing: the app did it"); dd("Steps", j.uses ? String(j.uses) : ""); to.append(facts);
  const row = make("div", "row left"); if ((j.state === "run" || j.state === "wait") && !lone(r)) row.append(btn("Stop this one", "", "stopone", () => void post("crew", { do: "stop", job: j.id })));
  if (r.state !== "run" || j.state === "failed" || j.state === "done" || j.state === "stopped") row.append(btn("Do it again", "", "again", () => void post("crew", { do: "again", job: j.id }).then(a => { if (a) note(`${jn.main} starts again.`); })));
  if (row.childElementCount) to.append(row);
  const L = issuesOf(j), plain = jsonish(j.report) ? "" : j.report.trim();
  if (L.length) { const ul = make("ul", "cl-issues"); L.forEach((i, k) => ul.append(issueLine(r, i, `at:${j.id}:${k}`, true, () => big?.box.close()))); to.append(make("h3", "", lone(r) ? problems(L.length) : "Problems it found"), ul); }
  else if (j.state === "done" && checks(j.agent)) to.append(make("p", "cl-ok", "Found no problems"));
  if (plain && !(L.length && /^\d+ (problems?|things?) (found|to correct)\.?$/i.test(plain))) { const d = make("div", "report"); write(d, plain); to.append(make("h3", "", j.state === "failed" ? "What went wrong" : j.state === "skipped" ? "Why it was left out" : "Its report"), d); }
  if (j.steps.length) { to.append(make("h3", "", "All its steps")); const o = make("ol", "did"); o.dataset.scroll = "steps"; for (const s of j.steps) o.append(make("li", s.says ? "says" : s.bad ? "wrong" : "", stepText(s))); to.append(o); }
  else if (j.state === "wait") to.append(make("p", "quiet-p", lone(r) ? "Starting..." : "It waits for the work it needs."));
}

// ---------- plans made on the fly: any video ----------
// A plan run has no flow: its graph is made from what each job waits for (needs), in rows by part of the video, in time order.
// Explainers (layers) are not boxes of their own: they sit on the card of the job they widen the brief for.
export const isPlan = (r: { flow: string; kind?: string }) => r.flow === "plan" || r.kind === "plan";
const LEVELS = ["L0", "L1", "L2", "L3"], TIERS = ["fable", "opus", "sonnet", "haiku"];
const LEVEL_WORDS: Record<string, string> = { L0: "two sentences only", L1: "the editing functions", L2: "the functions and a recipe for each effect", L3: "functions, recipes, exact numbers and a fixed way of working" };
const lvl = (l?: string | null) => l && LEVELS.includes(l) ? `level ${l.slice(1)}` : "";
const BRANCH: Record<string, string> = { text: "Words only", footage: "Footage", mix: "Footage + pictures", title: "Title card", whole: "One does it all", game: "Among Us" };
/** what each kind of job does, in the owner's words */
const DOES: Record<string, string> = {
  layout: "Lays out the timing: a marker for every beat, an empty placeholder for every part, the text styles and the media. Done by the app, no AI, free.",
  text_anim: "Builds the words and shapes of its part on a plain background.",
  shape_anim: "Animates pictures and shapes over the footage of its part.",
  footage: "Lays the footage shots of its part.",
  text_over: "Puts the words of its part over the footage that is already there.",
  transition: "Makes the transition at the cut between two parts. It waits until both sides are built.",
  sound: "Places the sound effects of the whole video, once every picture is done.",
  title: "Builds the title card at the start of the video.",
  whole: "Builds the whole video alone: every part, the transitions and the sounds.",
  check: "Looks at pictures of its part and compares them with the brief. What is wrong goes back to the job that made it, once.",
  review: "Looks at the whole finished video once, like a viewer. What is clearly wrong goes back to the jobs that made it.",
  explain: "Widens a short brief into exact instructions for a cheaper model: places, sizes, times. It writes text only, it does not touch the video.",
};
const kindOf = (k?: string) => data?.kinds.kinds[k ?? ""];
const kindTitle = (k?: string) => kindOf(k)?.title ?? (k ? k.replaceAll("_", " ") : "Job");
const M = (m?: string | null) => MODEL[m ?? ""] ?? (m || "");
const cents = (w: number) => w <= 0 ? "free" : w < 0.01 ? `$${w.toFixed(3)}` : money(w);
const secs = (a: number, b: number) => `${+a.toFixed(1)}–${+b.toFixed(1)} s`;
const thousands = (n: number) => n.toLocaleString("en-GB");
const wordsIn = (t: string) => (t.match(/\S+/g) ?? []).length;
const partOf = (r: Run, n?: number | null) => r.parts?.find(p => p.n === n);
const layersOf = (r: Run, j: Job) => r.jobs.filter(x => x.kind === "explain" && x.for === j.id).sort((a, b) => a.id.localeCompare(b.id));
const jobById = (r: Run, id?: string | null) => r.jobs.find(x => x.id === id);
/** the run a job belongs to: the one in the big view, else the newest */
const runOfJob = (j: Job) => big?.run.jobs.includes(j) ? big.run : latest?.jobs.includes(j) ? latest : null;
function planName(j: Job): { main: string; sub: string } {
  const r = runOfJob(j), p = r ? partOf(r, j.part) : undefined;
  if (j.kind === "explain") { const t = r ? jobById(r, j.for) : undefined; const tn = t ? planName(t) : null; return { main: `Layer: ${M(j.model)} writes for ${M(j.writes_for)}`, sub: tn ? [tn.main, tn.sub].filter(Boolean).join(", ") : j.for ?? "" }; }
  if (j.kind === "transition" && j.between && r) { const [x, y] = j.between.map(n => partOf(r, n)); return { main: "Transition", sub: x && y ? `${x.title} → ${y.title}` : "" }; }
  return { main: kindTitle(j.kind), sub: p ? p.title : j.kind === "transition" ? j.id.split(".")[0].replace(">", " → ") : "" };
}

// who and why: the capability table, read as the planner reads it (engine/crew.py: plateau, pick)
function plateau(cells: Record<string, [number | null, number, number]>) {
  const L = LEVELS.filter(l => cells[l] && cells[l][0] != null).map(l => [l, cells[l][0]!] as const);
  for (let k = 0; k < L.length; k++) { const rest = L.slice(k + 1).map(x => x[1]); if (Math.max(...(rest.length ? rest : [L[k][1]])) - L[k][1] < 0.5) return L[k][0]; }
  return L.length ? L[L.length - 1][0] : null;
}
type Best = { model: string; level: string; score: number; cost: number; runs: number };
function bests(cells: Cells): Best[] { return Object.entries(cells).flatMap(([m, c]) => { const l = plateau(c); return l ? [{ model: m, level: l, score: c[l][0]!, cost: c[l][1], runs: c[l][2] }] : []; }); }
const NOISE = 0.6;
function choose(cells: Cells) { const B = bests(cells); if (!B.length) return null; const top = Math.max(...B.map(b => b.score)); return B.filter(b => b.score >= top - NOISE).sort((a, b) => a.cost - b.cost || TIERS.indexOf(b.model) - TIERS.indexOf(a.model))[0]; }
const rowName = (kind?: string) => { const c = data?.capability; if (!c || !kind) return ""; return kind in c.kinds ? kind : c.uses?.[kind] ?? ""; };
/** "Haiku is enough here: more instructions stopped helping at level 2" */
function whyText(j: Job, r?: Run): string {
  if (!j.model) return "The app does it by itself: no AI, nothing to pay.";
  if (j.kind === "check") return "Checking one part against its brief is simple work: Haiku, the cheapest, does it with its fixed instructions. This is fixed, not measured per video.";
  if (j.kind === "review") return "The last look at the whole video needs the best judge: Opus, once per video. It is the biggest fixed cost of a crew.";
  if (j.kind === "explain") { const t = r && jobById(r, j.for); return `The plan asked for layers: ${M(j.model)} widens the brief for ${M(j.writes_for)}${t ? `, who ${j.writes_for === t.model ? "does the job" : "widens it once more"}` : ""}. Measured on two test videos, a layer made the places more exact but did not raise the score clearly.`; }
  // the row the planner used then (its "why" starts with the row's name); the table may have grown since
  const then = (j.why ?? "").split(":")[0].trim(), name = then && data?.capability.kinds[then] ? then : rowName(j.kind), row = name ? data?.capability.kinds[name] : undefined;
  if (row?.fixed) return `Fixed for this kind of job: ${M(row.fixed.model)}.`;
  const cells = row?.cells; if (!cells) return `Not measured yet, so the safe choice: ${M(j.model)} with ${LEVEL_WORDS[j.level ?? ""] ?? "full instructions"}.`;
  const pk = choose(cells), mine = cells[j.model]?.[j.level ?? ""], B = bests(cells), out: string[] = [];
  const shared = name !== j.kind ? ` (measured on effects in general, shared by several kinds of job)` : "";
  const nowName = rowName(j.kind), nowRow = data?.capability.kinds[nowName]?.cells, nowPk = nowRow ? choose(nowRow) : null;
  if (pk && pk.model === j.model) {
    out.push(`${M(j.model)} is enough here: more instructions stopped helping at ${lvl(pk.level)} (${LEVEL_WORDS[pk.level]}). Score ${pk.score} of 10 for about ${cents(pk.cost)} a try${shared}.`);
    for (const b of B.filter(b => b.model !== pk.model).sort((a, b) => b.score - a.score)) out.push(`${M(b.model)} reaches ${b.score} at ${lvl(b.level)} for ${cents(b.cost)}${b.score - pk.score < NOISE ? (b.score > pk.score ? ": a little higher, but within the noise of the test" : ": not better") : ": better, but not enough to pay for it"}.`);
  } else {
    out.push(`The plan chose ${M(j.model)} for this job itself${pk ? `; the table would give it to ${M(pk.model)} at ${lvl(pk.level)}` : ""}${shared}.`);
    if (mine) out.push(`${M(j.model)} at ${lvl(j.level)} scored ${mine[0] ?? "?"} of 10 for about ${cents(mine[1])}.`);
  }
  if (nowPk && (nowName !== name || nowPk.model !== pk?.model) && nowPk.model !== j.model) out.push(`Since then this kind of job was measured on its own: today the planner would give it to ${M(nowPk.model)} at ${lvl(nowPk.level)} (score ${nowPk.score} for ${cents(nowPk.cost)}).`);
  if (j.round > 1) out.push(`It was sent back ${times(j.round - 1)} to correct its work.`);
  return out.join(" ");
}

// ---------- the graph of a plan ----------
const PW = 172, PH = 94, PGX = 30, PGY = 10, GUT = 146, LANE = 14;
type Row = { key: string; label: () => HTMLElement; jobs: Job[]; kind: string };
function planGraph(r: Run, picked: string, pick: (j?: Job) => void) {
  const nodes = r.jobs.filter(j => j.kind !== "explain"), ids = new Set(nodes.map(j => j.id)), needs = (j: Job) => (j.needs ?? []).filter(n => ids.has(n));
  const depth = new Map<string, number>(), at = (j: Job, seen = new Set<string>()): number => { if (depth.has(j.id)) return depth.get(j.id)!; if (seen.has(j.id)) return 0; seen.add(j.id); const d = Math.max(-1, ...needs(j).map(n => at(jobById(r, n)!, seen))) + 1; depth.set(j.id, d); return d; };
  nodes.forEach(j => at(j));
  const before = new Map<string, Set<string>>(), up = (id: string): Set<string> => { if (before.has(id)) return before.get(id)!; const s = new Set<string>(); before.set(id, s); for (const n of needs(jobById(r, id)!)) { s.add(n); for (const x of up(n)) s.add(x); } return s; };
  // rows: a part, then the cut after it (its transitions), then the whole video at the end
  const parts = [...(r.parts ?? [])].sort((a, b) => a.a - b.a), rows: Row[] = [];
  const rowOf = (j: Job) => j.kind === "layout" ? "" : j.between ? `c${j.between[0]}` : j.part != null ? `p${j.part}` : "end";
  for (const p of parts) {
    rows.push({ key: `p${p.n}`, kind: "part", jobs: [], label: () => { const d = make("div", "pl-label"), t = make("b", "", p.title); t.title = `${p.id}: ${p.title}`; d.append(t, make("small", "", secs(p.a, p.b))); const g = make("small", `btag b-${p.branch}`, BRANCH[p.branch] ?? p.branch); g.title = data?.kinds.branches[p.branch]?.about ?? ""; d.append(g); return d; } });
    const tj = nodes.find(j => j.between?.[0] === p.n);
    if (tj) { const q = parts.find(x => x.n === tj.between![1]); rows.push({ key: `c${p.n}`, kind: "cut", jobs: [], label: () => { const d = make("div", "pl-label cut"); d.append(make("b", "", `Cut at ${q ? +q.a.toFixed(1) : "?"} s`), make("small", "", `${p.title} → ${q?.title ?? ""}`)); return d; } }); }
  }
  if (nodes.some(j => rowOf(j) === "end")) rows.push({ key: "end", kind: "end", jobs: [], label: () => { const d = make("div", "pl-label"); d.append(make("b", "", "Whole video"), make("small", "", "after every part")); return d; } });
  for (const j of nodes) rows.find(x => x.key === rowOf(j))?.jobs.push(j);
  const cols = Math.max(1, ...nodes.map(j => depth.get(j.id)! + 1)), X = (c: number) => GUT + 14 + c * (PW + PGX), pos = new Map<string, { x: number; y: number }>();
  let y = 10; const bands: { y: number; h: number; row: Row }[] = [];
  for (const row of rows) {
    const byCol = new Map<number, Job[]>(); for (const j of row.jobs) { const c = depth.get(j.id)!; (byCol.get(c) ?? byCol.set(c, []).get(c)!).push(j); }
    const many = Math.max(1, ...[...byCol.values()].map(L => L.length)), h = many * PH + (many - 1) * PGY + LANE;
    for (const [c, L] of byCol) L.forEach((j, k) => pos.set(j.id, { x: X(c), y: y + LANE / 2 + ((many - L.length) * (PH + PGY)) / 2 + k * (PH + PGY) }));
    bands.push({ y, h, row }); y += h + 8;
  }
  const lay = nodes.find(j => j.kind === "layout"), partBands = bands.filter(b => b.row.kind !== "end");
  if (lay) { const a = partBands[0] ?? bands[0], b = partBands[partBands.length - 1] ?? bands[0]; pos.set(lay.id, { x: X(0), y: a && b ? Math.max(10, (a.y + b.y + b.h) / 2 - PH / 2) : 10 }); }
  const wide = X(cols) - PGX + 14, high = Math.max(y, PH + 30), gid = `pg${++graphs}`;
  const box = make("div", "cg-in pg"); box.style.width = `${wide}px`; box.style.height = `${high}px`;
  for (const b of bands) { const band = make("div", `pl-band ${b.row.kind}`); band.style.top = `${b.y}px`; band.style.height = `${b.h}px`; band.append(b.row.label()); box.append(band); }
  const NS = "http://www.w3.org/2000/svg", svg = document.createElementNS(NS, "svg"); svg.setAttribute("width", String(wide)); svg.setAttribute("height", String(high)); svg.setAttribute("aria-hidden", "true"); svg.classList.add("cg-lines"); svg.style.width = `${wide}px`; svg.style.height = `${high}px`;
  svg.innerHTML = `<defs>${["a", "l"].map(k => `<marker id="${gid}-${k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path class="head-${k}" d="M1 1 9 5 1 9z"/></marker>`).join("")}</defs>`;
  // the picked job's own arrows are drawn stronger
  const pj = jobById(r, picked), focus = pj ? (pj.kind === "explain" ? pj.for ?? "" : pj.id) : "";
  for (const j of nodes) {
    const N = needs(j), b = pos.get(j.id); if (!b) continue;
    for (const n of N) {
      if (N.some(m => m !== n && up(m).has(n))) continue;      // drawn once: what a need already waits for is not drawn again
      const a = pos.get(n); if (!a) continue; const s = jobById(r, n)!.state, x1 = a.x + PW + 2, y1 = a.y + PH / 2, x2 = b.x - 4, y2 = b.y + PH / 2, m = Math.max(x1 + 18, (x1 + x2) / 2);
      const e = document.createElementNS(NS, "path"); e.setAttribute("d", `M${x1} ${y1} C${m} ${y1} ${m} ${y2} ${x2} ${y2}`); e.setAttribute("class", `edge${s === "done" ? " lit" : r.state === "run" ? " later" : ""}${focus && (j.id === focus || n === focus) ? " near" : ""}`); e.setAttribute("marker-end", `url(#${gid}-${s === "done" ? "l" : "a"})`); svg.append(e);
    }
  }
  box.append(svg);
  for (const j of nodes) {
    const q = pos.get(j.id); if (!q) continue; const L = layersOf(r, j), node = make("div", `cn pn s-${j.state}`), nm = planName(j);
    node.style.left = `${q.x}px`; node.style.top = `${q.y}px`; node.style.width = `${PW}px`; node.style.height = `${PH}px`;
    node.classList.toggle("code", !j.model); node.classList.toggle("on", picked === j.id || L.some(x => x.id === picked)); node.classList.toggle("layered", L.length > 0);
    const main = make("button", "cn-main") as HTMLButtonElement; main.type = "button"; main.dataset.k = `pick:${j.id}`; main.dataset.x = String(q.x); main.dataset.y = String(q.y);
    const head = make("span", "cn-top"), b = make("b", "", nm.main); b.title = both(nm); head.append(b); main.append(head);
    const line = j.state === "run" ? j.now || "Working" : j.state === "done" && j.round > 1 ? `Done, after ${j.round - 1 === 1 ? "one correction" : `${j.round - 1} corrections`}` : r.state !== "run" && j.state === "wait" ? "Did not start" : STATE[j.state];
    const who = make("span", "cn-who"); who.append(tag(j.model, !j.model)); if (j.level && j.model) { const l = make("small", "lv", j.level); l.title = `Fixed instructions: ${lvl(j.level)}, ${LEVEL_WORDS[j.level] ?? ""}`; who.append(l); } who.append(make("span", `cn-now${j.state === "run" ? " live" : ""}`, line)); main.append(who);
    const open_ = j.issues.filter(i => !i.fixed).length, foot = make("span", "cn-foot"), all = j.worth + L.reduce((n, x) => n + x.worth, 0);
    foot.append(make("span", "", j.started ? took(j.started, j.ended) : ""), make("span", "cost", j.model ? (all ? cents(all) : "") : "free")); if (open_) foot.prepend(make("span", "bad", `${open_} open`)); main.append(foot);
    main.setAttribute("aria-label", `${both(nm)}. ${j.model ? `${M(j.model)}, instructions ${lvl(j.level)}` : "Done by the app"}. ${line}.${L.length ? ` Its brief is widened by ${L.map(x => M(x.model)).join(", then ")}.` : ""} Waits for ${needs(j).map(n => both(planName(jobById(r, n)!))).join(", ") || "nothing"}.`);
    main.onclick = () => pick(j); node.append(main);
    if (L.length) {
      const strip = make("span", "pn-layers"), pen = make("small", "", "✎"); pen.title = "Who wrote its brief, in order"; strip.append(pen);
      for (const x of L) { const k = btn("", `ly s-${x.state} m-${x.model}${picked === x.id ? " on" : ""}`, `pick:${x.id}`, () => pick(x)); k.append(make("i"), M(x.model)); k.title = `${M(x.model)} widens the brief for ${M(x.writes_for)}: ${STATE[x.state]}${x.worth ? `, ${cents(x.worth)}` : ""}. Open its text`; k.setAttribute("aria-label", k.title); strip.append(k, make("span", "ly-to", "›")); }
      strip.append(make("span", `ly-last m-${j.model}`, M(j.model))); node.append(strip);
    }
    box.append(node);
  }
  box.onkeydown = e => {
    const t = e.target as HTMLElement, dir = ({ ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] } as Record<string, number[]>)[e.key]; if (!dir || !t.closest(".pn")) return;
    const me = t.closest<HTMLElement>(".pn")!.querySelector<HTMLElement>(".cn-main")!, x = +me.dataset.x!, y_ = +me.dataset.y!, cost = (o: { dx: number; dy: number }) => dir[0] ? Math.abs(o.dx) + 3 * Math.abs(o.dy) : Math.abs(o.dy) + 3 * Math.abs(o.dx);
    const to = [...box.querySelectorAll<HTMLElement>(".pn .cn-main")].filter(b => b !== me).map(b => ({ b, dx: +b.dataset.x! - x, dy: +b.dataset.y! - y_ })).filter(o => dir[0] ? Math.sign(o.dx) === dir[0] : Math.sign(o.dy) === dir[1]).sort((a, b) => cost(a) - cost(b))[0];
    if (to) { e.preventDefault(); to.b.focus(); to.b.scrollIntoView({ block: "nearest", inline: "nearest" }); }
  };
  box.dataset.wide = String(wide); const g = make("div", "cg"); g.setAttribute("role", "group"); g.setAttribute("aria-label", "The plan: one row for each part of the video, in time order. Arrows: what each job waits for. Arrow keys move between the jobs"); g.append(box); return g;
}

/** the chat card: one row per part, one mark per job (its layers too) */
function planLanes(r: Run) {
  const lanes = make("div", "cc-lanes"); lanes.setAttribute("aria-hidden", "true");
  const owner = (j: Job) => j.kind === "explain" ? jobById(r, j.for) ?? j : j, rows: [string, Job[], string][] = [];
  for (const p of [...(r.parts ?? [])].sort((a, b) => a.a - b.a)) rows.push([`${p.title} · ${secs(p.a, p.b)}`, r.jobs.filter(j => { const o = owner(j); return o.part === p.n && !o.between; }), p.branch]);
  const cuts = r.jobs.filter(j => owner(j).between); if (cuts.length) rows.push(["Cuts", cuts, ""]);
  const end = r.jobs.filter(j => { const o = owner(j); return o.part == null && !o.between; }); if (end.length) rows.push(["Whole video", end, ""]);
  for (const [name, L, br] of rows) { const st = stateOf(L), l = make("div", `cc-lane s-${st}`), t = make("span", "", name); if (br) t.append(make("small", `btag b-${br}`, BRANCH[br] ?? br)); l.append(t); const m = make("span", "marks"); for (const j of L) m.append(make("i", `s-${j.state}${j.round > 1 ? " again" : ""}${j.kind === "explain" ? " ly" : ""}`)); l.append(m); lanes.append(l); }
  return lanes;
}

// ---------- one job of a plan ----------
function planJobView(to: HTMLElement, r: Run, j: Job) {
  const go = (x?: Job) => { if (!big || !x) return; big.job = x.id; fillBig(); to.focus({ preventScroll: true }); };
  const top = make("div", "cs-top"), backb = btn("The whole plan", "quiet back", "back", () => { if (big) { big.job = ""; fillBig(); to.focus({ preventScroll: true }); } });
  const nm = planName(j), h = make("h3", "", nm.main); top.append(backb); to.append(top, h); if (nm.sub) to.append(make("p", "cs-sub", nm.sub));
  const chips = make("div", "cs-chips"); chips.append(make("small", `pill st s-${j.state}`, STATE[j.state]), tag(j.model, !j.model)); if (j.level && j.model) { const l = make("small", "pill", `Instructions ${lvl(j.level)}`); l.title = LEVEL_WORDS[j.level] ?? ""; chips.append(l); } if (j.round > 1) chips.append(make("small", "pill warn", `Sent back ${times(j.round - 1)}`)); to.append(chips);
  if (j.state === "run" && j.now) to.append(make("p", "cl-nowline", j.now));
  const p = partOf(r, j.part), tgt = j.kind === "explain" ? jobById(r, j.for) : undefined;
  to.append(make("p", "cs-about", j.kind === "explain" && tgt ? `Widens the brief of "${both(planName(tgt))}" for ${M(j.writes_for)}${j.writes_for === tgt.model ? ", who does the job" : ", who widens it once more"}. It writes text only, it does not touch the video.` : DOES[j.kind ?? ""] ?? kindOf(j.kind)?.role ?? ""));
  const facts = make("dl", "cs-rel"), dd = (t: string, v: string | HTMLElement) => facts.append(make("dt", "", t), (d => (d.append(v), d))(make("dd")));
  if (p) dd("Part", `${p.title}, ${secs(p.a, p.b)} · ${BRANCH[p.branch] ?? p.branch}`);
  if (j.between) { const [x, y] = j.between.map(n => partOf(r, n)); if (x && y) dd("Cut", `${x.title} → ${y.title}, at ${+y.a.toFixed(1)} s`); }
  const links = (L: Job[], none: string) => { if (!L.length) return none; const s = make("span", "links"); for (const x of L) { const b = btn(both(planName(x)), `quiet link`, `go:${x.id}`, () => go(x)); b.prepend(make("i", `dot s-${x.state}`)); b.title = `${STATE[x.state]}. Open it`; s.append(b); } return s; };
  const gives = j.kind === "explain" ? r.jobs.filter(x => (x.needs ?? []).includes(j.id)) : r.jobs.filter(x => x.kind !== "explain" && (x.needs ?? []).includes(j.id));
  dd("Waits for", links((j.needs ?? []).map(n => jobById(r, n)).filter((x): x is Job => !!x), "Nothing: it starts first"));
  dd("Gives its work to", links(gives, "Nobody: it is the end"));
  dd("Time", j.started ? `${took(j.started, j.ended)}${j.state === "run" ? " so far" : ""}` : "Not started");
  dd("Cost", j.model ? `${cents(j.worth)}${j.use?.out ? ` · it wrote ${thousands(j.use.out)} tokens` : ""}` : "nothing: the app did it");
  to.append(facts);
  if (j.state === "run" || j.state === "wait") { const row = make("div", "row left"); row.append(btn("Stop this one", "", "stopone", () => void post("crew", { do: "stop", job: j.id }))); to.append(row); }
  if (j.model) {
    to.append(make("h3", "", "Who does it, and why"), make("p", `why m-${j.model}`, whyText(j, r)));
    const th = (j.why ?? "").split(":")[0].trim(), rn = th && data?.capability.kinds[th] ? th : rowName(j.kind); if (rn && !["check", "review", "explain"].includes(j.kind ?? "")) { const d = document.createElement("details"); d.className = "capd"; const s = document.createElement("summary"); s.textContent = "All the measurements for this kind of job"; d.append(s, capGrid(rn, j.model, j.level ?? "")); to.append(d); }
    instructions(to, r, j, tgt, go);
  }
  const I = issuesOf(j); if (I.length) { const ul = make("ul", "cl-issues"); I.forEach((i, k) => ul.append(issueLine(r, i, `at:${j.id}:${k}`, true, () => big?.box.close()))); to.append(make("h3", "", "Problems it found"), ul); }
  else if (j.state === "done" && (j.kind === "check" || j.kind === "review")) to.append(make("p", "cl-ok", "Found no problems"));
  const plain = jsonish(j.report) ? "" : j.report.trim();
  if (plain && j.kind !== "explain" && !(I.length && /^\d+ (problems?|things?) (found|to correct)\.?$/i.test(plain))) { const d = make("div", "report"); write(d, plain); to.append(make("h3", "", j.state === "failed" ? "What went wrong" : "Its report"), d); }
  if (j.steps.length && j.kind !== "explain") { to.append(make("h3", "", "All its steps")); const o = make("ol", "did"); o.dataset.scroll = "steps"; for (const s of j.steps) o.append(make("li", s.says ? "says" : s.bad ? "wrong" : "", stepText(s))); to.append(o); }
  else if (j.state === "wait") to.append(make("p", "quiet-p", "It waits for the work it needs."));
}
/** what a job was told: the fixed part (library, free) and what was written for this video (the brief, the layers) */
function instructions(to: HTMLElement, r: Run, j: Job, tgt: Job | undefined, go: (x?: Job) => void) {
  const by = M(r.by ?? "fable") || "The planner";
  if (j.kind === "explain") {
    to.append(make("h3", "", `What ${M(j.model)} wrote for ${M(j.writes_for)}`));
    if (j.report) { const d = make("div", "report layer-text"); write(d, j.report); to.append(d, make("p", "quiet-p", `${wordsIn(j.report)} words${j.use?.out ? ` · ${thousands(j.use.out)} tokens written` : ""} · ${cents(j.worth)}`)); }
    else to.append(make("p", "quiet-p", j.state === "run" ? "It is writing..." : "Not written yet."));
    if (tgt?.brief) to.append(make("h4", "", `The brief it widened (by ${by})`), make("blockquote", "brief", tgt.brief));
    if (j.fixed_chars) to.append(make("p", "quiet-p", `Its own fixed instructions: ${thousands(j.fixed_chars)} letters from the library (how to write for ${M(j.writes_for)}), free.`));
    return;
  }
  const L = layersOf(r, j), last = [...L].reverse().find(x => x.state === "done" && x.report), fixed_ = j.fixed_chars ?? 0, brief = (j.brief ?? "").length, wide = last?.report.length ?? 0, all = fixed_ + brief + wide;
  to.append(make("h3", "", "What it was told"));
  if (all) {
    const bar = make("div", "ibar"); bar.setAttribute("role", "img");
    for (const [n, cls, t] of [[fixed_, "fx", "Fixed: from the library, put together by code, free"], [brief, "br", `The brief, written by ${by}`], [wide, "wd", last ? `Widened by ${M(last.model)}` : ""]] as const) if (n) { const s = make("i", cls); s.style.flexGrow = String(n); s.title = `${t}: ${thousands(n)} letters`; bar.append(s); }
    bar.setAttribute("aria-label", `${Math.round((100 * fixed_) / all)}% fixed, ${Math.round((100 * (brief + wide)) / all)}% written for this video`); to.append(bar);
    const key = make("div", "ikey"); key.append(make("span", "fx", fixed_ ? `${Math.round((100 * fixed_) / all)}% fixed: ${LEVEL_WORDS[j.level ?? ""] ?? "the library"} (${thousands(fixed_)} letters, free)` : "Fixed part: counted when the job starts"), make("span", "br", `${wordsIn(j.brief ?? "")} words of brief by ${by}`)); if (last) key.append(make("span", "wd", `${wordsIn(last.report)} words widened by ${M(last.model)}`)); to.append(key);
  }
  to.append(make("h4", "", `The brief ${by} wrote`), make("blockquote", "brief", j.brief || "No brief: it follows the beats of its part."));
  if (L.length) {
    to.append(make("h4", "", L.length === 1 ? "The layer that widened it" : `The ${L.length} layers that widened it, in order`));
    L.forEach((x, k) => {
      const d = document.createElement("details"); d.className = "layer"; d.open = L.length === 1;
      const s = document.createElement("summary"), t = make("span", "words"); t.append(make("b", "", `${k + 1}. ${M(x.model)} wrote for ${M(x.writes_for)}`), make("small", "", `${STATE[x.state]}${x.report ? ` · ${wordsIn(x.report)} words` : ""}${x.use?.out ? ` · ${thousands(x.use.out)} tokens` : ""} · ${cents(x.worth)}`)); s.append(make("i", `dot s-${x.state}`), t); d.append(s);
      const body = make("div", "report layer-text"); if (x.report) write(body, x.report); else body.append(make("span", "quiet-p", x.state === "run" ? "It is writing..." : "Not written yet.")); d.append(body);
      d.append(btn("Open this layer", "quiet link", `go:${x.id}`, () => go(x))); to.append(d);
    });
    if (L.length > 1) to.append(make("p", "quiet-p", `${M(j.model)} gets only the last layer's text, with the brief and the fixed instructions.`));
  }
}

// ---------- totals of a plan run ----------
function planTotals(to: HTMLElement, r: Run) {
  const by = r.by ?? "fable", spent = r.jobs.reduce((n, j) => n + j.worth, 0);
  to.append(make("h3", "", "Cost by model"));
  const T = make("div", "tiers");
  for (const m of TIERS) {
    const L = r.jobs.filter(j => j.model === m), w = L.reduce((n, j) => n + j.worth, 0); if (!L.length && m !== by) continue;
    const row = make("div", `tier m-${m}`), name = make("span", "tn"); name.append(tag(m)); if (m === by) name.append(make("small", "", "flagship"));
    const bar = make("span", "tb"), b = make("i"); b.style.width = `${spent && w ? Math.max(1, (100 * w) / spent) : 0}%`; bar.append(b);
    name.append(make("small", "tj", L.length ? `${L.length} ${L.length === 1 ? "job" : "jobs"}` : "planned it")); row.append(name, bar, make("span", "tw", L.length ? cents(w) : "—")); T.append(row);
  }
  const free = r.jobs.filter(j => !j.model).length; if (free) { const row = make("div", "tier"), nm = make("span", "tn"); nm.append(tag(null, true)); nm.append(make("small", "tj", `${free} ${free === 1 ? "job" : "jobs"}`)); row.append(nm, make("span", "tb"), make("span", "tw", "free")); T.append(row); }
  to.append(T);
  const briefs = r.jobs.filter(j => j.kind !== "explain" && j.brief).map(j => j.brief!), letters = briefs.reduce((n, b) => n + b.length, 0), own = r.jobs.filter(j => j.kind === "explain" && j.model === by), out = own.reduce((n, j) => n + (j.use?.out ?? 0), 0);
  to.append(make("h3", "", `What the flagship (${M(by)}) wrote`));
  const ul = make("ul", "flag"); ul.append(make("li", "", briefs.length ? `The briefs: ${briefs.length}, ${wordsIn(briefs.join(" "))} words, about ${thousands(Math.round(letters / 4))} tokens (counted from their length)` : "No briefs: every job follows the beats"));
  if (own.length) ul.append(make("li", "", `Its own layers: ${own.length}, ${thousands(out)} tokens written, ${cents(own.reduce((n, j) => n + j.worth, 0))}`));
  ul.append(make("li", "quiet", "Reading the script and writing the plan happened in the chat: those tokens are not in this run's numbers")); to.append(ul);
  to.append(make("h3", "", "By part"));
  const P = make("div", "byp"), owner = (j: Job) => j.kind === "explain" ? jobById(r, j.for) ?? j : j;
  for (const p of [...(r.parts ?? [])].sort((a, b) => a.a - b.a)) {
    const L = r.jobs.filter(j => owner(j).part === p.n && !owner(j).between), st = stateOf(L), row = make("div", `bp s-${st}`), t = make("span", "words");
    t.append(make("b", "", p.title), make("small", "", `${secs(p.a, p.b)} · ${[...new Set(L.filter(j => j.kind !== "explain" && j.model).map(j => M(j.model)))].join(", ")}`));
    row.append(make("i", `dot s-${st}`), t, make("small", `btag b-${p.branch}`, BRANCH[p.branch] ?? p.branch), make("span", "tw", cents(L.reduce((n, j) => n + j.worth, 0)))); P.append(row);
  }
  for (const [name, L] of [["Cuts", r.jobs.filter(j => owner(j).between)], ["Whole video", r.jobs.filter(j => owner(j).part == null && !owner(j).between && j.model)]] as const) if (L.length) { const st = stateOf(L), row = make("div", `bp s-${st}`), t = make("span", "words"); t.append(make("b", "", name), make("small", "", `${L.filter(j => j.kind !== "explain").length} jobs`)); row.append(make("i", `dot s-${st}`), t, make("span"), make("span", "tw", cents(L.reduce((n, j) => n + j.worth, 0)))); P.append(row); }
  to.append(P);
}

// ---------- the page: "Any video" ----------
/** the levels of instruction in the owner's words (this page only; the job cards keep their own) */
const PLAIN: Record<string, string> = { L0: "only the task", L1: "the basics", L2: "with recipes", L3: "with exact numbers and steps" };
/** the measured grid of one kind of job: every model at every level; where more instructions stop helping, and the choice, marked */
function capGrid(name: string, mark = "", markLevel = "") {
  const row = data?.capability.kinds[name], cells = row?.cells ?? {}, pk = choose(cells), t = make("table", "capgrid");
  const hr = make("tr"); hr.append(make("th", "", "")); for (const l of LEVELS) { const th = make("th", "", PLAIN[l]); th.title = LEVEL_WORDS[l]; hr.append(th); } t.append(hr);
  for (const m of [...TIERS].reverse().filter(m => cells[m])) {
    const tr = make("tr"), th = make("th"); th.append(tag(m)); tr.append(th); const pl = plateau(cells[m]);
    for (const l of LEVELS) {
      const c = cells[m][l], td = make("td", `${c ? "" : "none"}${l === pl ? " plat" : ""}${pk && pk.model === m && pk.level === l ? " pick" : ""}${m === mark && l === markLevel ? " mine" : ""}`);
      if (c) { td.append(make("b", "", c[0] == null ? "?" : String(c[0])), make("small", "", cents(c[1]))); td.title = `${M(m)} with ${LEVEL_WORDS[l]}: quality in the test ${c[0]} out of 10, cost of one job about ${cents(c[1])}, ${c[2]} ${c[2] === 1 ? "test" : "tests"}${l === pl ? ". From here on, more instructions did not help" : ""}${pk && pk.model === m && pk.level === l ? ". The planner picks this" : ""}`; }
      else td.textContent = "–";
      tr.append(td);
    }
    t.append(tr);
  }
  const w = make("div", "capwrap"); w.append(t); const key = make("small", "src"); key.append(make("span", "k-plat", "from here on, more instructions did not help"), make("span", "k-pick", "the planner's choice")); if (mark) key.append(make("span", "k-mine", "this job")); w.append(key); if (row?.source) w.append(make("small", "src", `Measured: ${row.source}`)); return w;
}
/** who the planner gives a kind of job to, as engine/crew.py decides it */
function whoOf(kind: string): { model: string; level: string; fixed?: boolean } | null {
  if (kind === "layout") return null; if (kind === "check") return { model: "haiku", level: "L1", fixed: true }; if (kind === "review") return { model: "opus", level: "L1", fixed: true };
  const name = rowName(kind), row = name ? data?.capability.kinds[name] : undefined; if (row?.fixed) return { model: row.fixed.model, level: row.fixed.level ?? "L1", fixed: true };
  const pk = row?.cells ? choose(row.cells) : null; return pk ? { model: pk.model, level: pk.level } : { model: "sonnet", level: "L3" };
}
function planPage(root: HTMLElement) {
  const K = data!.kinds, sec = make("section", "any");
  const intro = make("ol", "any-how");
  intro.append(make("li", "", "Claude cuts your script into parts of 4 to 8 seconds, in time order, and writes a one-line brief for each."),
    make("li", "", "Each part gets a branch: words only, footage, footage with pictures, or a title card. The branch decides its jobs and what waits for what."),
    make("li", "", "For each job the app picks the cheapest model that does it as well as the best one (the table below) and adds its fixed instructions for free. Haiku checks each part; Opus looks at the whole video once."));
  sec.append(make("p", "crew-about", "For a video that is not one of the ready-made crews, Claude makes a plan on the spot:"), intro);
  sec.append(make("h3", "", "The branches"));
  const grid = make("div", "branches");
  for (const [id, b] of Object.entries(K.branches)) {
    if (!b.jobs) continue; const c = make("div", "branch"), h = make("div", "bh"); h.append(make("b", "", BRANCH[id] ?? id), make("small", `btag b-${id}`, id)); c.append(h, make("p", "", b.about));
    const chain = make("div", "chain"), box_ = (t: string, m: string | null, cls = "") => { const d = make("span", `ch ${cls}`); d.append(make("span", "", t), tag(m, m == null)); return d; };
    chain.append(box_("Lay out", null, "code"));
    for (const x of b.jobs) { const w = whoOf(x.kind); chain.append(make("span", "arr", "→"), box_(kindTitle(x.kind), w?.model ?? null)); }
    if (b.jobs.some(x => kindOf(x.kind)?.check)) chain.append(make("span", "arr", "→"), box_("Check", "haiku", "chk"));
    chain.append(make("span", "arr", "→"), box_("Final review", "opus", "chk")); c.append(chain);
    if (b.jobs.some(x => x.kind === "footage")) { const n = make("div", "between"); n.append(make("b", "", "↔"), make("span", "", "Between two footage parts: a Transition, which waits for both sides")); c.append(n); }
    chain.setAttribute("aria-label", `Lay out, then ${b.jobs.map(x => kindTitle(x.kind)).join(", then ")}${b.jobs.some(x => kindOf(x.kind)?.check) ? ", then a check" : ""}, then the final review`);
    grid.append(c);
  }
  sec.append(grid, make("p", "quiet-p", "Sounds (if the plan asks for them) wait for every picture. Instructions passed down in layers are optional: a stronger model writes fuller instructions for a cheaper one, step by step down to the cheapest. Measured, they cost more and did not make the videos clearly better."));
  sec.append(make("h3", "", "Who does which job"));
  const t = make("table", "captable"), hr = make("tr"); for (const x of ["Job", "Done by", "Quality in the test (out of 10)", "Cost of one job", "How much instruction it gets", "Measured on"]) hr.append(make("th", "", x)); t.append(hr);
  for (const [k, kd] of Object.entries(K.kinds)) {
    if (k === "explain") continue; const tr = make("tr"), w = whoOf(k), name = rowName(k), row = name ? data!.capability.kinds[name] : undefined, c = w ? row?.cells?.[w.model]?.[w.level] : undefined;
    const j = make("td", "jn"); j.append(make("b", "", kd.title), make("small", "", DOES[k] ?? "")); tr.append(j);
    const who_ = make("td", "who"); who_.append(tag(w?.model ?? null, !w)); if (w) who_.append(make("small", "lv", PLAIN[w.level] ?? "")); tr.append(who_);
    tr.append(make("td", "num", c && c[0] != null ? `${c[0]} out of 10` : "—"), make("td", "num", !w ? "free" : c ? cents(c[1]) : k === "check" ? "about $0.001" : k === "review" ? "about $0.10" : "—"));
    tr.append(make("td", "", !w ? "Done by the app" : w.fixed ? "Fixed role, not measured" : c ? `${PLAIN[w.level]} (${LEVEL_WORDS[w.level]}); from here on, more instructions did not help` : "Not measured yet: Sonnet with everything"));
    const src = make("td", "src", !w || w.fixed ? "" : name ? (name === k ? `its own test, ${c?.[2] ?? 0} ${c?.[2] === 1 ? "test" : "tests"}` : `effects in general, ${c?.[2] ?? 0} tests`) : "—"); if (row?.source) src.title = row.source; tr.append(src);
    t.append(tr);
  }
  const tw = make("div", "captwrap"); tw.append(t); sec.append(tw);
  sec.append(make("p", "quiet-p", "Quality in the test is out of 10: half from code that measures the result, half from a judge who does not know which model made it. Differences under about 1 point are within the noise of the test, so the cheaper model wins."));
  for (const name of Object.keys(data!.capability.kinds)) { const d = document.createElement("details"); d.className = "capd"; const s = document.createElement("summary"); s.textContent = `All the measurements: ${name === "effect" ? "effects in general (used by most kinds of job)" : kindTitle(name)}`; d.append(s, capGrid(name)); sec.append(d); }
  const nw = make("div", "measure"); nw.append(make("span", "", "A new kind of job? Claude tests it on Haiku, Sonnet and Opus, from the basics to exact numbers and steps (tools/crew_calibrate.py, about $0.50), and adds its row here."), btn("Ask Claude to measure one", "", "measure", () => hooks.ask("Measure a new kind of job for the crew: ... Add it to crew/kinds.json with a card in crew/library, then run tools/crew_calibrate.py so its row goes into crew/capability.json.")));
  sec.append(nw);
  const L = (data!.runs ?? []).filter(x => x.flow === "plan").sort((a, b) => b.started - a.started);
  const head = make("h3", "", "Plans run so far"); if (L.length) head.append(make("small", "", ` · ${L.length}, together ${money(L.reduce((n, x) => n + x.worth, 0))}`)); sec.append(head);
  if (!L.length) sec.append(make("p", "quiet-p", "None yet. Give Claude a script in a video's chat and ask the crew to make it."));
  const runs = make("div", "any-runs"); for (const x of L.slice(0, 12)) runs.append(runRow(x)); sec.append(runs);
  root.append(sec);
}
