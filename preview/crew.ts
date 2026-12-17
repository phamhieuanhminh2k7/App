// The crew: a team of cheaper Claudes that make a Short together. Who waits for whom is fixed in a flow.
// The page "Crew" shows the flow and lets the owner change an agent; a run is followed live in a card in the chat
// and in a big view over the editor. All text is put in as text, never as page code.
import { make, question } from "./menu.js";
import { write } from "./chat.js";

type Model = "haiku" | "sonnet" | "opus" | "fable";
export type Step = { id: string; title: string; about: string; agent: string | null; code: boolean; needs: string[]; each: string | null; back_to: string | null; rounds: number; off: boolean; optional?: boolean };
export type Flow = { id: string; name: string; about: string; steps: Step[] };
export type Agent = { id: string; title: string; about: string; model: Model; effort: "low" | "medium" | "high"; looks: boolean; writes: boolean; prompt: string; last: { worth: number; seconds: number } | null; own: boolean };
type JobState = "wait" | "run" | "done" | "failed" | "stopped" | "skipped";
export type Job = { id: string; step: string; title: string; agent: string | null; model: string | null; state: JobState; round: number; now: string; started: number | null; ended: number | null; worth: number; uses: number; steps: { text: string; says?: boolean; bad?: boolean }[]; report: string; issues: { at: number | null; text: string; fixed: boolean }[] };
export type Run = { id: string; flow: string; video: string; title: string; state: "run" | "done" | "failed" | "stopped"; started: number; ended: number | null; worth: number; percent: number | null; jobs: Job[]; report: string };
type Past = { id: string; flow: string; video: string; state: Run["state"]; started: number; ended: number | null; worth: number; percent: number | null; title?: string };
type Data = { flows: Flow[]; agents: Agent[]; runs: Past[]; run: Run | null };
type Post = (what: string, body: object) => Promise<any | null>;

/** what the page asks of the rest of the app: a ready sentence for the chat */
export const hooks = { ask: (_text: string) => {} };

let post: Post = async () => null, note: (t: string) => void = () => {}, jump: (s: number) => void = () => {};
let data: Data | null = null, loading: Promise<void> | null = null, latest: Run | null = null;
let draft: { agent: string; text: string } | null = null, page: HTMLElement | null = null, flowId = localStorage.getItem("crewFlow") || "", picked = "", graphs = 0;
const cards = new Map<string, Set<HTMLElement>>();

{ if (!document.querySelector('link[href="/crew.css"]')) { const l = document.createElement("link"); l.rel = "stylesheet"; l.href = "/crew.css"; document.head.append(l); } }

// ---------- words ----------
const MODEL: Record<string, string> = { haiku: "Haiku", sonnet: "Sonnet", opus: "Opus", fable: "Fable" };
const MODEL_ABOUT: Record<string, string> = { haiku: "Quick and the cheapest. Good for checking and simple work", sonnet: "Careful and still cheap. Good for most work", opus: "The best judge and planner. Costs the most", fable: "Another strong model" };
const STATE: Record<string, string> = { wait: "Waits", run: "Working", done: "Done", failed: "Went wrong", stopped: "Stopped", skipped: "Left out" };
const RUN: Record<string, string> = { run: "At work", done: "Finished", failed: "Went wrong", stopped: "Stopped" };
const money = (w: number) => w <= 0 ? "free" : w < 0.01 ? "under $0.01" : `$${w.toFixed(w < 10 ? 2 : 0)}`;
const long = (s: number) => s < 60 ? `${Math.max(0, Math.round(s))} s` : s < 3600 ? `${Math.floor(s / 60)} min ${Math.round(s % 60) ? `${Math.round(s % 60)} s` : ""}`.trim() : `${Math.floor(s / 3600)} h ${Math.round((s % 3600) / 60)} min`;
const clock = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
const now = () => Date.now() / 1000;
const took = (a: number | null, b: number | null) => a ? long((b ?? now()) - a) : "";
const part = (r: { percent: number | null; worth: number }) => r.percent != null ? (r.percent < 1 ? "under 1% of the 5-hour limit" : `${Math.round(r.percent)}% of the 5-hour limit`) : `about ${money(r.worth)}`;
const times = (n: number) => n === 1 ? "once" : n === 2 ? "twice" : `${n} times`;
function day(s: number) {
  const d = new Date(s * 1000), n = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(d).setHours(0, 0, 0, 0)) / 864e5), hm = d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
  return n === 0 ? `Today at ${hm}` : n === 1 ? `Yesterday at ${hm}` : `${d.toLocaleDateString("en-GB", { day: "numeric", month: "short" })} at ${hm}`;
}
function tag(model: string | null | undefined, code = false) {
  const t = make("small", `mtag ${code ? "m-code" : `m-${model ?? "none"}`}`, code ? "App" : MODEL[model ?? ""] ?? (model || "")); t.title = code ? "Done by the app itself, not by an AI. Costs nothing" : MODEL_ABOUT[model ?? ""] ?? ""; return t;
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
  loading = (async () => { const r = await fetch("/crew"); if (!r.ok) throw new Error(String(r.status)); const d: Data = await r.json(); data = { flows: d.flows ?? [], agents: d.agents ?? [], runs: d.runs ?? [], run: d.run ?? null }; if (latest && (!data.run || data.run.id === latest.id)) data.run = latest; else if (data.run) latest = data.run; })();
  try { await loading; } finally { loading = null; }
}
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
const count = (r: Run) => ({ done: r.jobs.filter(j => j.state === "done" || j.state === "skipped").length, all: r.jobs.length, bad: r.jobs.filter(j => j.state === "failed").length, run: r.jobs.filter(j => j.state === "run") });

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
  const backs = f.steps.filter(s => s.back_to && f.steps.some(x => x.id === s.back_to)), top = backs.length ? 34 + backs.length * 22 : 12, most = Math.max(1, ...cols.map(c => c?.length ?? 0));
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
  backs.forEach((s, k) => {
    const a = at.get(s.id)!, b = at.get(s.back_to!)!, y = top - 20 - k * 22, x1 = a.x + W / 2 + 14, x2 = b.x + W / 2 + 14 - k * 12, r = 8;
    const sent = o.run ? jobsOf(o.run, s.id).reduce((n, j) => n + Math.max(0, j.round - 1), 0) : 0;
    p(`back${sent ? " used" : ""}`, `M${x1} ${a.y - 2} V${y + r} Q${x1} ${y} ${x1 - r} ${y} H${x2 + r} Q${x2} ${y} ${x2} ${y + r} V${b.y - 4}`);
    const t = document.createElementNS(NS, "text"); t.setAttribute("x", String((x1 + x2) / 2)); t.setAttribute("y", String(y - 5)); t.setAttribute("text-anchor", "middle"); t.setAttribute("class", `back-t${sent ? " used" : ""}`);
    t.textContent = sent ? `${s.title} sent work back ${times(sent)}` : `${s.title} can send work back, at most ${times(s.rounds)}${s.each ? " for each part" : ""}`; svg.append(t);
  });
  box.append(svg);
  for (const s of f.steps) {
    const q = at.get(s.id)!, node = make("div", "cn"), ag = agentOf(s.agent), L = o.run ? jobsOf(o.run, s.id) : [], st = live(s.id);
    node.style.left = `${q.x}px`; node.style.top = `${q.y}px`; node.style.width = `${W}px`; node.style.height = `${H}px`;
    node.classList.toggle("code", s.code); node.classList.toggle("off", s.off); node.classList.toggle("each", !!s.each && (!o.run || L.length > 1)); node.classList.toggle("on", o.picked === s.id || (!!o.picked && L.some(j => j.id === o.picked))); if (st) node.classList.add(`s-${st}`);
    const main = make("button", "cn-main") as HTMLButtonElement; main.type = "button"; main.dataset.k = `step:${s.id}`; main.dataset.c = String(q.c); main.dataset.r = String(q.r);
    const head = make("span", "cn-top"); head.append(make("b", "", s.title), tag(L.find(j => j.model)?.model ?? ag?.model, s.code)); main.append(head);
    const needs = s.needs.map(n => f.steps.find(x => x.id === n)?.title).filter(Boolean), gives = f.steps.filter(x => x.needs.includes(s.id)).map(x => x.title);
    if (!o.run) {
      main.append(make("span", "cn-about", s.about || ag?.about || ""));
      const foot = make("span", "cn-foot"); if (s.off) foot.append(make("span", "", "Left out")); else if (s.each) foot.append(make("span", "", "One for each part"));
      if (ag?.last) foot.append(make("span", "cost", money(ag.last.worth))); else if (s.code) foot.append(make("span", "cost", "free")); main.append(foot);
      main.setAttribute("aria-label", `${s.title}. ${s.code ? "Done by the app." : `${MODEL[ag?.model ?? ""] ?? ""}.`} ${s.about || ag?.about || ""} ${needs.length ? `Needs ${needs.join(", ")}.` : "Starts first."} ${gives.length ? `Gives its work to ${gives.join(", ")}.` : ""}${s.off ? " Left out." : ""}`);
    } else {
      const c = L.filter(j => j.state === "done" || j.state === "skipped").length, bad = L.filter(j => j.state === "failed").length, one = L.length === 1 ? L[0] : null;
      const line = s.off ? "Left out" : one ? (one.state === "run" ? one.now || "Working" : one.state === "done" && one.round > 1 ? `Done on try ${one.round}` : STATE[one.state]) : L.length && L.every(j => j.state === "stopped" || j.state === "skipped") ? STATE[stateOf(L)] : L.length ? `${c} of ${L.length} done${bad ? `, ${bad} went wrong` : ""}` : "Waits";
      main.append(make("span", `cn-now${one?.state === "run" ? " live" : ""}`, line));
      const foot = make("span", "cn-foot"), spent = L.reduce((n, j) => n + j.worth, 0), t0 = Math.min(...L.map(j => j.started ?? Infinity)), t1 = L.some(j => j.state === "run" || j.state === "wait") ? null : Math.max(0, ...L.map(j => j.ended ?? 0));
      foot.append(make("span", "", isFinite(t0) ? took(t0, t1) : ""), make("span", "cost", s.code ? "" : spent ? money(spent) : "")); main.append(foot);
      main.setAttribute("aria-label", `${s.title}: ${line}.`);
      if (L.length > 1) {
        const marks = make("span", "cn-jobs"); for (const j of L) { const m = btn("", `jm s-${j.state}${j.round > 1 ? " again" : ""}${o.picked === j.id ? " on" : ""}`, `job:${j.id}`, () => o.pick(s, j)); m.title = `${j.title}: ${STATE[j.state]}${j.round > 1 ? ` (try ${j.round})` : ""}`; m.setAttribute("aria-label", m.title); marks.append(m); }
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
function fit() { for (const b of document.querySelectorAll<HTMLElement>(".cg-in")) { const room = (b.closest<HTMLElement>(".cl-graph") ?? b.parentElement!).clientWidth - 40; b.style.zoom = String(Math.max(0.8, Math.min(1, room / +b.dataset.wide!))); } }
addEventListener("resize", fit);
export const now = (id: string) => latest?.id === id ? latest : null;
export function start(p: Post, n: (t: string) => void, j: (second: number) => void) { post = p; note = n; jump = j; }
export async function draw(to: HTMLElement) {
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
    const legend = make("div", "crew-legend"); legend.append(make("span", "lg-a", "gives its work to"), make("span", "lg-b", "checks and can send it back"), make("span", "lg-s", "one for each part, side by side")); root.append(legend);
    const g = graph(f, { picked, pick: s => { void pick(s); } }); root.append(g); fit(); g.scrollLeft = gx;
    if (picked) { const s = f.steps.find(x => x.id === picked); if (s) root.append(side(f, s)); }
    drawRuns(root);
  });
  page.scrollTop = sc;
}
async function pick(s: Step) {
  const t = page?.querySelector<HTMLTextAreaElement>(".crew-side textarea"); if (t && t.dataset.was !== t.value && !await question("Your changes are not saved", "The new instructions for this agent are thrown away.", "Throw them away")) return;
  draft = null; picked = picked === s.id ? "" : s.id; paint(); page?.querySelector<HTMLElement>(picked ? ".crew-side h2" : `[data-k="step:${CSS.escape(s.id)}"]`)?.focus();
}
function side(f: Flow, s: Step) {
  const box = make("aside", "crew-side"), ag = agentOf(s.agent), name = (id: string) => f.steps.find(x => x.id === id)?.title ?? id; box.setAttribute("aria-label", s.title);
  const shut = btn("×", "quiet x", "shut", () => { void pick(s); }); shut.setAttribute("aria-label", "Close"); shut.title = "Close (Esc)";
  const h = make("h2", "", s.title); h.tabIndex = -1; const top = make("div", "cs-top"); top.append(h, shut); box.append(top);
  const chips = make("div", "cs-chips"); chips.append(tag(ag?.model, s.code)); if (ag) { chips.append(make("small", "chip", ag.looks ? "Looks at pictures" : "Reads only text"), make("small", "chip", ag.writes ? "Changes the video" : "Does not change the video")); if (ag.own) chips.append(make("small", "chip mine", "Changed by you")); } box.append(chips);
  box.append(make("p", "cs-about", s.about || ag?.about || (s.code ? "Done by the app itself. It costs nothing." : "")));
  const rel = make("dl", "cs-rel"), dd = (t: string, v: string) => rel.append(make("dt", "", t), make("dd", "", v)), gives = f.steps.filter(x => x.needs.includes(s.id)).map(x => x.title);
  dd("Needs", s.needs.length ? s.needs.map(name).join(", ") : "Nothing: it starts first"); dd("Gives its work to", gives.length ? gives.join(", ") : "Nobody: it is the end");
  if (s.each) dd("How many", "One for each part of the story, side by side"); if (s.back_to) dd("Sends back", `To ${name(s.back_to)} when something is wrong, at most ${times(s.rounds)}`);
  if (ag?.last) dd("Last time", `${long(ag.last.seconds)}, ${money(ag.last.worth)}`); box.append(rel);
  if (may(f, s)) {
    const sw = btn("", "switch", "off", async () => { const off = !s.off; s.off = off; paint(); if (await post("crew", { do: "step", flow: f.id, step: s.id, off }) === null) s.off = !off; await again(); });
    sw.setAttribute("role", "switch"); sw.setAttribute("aria-checked", String(!s.off)); sw.setAttribute("aria-label", "Use this step");
    const r = make("div", "cs-row"), w = make("div", "words"); w.append(make("b", "", "Use this step"), make("small", "", s.off ? "Left out: the crew is quicker and cheaper, but nobody checks this." : "You can leave it out to save usage.")); r.append(w, sw); box.append(r);
  }
  if (ag && !s.code) {
    const set = async (k: string, v: string) => { (ag as any)[k] = v; paint(); await post("crew", { do: "set", agent: ag.id, [k]: v }); await again(); };
    box.append(make("div", "caption", "Which Claude"));
    const models = make("div", "cs-models"); models.setAttribute("role", "radiogroup"); models.setAttribute("aria-label", "Which Claude");
    for (const m of ["haiku", "sonnet", "opus", "fable"] as Model[]) { const b = btn("", `cs-model m-${m}`, `model:${m}`, () => void set("model", m)); b.setAttribute("role", "radio"); b.setAttribute("aria-checked", String(ag.model === m)); b.append(make("b", "", MODEL[m]), make("small", "", MODEL_ABOUT[m])); models.append(b); }
    box.append(models, make("div", "caption", "How long it thinks"));
    const ef = make("div", "levels"); for (const [k, t] of [["low", "Short"], ["medium", "Medium"], ["high", "Long"]]) { const b = btn(t, ag.effort === k ? "on" : "", `effort:${k}`, () => void set("effort", k)); b.setAttribute("aria-pressed", String(ag.effort === k)); ef.append(b); } box.append(ef);
    const t = document.createElement("textarea"), row = make("div", "row"), save = btn("Save", "main", "save", async () => { if (await post("crew", { do: "set", agent: ag.id, prompt: t.value }) !== null) { ag.prompt = t.value; t.dataset.was = t.value; draft = null; save.disabled = true; note("Saved. The next run uses the new instructions."); await again(); } }) as HTMLButtonElement;
    t.value = t.dataset.was = ag.prompt; if (draft?.agent === ag.id) t.value = draft.text; t.spellcheck = true; t.setAttribute("aria-label", `Instructions for ${ag.title}`); t.rows = 12; save.disabled = t.value === t.dataset.was; t.oninput = () => { save.disabled = t.value === t.dataset.was; draft = save.disabled ? null : { agent: ag.id, text: t.value }; };
    t.onkeydown = e => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") { e.preventDefault(); if (!save.disabled) save.click(); } };
    const orig = btn("Back to the original", "quiet", "reset", async () => { if (!await question(`Back to the original ${ag.title}?`, "Your own model choice and instructions for this agent are thrown away.", "Back to the original")) return; draft = null; await post("crew", { do: "reset", agent: ag.id }); await again(); });
    orig.hidden = !ag.own; row.append(orig, save); box.append(make("div", "caption", "Its instructions"), t, row);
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
    const w = make("span", "words"); w.append(make("b", "", r.title || r.video.replaceAll("_", " ")), make("small", "", `${flowOf(r.flow)?.name ?? r.flow} · ${day(r.started)}`));
    b.append(make("span", `dot s-${r.state === "run" ? "run" : r.state === "done" ? "done" : r.state === "failed" ? "failed" : "stopped"}`), w, make("span", "state", RUN[r.state] ?? r.state), make("span", "num", took(r.started, r.ended ?? (r.state === "run" ? null : r.started))), make("span", "num", part(r)));
    b.title = "Open this run"; return b;
  }
}

// ---------- a run, live ----------
export function live(r: Run) {
  latest = r; if (data) { data.run = r; const i = data.runs.findIndex(x => x.id === r.id), p: Past = { id: r.id, flow: r.flow, video: r.video, title: r.title, state: r.state, started: r.started, ended: r.ended, worth: r.worth, percent: r.percent }; if (i >= 0) data.runs[i] = p; else data.runs.push(p); }
  for (const c of cards.get(r.id) ?? []) { if (c.isConnected) fillCard(c, r); else cards.get(r.id)!.delete(c); }
  if (big && big.run.id === r.id) { big.run = r; fillBig(); }
  if (shown()) { const n = page!.querySelector(".crew-now span"), c = count(r), row = page!.querySelector<HTMLElement>(`[data-k="${CSS.escape(`run:${r.id}`)}"]`); if (row) keep(page!, () => row.replaceWith(runRow(data!.runs.find(x => x.id === r.id)!))); if (n && r.state === "run") n.textContent = `The crew is at work on "${r.title || r.video}": ${c.done} of ${c.all} done`; else if (!!n !== (r.state === "run") && !page!.querySelector(".crew-side textarea:focus")) paint(); }
}
/** a small card for the chat: one row per step, one mark per job */
export function card(r: Run): HTMLElement {
  const c = make("div", "ccard"); c.setAttribute("role", "group"); c.setAttribute("aria-label", "The crew at work"); (cards.get(r.id) ?? cards.set(r.id, new Set()).get(r.id)!).add(c);
  c.onclick = e => { if (!(e.target as HTMLElement).closest("button")) open(c.dataset.run ? (latest?.id === c.dataset.run ? latest : r) : r); };
  fillCard(c, r); if (!data) void load().then(() => { if (c.isConnected) fillCard(c, latest?.id === r.id ? latest : r); }).catch(() => {}); return c;
}
function fillCard(c: HTMLElement, r: Run) {
  c.dataset.run = r.id; const n = count(r), f = flowOf(r.flow), run = r.state === "run";
  keep(c, () => {
    c.replaceChildren(); c.className = `ccard r-${r.state}`;
    const head = make("div", "cc-head"), t = make("span", "words"); t.append(make("b", "", `Crew: ${f?.name ?? "at work"}`), make("small", "", run ? `${n.done} of ${n.all} done · ${took(r.started, null)}` : `${RUN[r.state]} · ${n.done} of ${n.all} done in ${took(r.started, r.ended)}`));
    head.append(make("span", `dot s-${run ? "run" : r.state === "done" ? "done" : r.state === "failed" ? "failed" : "stopped"}`), t, make("span", "cost", part(r)));
    if (run) { const s = btn("Stop", "", "stop", () => void stopAll(r)); s.title = "Stop the whole crew. What is done stays"; head.append(s); } c.append(head);
    const bar = make("i", "cc-bar"), b = make("b"); b.style.width = `${n.all ? (100 * n.done) / n.all : 0}%`; bar.append(b); c.append(bar);
    const lanes = make("div", "cc-lanes"); lanes.setAttribute("aria-hidden", "true");
    for (const s of stepsOf(r)) { const L = jobsOf(r, s.id); if (!L.length && !s.off) continue; const l = make("div", `cc-lane s-${stateOf(L, s.off)}`); l.append(make("span", "", s.title)); const m = make("span", "marks"); for (const j of L) m.append(make("i", `s-${j.state}${j.round > 1 ? " again" : ""}`)); l.append(m); lanes.append(l); }
    c.append(lanes);
    const L = make("div", "cc-who"); for (const j of n.run.slice(0, 3)) { const w = make("div", "cc-job"); w.append(tag(j.model, !j.model), make("b", "", j.title), make("span", "", j.now)); L.append(w); }
    if (n.run.length > 3) L.append(make("small", "", `and ${n.run.length - 3} more at work`)); if (L.childElementCount) c.append(L);
    const bad = r.jobs.filter(j => j.state === "failed"), open_ = r.jobs.reduce((k, j) => k + j.issues.filter(i => !i.fixed).length, 0);
    if (bad.length || open_) c.append(make("div", "cc-bad", [bad.length ? `${bad.map(j => j.title).join(", ")} went wrong` : "", open_ ? `${open_} ${open_ === 1 ? "problem" : "problems"} found` : ""].filter(Boolean).join(". ")));
    const more = btn(run ? "Watch the crew" : "See what each one did", "quiet more", "open", () => open(latest?.id === r.id ? latest : r)); c.append(more);
    c.setAttribute("aria-label", `The crew: ${RUN[r.state]}, ${n.done} of ${n.all} done`);
  });
}
async function stopAll(r: Run) { if (await question("Stop the whole crew?", "Every agent stops now. What is done so far stays.", "Stop the crew")) await post("crew", { do: "stop" }); }

// the big view over the editor
let big: { box: HTMLDialogElement; run: Run; job: string; sideKey: string; count: string; free: number } | null = null;
/** the big live view. Without a run: the newest one */
export function open(r?: Run) {
  const go = (x: Run | null) => {
    if (!x) { note("The crew has not run yet."); return; }
    if (big) { big.run = x; big.job = ""; fillBig(); return; }
    const d = document.createElement("dialog"); d.className = "clive"; d.setAttribute("aria-label", "The crew at work"); document.body.append(d);
    big = { box: d, run: x, job: "", sideKey: "", count: "", free: 0 }; d.onclose = () => { d.remove(); big = null; }; d.oncancel = e => { if (big?.job) { e.preventDefault(); big.job = ""; fillBig(); big.box.querySelector<HTMLElement>(".cl-side")?.focus(); } };
    d.onclick = e => { if (e.target === d) d.close(); }; d.onkeydown = e => { if (e.key === "Escape" && big?.job) { e.preventDefault(); e.stopPropagation(); const k = big.job; big.job = ""; fillBig(); (d.querySelector<HTMLElement>(`[data-k="${CSS.escape(`pick:${k}`)}"]`) ?? d.querySelector<HTMLElement>(".cl-side"))?.focus(); } };
    fillBig(); d.showModal(); d.querySelector<HTMLElement>(".cl-x")?.focus();
  };
  if (r) { if (!data) void load().then(() => big && fillBig()).catch(() => {}); go(r); return; }
  if (latest) { go(latest); return; } void load().then(() => go(data?.run ?? null)).catch(() => note("The crew could not be read."));
}
function fillBig() {
  if (!big) return; const { box, run: r } = big, n = count(r), f = flowOf(r.flow) ?? { id: r.flow, name: "Crew", about: "", steps: stepsOf(r) }, running = r.state === "run";
  let head = box.querySelector<HTMLElement>(".cl-head"), body = box.querySelector<HTMLElement>(".cl-body");
  if (!head || !body) { head = make("div", "cl-head"); body = make("div", "cl-body"); const g = make("div", "cl-graph"), s = make("section", "cl-side"); g.onwheel = g.onpointerdown = () => { if (big) big.free = now() + 10; }; s.tabIndex = -1; s.setAttribute("aria-label", "Details"); body.append(g, s); const say = make("div", "cl-say sr"); say.setAttribute("aria-live", "polite"); box.append(head, body, say); }
  keep(head, () => {
    head!.replaceChildren(); const t = make("div", "words"); t.append(make("h2", "", r.title || r.video.replaceAll("_", " ")), make("small", "", `${f.name} · ${RUN[r.state]} · ${running ? `${took(r.started, null)} so far` : took(r.started, r.ended)}`));
    const facts = make("div", "cl-facts"); facts.append(make("span", "", `${n.done} of ${n.all} done`)); if (n.bad) facts.append(make("span", "bad", `${n.bad} went wrong`)); facts.append(make("span", "cost", part(r)));
    const bar = make("i", "cc-bar"), b = make("b"); b.style.width = `${n.all ? (100 * n.done) / n.all : 0}%`; bar.append(b);
    head!.append(make("span", `dot s-${running ? "run" : r.state === "done" ? "done" : r.state === "failed" ? "failed" : "stopped"}`), t, facts);
    if (running) head!.append(btn("Stop the crew", "", "stopall", () => void stopAll(r)));
    const x = btn("×", "quiet cl-x", "close", () => big?.box.close()); x.setAttribute("aria-label", "Close"); x.title = "Close (Esc)"; head!.append(x, bar);
  });
  const say = box.querySelector<HTMLElement>(".cl-say")!, words = `${n.done} of ${n.all} done${n.bad ? `, ${n.bad} went wrong` : ""}. ${RUN[r.state]}.`; if (big.count !== words) { big.count = words; say.textContent = words; }
  const gbox = body.querySelector<HTMLElement>(".cl-graph")!, sx = gbox.scrollLeft, sy = gbox.scrollTop;
  keep(gbox, () => gbox.replaceChildren(graph(f, { run: r, picked: big!.job, pick: (_s, j) => { if (!big) return; big.job = j?.id ?? ""; fillBig(); if (j) box.querySelector<HTMLElement>(".cl-side")?.focus({ preventScroll: true }); } })));
  fit(); gbox.scrollLeft = sx; gbox.scrollTop = sy;
  const at = gbox.querySelector<HTMLElement>(".cn.s-run"); if (at && now() > big.free) { const a = at.getBoundingClientRect(), v = gbox.getBoundingClientRect(); if (a.left < v.left || a.right > v.right) gbox.scrollLeft += a.left - v.left - (v.width - a.width) / 2; }
  const side = body.querySelector<HTMLElement>(".cl-side")!, job = r.jobs.find(j => j.id === big!.job), key = JSON.stringify(job ?? [r.state, r.report, r.jobs.map(j => [j.id, j.state, j.now, j.issues.length])]) + (job ? Math.floor(now()) : "");
  if (key === big.sideKey) return; big.sideKey = key; const sc = side.scrollTop, lists = [...side.querySelectorAll<HTMLElement>("[data-scroll]")].map(e => [e.dataset.scroll!, e.scrollTop] as const);
  keep(side, () => { side.replaceChildren(); if (job) jobView(side, r, job); else overview(side, r); });
  side.scrollTop = sc; for (const [k, t] of lists) { const e = side.querySelector<HTMLElement>(`[data-scroll="${k}"]`); if (e) e.scrollTop = t; }
}
function overview(to: HTMLElement, r: Run) {
  const n = count(r), pickJob = (j: Job) => btn("", `cl-line s-${j.state}`, `pick:${j.id}`, () => { if (!big) return; big.job = j.id; fillBig(); to.focus({ preventScroll: true }); });
  const line = (j: Job, text: string) => { const b = pickJob(j); b.append(make("span", `dot s-${j.state}`), tag(j.model, !j.model)); const w = make("span", "words"); w.append(make("b", "", j.title), make("small", "", text)); b.append(w); return b; };
  if (r.state === "stopped") to.append(make("p", "cl-nowline stopped", "The crew was stopped. What it did so far stays in the video."));
  if (r.state !== "run" && r.report) { const d = make("div", "report"); write(d, r.report); to.append(make("h3", "", "What the reviewer says"), d); }
  if (n.run.length) { to.append(make("h3", "", "Working now")); for (const j of n.run) to.append(line(j, j.now || "Working")); }
  const bad = r.jobs.filter(j => j.state === "failed" || j.issues.some(i => !i.fixed));
  to.append(make("h3", "", "Problems")); if (!bad.length) to.append(make("p", "quiet-p", r.state === "run" ? "None so far." : "None."));
  for (const j of bad) to.append(line(j, j.state === "failed" ? (j.steps.filter(s => s.bad).at(-1)?.text ?? "It did not work") : `${j.issues.filter(i => !i.fixed).length} not fixed yet: ${j.issues.find(i => !i.fixed)!.text}`));
  if (r.state === "run" && !n.run.length && !bad.length) to.append(make("p", "quiet-p", "Starting..."));
  to.append(make("p", "quiet-p hint", "Click a step or one of its marks to see what that agent did."));
}
function jobView(to: HTMLElement, r: Run, j: Job) {
  const top = make("div", "cs-top"), backb = btn("All of the crew", "quiet back", "back", () => { if (big) { big.job = ""; fillBig(); to.focus({ preventScroll: true }); } });
  const h = make("h3", "", j.title); top.append(backb); to.append(top, h);
  const chips = make("div", "cs-chips"); chips.append(make("small", `chip st s-${j.state}`, STATE[j.state]), tag(j.model, !j.model)); const checker = !!flowOf(r.flow)?.steps.find(s => s.id === j.step)?.back_to; if (j.round > 1) chips.append(make("small", "chip warn", checker ? `Checked ${times(j.round)}: again after the fix` : `Try ${j.round}: sent back to be fixed`)); to.append(chips);
  if (j.state === "run" && j.now) to.append(make("p", "cl-nowline", j.now));
  const facts = make("dl", "cs-rel"), dd = (t: string, v: string) => { if (v) facts.append(make("dt", "", t), make("dd", "", v)); };
  dd("Time", j.started ? `${took(j.started, j.ended)}${j.state === "run" ? " so far" : ""}` : "Not started"); dd("Cost", j.model ? money(j.worth) : "free"); dd("Steps", j.uses ? String(j.uses) : ""); to.append(facts);
  const row = make("div", "row left"); if (j.state === "run" || j.state === "wait") row.append(btn("Stop this one", "", "stopone", () => void post("crew", { do: "stop", job: j.id })));
  if (r.state !== "run" || j.state === "failed" || j.state === "done" || j.state === "stopped") row.append(btn("Do it again", "", "again", () => void post("crew", { do: "again", job: j.id }).then(a => { if (a) note(`${j.title} starts again.`); })));
  if (row.childElementCount) to.append(row);
  if (j.issues.length) {
    to.append(make("h3", "", "Problems it found")); const L = make("ul", "cl-issues");
    for (const i of j.issues) { const li = make("li", i.fixed ? "fixed" : ""); if (i.at != null) { const b = btn(clock(i.at), "at", `at:${j.id}:${i.text}`, () => { jump(i.at!); big?.box.close(); }); b.title = "Show this moment in the preview"; b.setAttribute("aria-label", `Show ${clock(i.at)} in the preview`); li.append(b); } li.append(make("span", "", i.text)); if (i.fixed) li.append(make("small", "chip ok", "Fixed")); L.append(li); }
    to.append(L);
  }
  if (j.report) { const d = make("div", "report"); write(d, j.report); to.append(make("h3", "", j.state === "failed" ? "What went wrong" : "Its report"), d); }
  if (j.steps.length) { to.append(make("h3", "", "All its steps")); const o = make("ol", "did"); o.dataset.scroll = "steps"; for (const s of j.steps) o.append(make("li", s.says ? "says" : s.bad ? "wrong" : "", s.text)); to.append(o); }
  else if (j.state === "wait") to.append(make("p", "quiet-p", "It waits for the work it needs."));
}
