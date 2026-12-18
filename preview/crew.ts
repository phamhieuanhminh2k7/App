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
export type Job = { id: string; step: string; title: string; agent: string | null; model: string | null; state: JobState; round: number; now: string; started: number | null; ended: number | null; worth: number; uses: number; steps: { text: string; says?: boolean; bad?: boolean }[]; report: string; issues: Issue[]; task?: string; part?: number | null };
type Issue = { at: number | null; text: string; fixed: boolean };
export type Run = { id: string; flow: string; video: string; title: string; state: "run" | "done" | "failed" | "stopped"; started: number; ended: number | null; worth: number; percent: number | null; jobs: Job[]; report: string };
type Past = { id: string; flow: string; video: string; state: Run["state"]; started: number; ended: number | null; worth: number; percent: number | null; title?: string };
type Data = { flows: Flow[]; agents: Agent[]; runs: Past[]; run: Run | null };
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
  loading = (async () => { const vs = fetch("/videos").then(x => x.ok ? x.json() : []).then((L: { name: string; title: string }[]) => { for (const v of L) titles.set(v.name, v.title); }).catch(() => {}); const r = await fetch("/crew"); await vs; if (!r.ok) throw new Error(String(r.status)); const d: Data = await r.json(); data = { flows: d.flows ?? [], agents: d.agents ?? [], runs: d.runs ?? [], run: d.run ?? null }; if (latest && (!data.run || data.run.id === latest.id)) data.run = latest; else if (data.run) latest = data.run; })();
  try { await loading; } finally { loading = null; }
}
const titles = new Map<string, string>();
/** what the owner calls the video of a run: its title, not the folder (a run's own title is often just the crew's name) */
const videoName = (r: { video: string; title?: string; flow: string }) => { const n = r.video.split("/").pop() ?? r.video; return titles.get(r.video) ?? titles.get(n) ?? (r.title && r.title !== flowOf(r.flow)?.name ? r.title : n.replaceAll("_", " ")); };
/** a run that says "at work" but is not the one this app runs was cut off (the app was closed meanwhile) */
const stateNow = (r: { id: string; state: Run["state"] }) => r.state === "run" && data && data.run?.id !== r.id && latest?.id !== r.id ? "stopped" : r.state;
/** a run of one agent alone (not of a flow): its name is the agent's, and its title is the task it was given */
const lone = (r: Run) => !flowOf(r.flow) && r.jobs.length <= 1;
const runName = (r: Run) => lone(r) ? (r.jobs[0] ? jobName(r.jobs[0]).main : "One agent") : flowOf(r.flow)?.name ?? "The crew";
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
function jobName(j: Job) { const ag = agentOf(j.agent); if (ag && NOTES.includes(ag.id)) return { main: j.title, sub: "" }; if (!ag) return { main: j.title, sub: j.task ? cut(j.task, 90) : "" }; const i = j.title.indexOf(": "); return { main: ag.title, sub: j.task ? cut(j.task, 90) : i > 0 ? j.title.slice(i + 2) : near(j.title, ag.title) ? "" : j.title }; }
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
    if (!data!.flows.length) { root.append(make("div", "nothing", "No crew yet. A crew is a team of quick, cheap Claudes that make a video together, with checkers and one careful reviewer at the end. Start one with \"Make a new agent or crew\".")); drawRuns(root); return; }
    const f = flowOf(flowId) ?? data!.flows[0]; flowId = f.id;
    if (data!.flows.length > 1) { const L = make("div", "levels crew-flows"); L.setAttribute("aria-label", "Crew"); for (const x of data!.flows) { const b = btn(x.name, x.id === f.id ? "on" : "", `flow:${x.id}`, () => { flowId = x.id; localStorage.setItem("crewFlow", x.id); picked = ""; paint(); }); b.setAttribute("aria-pressed", String(x.id === f.id)); L.append(b); } root.append(L); }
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
    const st = stateNow(r), w = make("span", "words"); w.append(make("b", "", videoName(r)), make("small", "", `${flowOf(r.flow)?.name ?? (r.title ? `${cut(r.title, 70)} alone` : "One agent alone")} · ${day(r.started)}`));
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
    if (!one) c.append(lanes);
    const L = make("div", "cc-who"); for (const j of n.run.slice(0, 3)) { const w = make("div", "cc-job"), jn = jobName(j); w.append(tag(j.model, !j.model), make("b", "", one ? "Now" : jn.main), make("span", "", j.now || (!one && jn.sub) || "Working")); L.append(w); }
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
  keep(gbox, () => gbox.replaceChildren(graph(f, { run: r, picked: big!.job, pick: (_s, j) => { if (!big) return; big.job = j?.id ?? ""; fillBig(); if (j) box.querySelector<HTMLElement>(".cl-side")?.focus({ preventScroll: true }); } })));
  fit(); gbox.scrollLeft = sx; gbox.scrollTop = sy;
  const at = gbox.querySelector<HTMLElement>(big.job ? ".cn.on" : ".cn.s-run"); if (at && (big.job ? big.job !== shownJob : now() > big.free)) { const a = at.getBoundingClientRect(), v = gbox.getBoundingClientRect(); if (a.left < v.left || a.right > v.right) gbox.scrollLeft += a.left - v.left - (v.width - a.width) / 2; }
  shownJob = big.job; const side = body.querySelector<HTMLElement>(".cl-side")!, job = r.jobs.find(j => j.id === big!.job), key = JSON.stringify(job ?? [r.state, r.report, r.jobs.map(j => [j.id, j.state, j.now, j.issues.length])]) + (job ? Math.floor(now()) : "");
  if (key === big.sideKey) return; big.sideKey = key; const sc = side.scrollTop, lists = [...side.querySelectorAll<HTMLElement>("[data-scroll]")].map(e => [e.dataset.scroll!, e.scrollTop] as const);
  keep(side, () => { side.replaceChildren(); if (job) jobView(side, r, job); else overview(side, r); });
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
  to.append(make("p", "quiet-p hint", "Click a step or one of its marks to see what that agent did."));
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
