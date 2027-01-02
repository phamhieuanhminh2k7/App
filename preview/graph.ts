// The drawing of a workflow, for both pages: agents are cards, resources are pills, a gate is a diamond, and the lines between them are
// routed here (never through a box). On a skill's page the boxes are dragged and linked; on a video's page the same drawing shows its run.
import { make } from "./menu.js";
import { credits } from "./credits.js";

/** switched off since which video; quiet: how many finished videos in a row it was not needed; off_after: the number at which it goes off */
export type Off = { since: string; at: string } | null;
type Counted = { off_after: number | null; off: Off; quiet: number };
export type Res = Counted & { id: string; name: string; type: "variable" | "made"; kind: string; gate: boolean; about: string; x: number; y: number; asked_by?: string | null; holds?: string[] | null };
export type Step = { works: string[]; gives: string[]; after: string | null; reads: string[]; inside?: Inside[] };
/** one of those who work inside a step, and what they did in a video */
export type Inside = { id: string; title: string; role: string; model: string; works: string };
export type Did = { calls: number; credits: number; seconds: number; back: number; models: string[] };
export type Rule = { text: string; date: string; video: string; reach: "always" | "when" | "option"; when: string; reason: string };
export type Kind = Counted & { name: string; about: string };
export type Numbers = { asks: number; warn: number; stop: number; video: number | null };
/** hidden: code that belongs to no seat, not drawn; made_with: the model behind a tool, in words; wants: the model this seat is meant for; helps: the agents that may send it in the middle of their own work */
export type Agent = { hidden?: boolean; made_with?: string | null; wants?: string | null; rests?: boolean; hands?: boolean; two_parts?: boolean; helpers?: string | null; later?: string[]; side_by_side?: boolean; own?: Own; helps?: string[]; pieces?: { id: string; name: string; about: string; ready: boolean }[]; about?: string; code?: string; work?: string | null; id: string; name: string; kind: "one" | "crew" | "tool"; model: string | null; reads: string[]; waits?: string[]; fixed: { name: string; count: number }[]; always: string[]; steps: Step[]; crew: { rule: string; size: string; jobs?: { name: string; text: string }[] } | null; tool: string | null; breaks: string; finds: string | null; instructions: string; named_in?: string | null; examples: string[]; checks: string[]; rules: Rule[]; questions: Kind[]; x: number; y: number } & Counted;
/** what an agent wrote for itself (engine/own_skill.py): its text now, and every version with what changed */
export type Version = { v: number; at: number; video: string; changed: string; steps?: number; credits?: number; letters: number; program: boolean };
export type Own = { text: string; now: number | null; limit: number; program: boolean; versions: Version[] };
/** the box at the end in which the agents bring their skills up to date */
export const UPDATE = "update", isUpdate = (a: Agent) => a.id === UPDATE && a.kind === "tool";
export type Skill = { numbers: Numbers; name: string; branch: string; resources: Res[]; agents: Agent[]; back: { from: string; to: string }[]; trusted?: boolean; update_off?: boolean; outside?: boolean };
export type RunRes = { state: "empty" | "making" | "approval" | "give" | "ready" | "check"; v: number; at?: number; notes: { text: string; at: number | null; v: number }[] };
export type RunStep = { state: "todo" | "working" | "waits" | "done" | "check" | "failed" | "left"; mode: "" | "note" | "adjust" | "request"; off?: boolean; waits: null | { for: "request" | "question" | "hold"; id: string }; expected: { credits: number; seconds: number } | null; over: "" | "warn" | "stop"; now: string; progress: number; credits: number; seconds: number; error: string; unused?: boolean; models?: Record<string, number>; program?: string; due?: string[] };
export type Ask = { kind: "approve" | "give" | "go_on" | "question" | "ceiling"; resource?: string; agent?: string; question?: string; request?: string };
export type Request = { id: string; step: string; on: string; to: string; kind: "more" | "change"; text: string; offer: string; state: "open" | "done" | "no"; answer: string; v: number | null; at: string };
export type Question = { id: string; step: string; name: string; text: string; choices: string[]; guess: string | null; state: "open" | "guess" | "answered" | "dropped"; answer: string; at: string };
export type Hold = { why: "step" | "video"; step: string | null; credits: number; limit: number; done: string[]; missing: string[] };
/** how the video stands, worked out in ONE place (engine/standing.py): its state, what waits for the user (on: the box in the drawing, or "hold"), and whether anything of it can still spend */
export type Now = { state: string; at_work: boolean; can_stop: boolean; waits: { id: string; kind: string; on: string }[] };
export type Assigned = { part: string; workers: string[] };
export type Run = { inside?: Record<string, Record<string, Did>>; assigned?: Record<string, Assigned>; now: Now; parked: null | { why: string; at: string }; word: string; off: string[]; expected: { credits: number | null; seconds: number | null; unknown: number }; hold: Hold | null; requests: Request[]; questions: Question[]; state: "new" | "running" | "stopped" | "finished" | "parked"; credits: number; resources: Record<string, RunRes>; steps: Record<string, RunStep>; notes: { id: string; on: string; at: number | null; text: string; open: boolean; reach?: string; when?: string }[]; back: string | null; says: { id: string; who: string; text: string; ask: Ask | null; done: boolean }[]; wrong?: string };

export const MODELS: [string, string][] = [["opus", "Opus 5.6"], ["sonnet", "Sonnet 5.6"], ["haiku", "Haiku 5.5"]];
export const modelName = (m: string | null) => MODELS.find(x => x[0] === m)?.[1] ?? (m || "");
export const KINDS: [string, string][] = [["", "gives"], ["crew", "crew of subagents"], ["give", "waits for you to give"], ["wait", "waits for another agent"], ["back", "sent back by a reviewer"]];
/** in the drawing of a workflow of seats: what the lines and boxes mean */
const SEATS: [string, string][] = [["", "reads it"], ["wait", "waits for that log"], ["out", "you see or hear it"]], HELP: [string, string] = ["help", "sends it, gets the file back"];
export const kindName = (k: string) => KINDS.find(x => x[0] === k)?.[1] ?? k;
export const resOf = (s: Skill, id: string) => s.resources.find(r => r.id === id);
export const agentOf = (s: Skill, id: string) => s.agents.find(a => a.id === id);
/** a workflow split by kind of work (engine/seats.py): code that belongs to no seat is not drawn */
export const ofSeats = (s: Skill) => s.agents.some(a => a.hidden);
const drawn = (s: Skill) => s.agents.filter(a => !a.hidden);
/** what stands in a box: whose change it is, its place in the drawing says */
export const label = (r: Res) => (r.kind === "change" || r.kind === "log") && r.name.includes(": ") ? (t => t.charAt(0).toUpperCase() + t.slice(1))(r.name.split(": ").pop()!) : r.name;
/** its helpers work on another model than it does: in words, else "" */
export const helpersOf = (a: Agent) => a.hands && a.helpers && a.helpers !== a.model ? `helpers: ${modelName(a.helpers)}` : "";
/** which model works here, in words */
export const modelOf = (a: Agent) => a.kind === "tool" ? a.made_with ? a.made_with : "Tool: code, no model" : modelName(a.model);
export const makerOf = (s: Skill, id: string) => s.agents.find(a => a.steps.some(k => k.gives.includes(id)));
export const givesOf = (a: Agent) => a.steps.flatMap(k => k.gives);
/** what a step reads: its own, else the agent's; and all that any step of an agent reads */
export const stepReads = (a: Agent, k: Step) => k.reads?.length ? k.reads : a.reads;
export const readsOf = (a: Agent) => a.steps.length ? [...new Set(a.steps.flatMap(k => stepReads(a, k)))] : a.reads;

// ---------- what a run says about an agent ----------
const NONE: RunStep = { state: "todo", mode: "", now: "", progress: 0, credits: 0, seconds: 0, error: "", waits: null, expected: null, over: "" };
export const stepsOf = (r: Run, a: Agent) => a.steps.map((_, i) => r.steps[`${a.id}.${i}`] ?? NONE);
export const resState = (r: Run, id: string): RunRes => r.resources[id] ?? { state: "empty", v: 0, notes: [] };
/** one word for the whole box, from its steps */
export function stateOf(r: Run, a: Agent) {
  const S = stepsOf(r, a), any = (x: string) => S.some(s => s.state === x), w = S.find(s => s.state === "waits")?.waits;
  return any("failed") ? "failed" : w?.for === "question" || (w && requestOf(r, w)?.to === "you") ? "asked" : w?.for === "hold" ? "held" : any("working") ? "working" : givesOf(a).some(g => resState(r, g).state === "approval") ? "ask" : w ? "waits" : any("check") ? "check" : S.length && S.every(s => s.state === "done" || s.state === "left") ? any("left") ? "left" : S.every(s => s.unused) ? a.helps?.length ? "idle" : "unused" : "done" : "idle";
}
/** the list of those inside a step; on a video with what each did. Who reads the notes, and who does all of it again, stand there only when they were called */
export function insideOf(k: Step, did?: Record<string, Did>, over = false, given?: Assigned) {
  const box = make("div", "inside"), n = (c: number, t: string) => `${c} ${t}${c === 1 ? "" : "s"}`;
  const row = (id: string, title: string, role: string, model: string, works: string, d?: Did) => {
    const x = make("div", "inr"), top = make("div", "int"); x.dataset.who = id; top.append(make("b", "", title)); if (["manager", "reviewer"].includes(role) && title.toLowerCase() !== role) top.append(make("small", "", role)); top.append(make("small", "model", d?.models.length ? d.models.map(modelName).join(", ") : modelName(model))); x.append(top); if (works) x.append(make("div", "inw", works));
    if (d) x.append(make("small", "", [n(d.calls, "call"), credits(d.credits), d.back ? `sent back ${n(d.back, "time")}` : ""].filter(Boolean).join(" · "))); else if (did && given && (!chosenIn(given) || role === "worker" && !given.workers.includes(id))) x.append(make("small", "", "not assigned")); else if (did && over) x.append(make("small", "", "not called")); box.append(x);
  };
  if (did && given) { const L = (k.inside ?? []).filter(w => w.role === "worker"); box.append(make("div", "faint", `${L.filter(w => given.workers.includes(w.id)).length} of ${L.length} workers assigned`)); }
  for (const w of k.inside ?? []) row(w.id, w.title, w.role, w.model, w.works, did?.[w.id]);
  for (const [id, t] of [["seat", "Reads notes"], ["whole", "Does all of it again"]]) if (did?.[id] && !k.inside?.some(w => w.id === id)) row(id, t, "", "", "", did[id]);
  return box;
}
const chosenIn = (x?: Assigned) => !!x && (!!x.part || x.workers.length > 0);

// ---------- agents of one work: a stack ----------
/** the agents of one work, one for each type or style of it; drawn as one box at the place of the first */
export type Stack = { id: string; name: string; agents: Agent[] };
export const stacksOf = (s: Skill): Stack[] => { const M = new Map<string, Agent[]>(); for (const a of s.agents) if (a.work) M.set(a.work, [...M.get(a.work) ?? [], a]); return [...M].filter(([, L]) => L.length > 1).map(([name, agents]) => ({ id: `stack ${name}`, name, agents })); };
export const stackOf = (s: Skill, id: string) => stacksOf(s).find(k => k.id === id || k.agents.some(a => a.id === id));
/** how many of a stack were assigned in this video; null: nothing is known about it */
export const assignedOf = (r: Run, k: Stack) => k.agents.some(a => r.assigned?.[a.id]) ? k.agents.filter(a => chosenIn(r.assigned?.[a.id])).length : null;
/** one word for the whole stack, in the order in which a box says its own; who was not assigned says nothing */
function stackState(r: Run, k: Stack) {
  const L = k.agents.filter(a => !r.assigned?.[a.id] || chosenIn(r.assigned[a.id])).map(a => stateOf(r, a)); return ["failed", "asked", "held", "working", "ask", "waits", "check"].find(x => L.includes(x)) ?? (L.every(x => x === "done" || x === "left") ? L.includes("done") ? "done" : "left" : "idle");
}
/** the agents of a stack, one row each; on a video for what each was assigned and what it cost */
export function stackRows(k: Stack, go: (id: string) => void, r?: Run) {
  const box = make("div", "inside"), n = r ? assignedOf(r, k) : null; if (n !== null) box.append(make("div", "faint", `${n} of ${k.agents.length} agents assigned`));
  for (const a of k.agents) {
    const x = make("button", "inr go"), top = make("div", "int"), g = r?.assigned?.[a.id], c = r ? spentOf(r, a) : 0; x.dataset.go = a.id; x.onclick = () => go(a.id); top.append(make("b", "", a.name), make("small", "model", a.kind === "tool" ? "Tool" : modelName(a.model))); x.append(top);
    const t = !r ? "" : g && !chosenIn(g) ? ["not assigned", c ? credits(c) : ""].filter(Boolean).join(" · ") : [g?.part, c ? credits(c) : ""].filter(Boolean).join(" · "); if (t) x.append(make("small", "", t)); box.append(x);
  } return box;
}
const requestOf = (r: Run, w: RunStep["waits"]) => w?.for === "request" ? r.requests?.find(q => q.id === w.id) : undefined;
/** whose step it is: "<agent>.<n>" */
export const whose = (step: string) => step.replace(/\.\d+$/, "");
export const questionsOf = (r: Run, a: Agent) => (r.questions ?? []).filter(q => whose(q.step) === a.id);
/** switched off in this video: a stop, a request to the user, a reviewer, a kind of question */
export const offIn = (r: Run, key: string) => !!r.off?.includes(key);
export const AGENT_SAYS: Record<string, string> = { idle: "waiting", working: "working", ask: "waits for your approval", done: "done", check: "to adjust", failed: "stopped", asked: "asks you", held: "at the ceiling", waits: "waits for an answer", left: "left out", unused: "not used" };
/** the state of an agent in words, with what it asks for */
export function wordOf(s: Skill, r: Run, a: Agent) {
  if (a.rests) return "not used yet"; if (isUpdate(a)) { const u = stepsOf(r, a)[0]; return u.off && u.state !== "working" ? "off for now" : u.state === "working" ? u.now ? `updating: ${u.now}` : "updating" : u.state === "failed" ? "stopped" : u.due?.length ? `${u.due.length} not updated` : u.unused ? "after the video" : "up to date"; } if (a.helps?.length && stateOf(r, a) === "idle") return r.state === "finished" ? "was not needed" : "when it is sent";
  const st = stateOf(r, a), S = stepsOf(r, a), w = S.find(k => k.state === "working"), q = requestOf(r, S.find(k => k.state === "waits")?.waits ?? null);
  return st === "working" && w?.mode === "note" ? "works on your note" : st === "working" && w?.mode === "adjust" ? "adjusts, keeps its work" : st === "working" && w?.mode === "request" ? "answers a request" : st === "waits" && q ? `asks ${resOf(s, q.on)?.name ?? ""}` : offIn(r, a.id) && ["idle", "done"].includes(st) ? "switched off" : AGENT_SAYS[st];
}
/** the same in the row of names, where there is little room */
const SHORT: Record<string, string> = { ...AGENT_SAYS, ask: "waits for you" };
export const RES_SAYS: Record<string, string> = { empty: "not made yet", making: "being made", approval: "waits for your approval", give: "waits for you to give it", ready: "ready", check: "to be adjusted" };
export const spentOf = (r: Run, a: Agent) => stepsOf(r, a).reduce((n, s) => n + (s.credits || 0), 0);
export const expectedOf = (r: Run, a: Agent) => { const L = stepsOf(r, a).map(k => k.expected).filter(e => !!e); return L.length ? L.reduce((n, e) => n + e!.credits, 0) : null; };
export const overOf = (r: Run, a: Agent) => { const L = stepsOf(r, a).map(k => k.over); return L.includes("stop") ? "stop" : L.includes("warn") ? "warn" : ""; };
/** everything that waits for the user, by its box in the drawing */
export const waiting = (r: Run) => [...new Set(r.now.waits.map(x => x.on))];

// ---------- the lines ----------
type Box = { x: number; y: number; w: number; h: number };      // left, middle height, width, height
type P = [number, number];
type Seg = { a: P; b: P; from: string; kind: string };
export type Wire = { from: string; to: string; kind: string; a: string; b: string; step?: number; turn?: number; all?: Wire[]; free?: boolean };      // from and to: the ids; a and b: the drawn boxes (a gate stands for its resource); all: the lines this one stands for, at a stack; free: it may leave and enter a box above and below too
export const CARD = 172, PILL = 150, TALL = 28;
const GAP = 5;

export function wiresOf(s: Skill): Wire[] {
  const seats = ofSeats(s), A = drawn(s), has = new Set([...s.resources, ...A].map(x => x.id)), out = (id: string) => resOf(s, id)?.gate ? `gate ${id}` : id, W: Wire[] = [];
  const seen = (g: string) => ["change", "sound"].includes(resOf(s, g)?.kind ?? "") && !A.some(a => readsOf(a).includes(g));      // it is for the user: nobody reads it
  for (const a of A) a.steps.forEach((k, i) => { for (const g of k.gives) W.push(seats ? { from: a.id, to: g, kind: seen(g) ? "out" : "", a: a.id, b: g, step: i, free: true } : { from: k.after ?? a.id, to: g, kind: "", a: k.after ? out(k.after) : a.id, b: g, step: i }); });
  for (const r of s.resources) { if (r.gate) W.push({ from: r.id, to: r.id, kind: "gate", a: r.id, b: `gate ${r.id}` }); if (r.asked_by) W.push({ from: r.asked_by, to: r.id, kind: "give", a: out(r.asked_by), b: r.id }); }
  for (const a of A) for (const r of readsOf(a)) W.push({ from: r, to: a.id, kind: a.kind === "crew" ? "crew" : a.waits?.includes(r) ? "wait" : "", a: out(r), b: a.id, free: seats && !resOf(s, r)?.gate });
  for (const a of A) for (const h of a.helps ?? []) W.push({ from: h, to: a.id, kind: "help", a: h, b: a.id, free: true });
  if (!seats) for (const b of s.back) W.push({ from: b.from, to: b.to, kind: "back", a: b.from, b: b.to });
  return W.filter(w => has.has(w.from) && has.has(w.to));
}
/** the lines of the agents in a stack go to and from the stack, each once */
function gathered(W: Wire[], K: Stack[]): Wire[] {
  const at = new Map(K.flatMap(k => k.agents.map(a => [a.id, k.id] as [string, string]))), out: Wire[] = [], seen = new Map<string, Wire>(); if (!K.length) return W;
  for (const w of W) {
    const a = at.get(w.a) ?? w.a, b = at.get(w.b) ?? w.b; if (a === w.a && b === w.b) { out.push(w); continue; } if (a === b) continue; const k = `${a}|${b}|${w.kind === "back"}`, old = seen.get(k);
    if (old) { old.all!.push(w); if (old.kind !== w.kind) old.kind = ""; } else { const n = { ...w, from: a === w.a ? w.from : a, to: b === w.b ? w.to : b, a, b, all: [w] }; seen.set(k, n); out.push(n); }
  } return out;
}
const through = (p: P, q: P, r: number[]) => Math.max(p[0], q[0]) > r[0] && Math.min(p[0], q[0]) < r[2] && Math.max(p[1], q[1]) > r[1] && Math.min(p[1], q[1]) < r[3];
/** what a way costs: through a box is the worst, then along another line, then over one, then corners and length */
function cost(L: P[], from: string, kind: string, rects: number[][], done: Seg[]) {
  let c = 0;
  for (let i = 1; i < L.length; i++) {
    const p = L[i - 1], q = L[i], flat = p[1] === q[1]; c += (Math.abs(p[0] - q[0]) + Math.abs(p[1] - q[1])) * 0.2 + 8; if (p[0] === q[0] && p[1] === q[1]) continue;
    for (const r of rects) if (through(p, q, r)) c += 5000;
    for (const s of done) {
      if (s.from === from && s.kind === kind) continue; const f2 = s.a[1] === s.b[1];
      if (flat === f2) { const k = flat ? 1 : 0, l = 1 - k; if (Math.abs(p[k] - s.a[k]) < 6) { const o = Math.min(Math.max(p[l], q[l]), Math.max(s.a[l], s.b[l])) - Math.max(Math.min(p[l], q[l]), Math.min(s.a[l], s.b[l])); if (o > 0) c += 200 + o; } }
      else { const h = flat ? [p, q] : [s.a, s.b], v = flat ? [s.a, s.b] : [p, q]; if (v[0][0] > Math.min(h[0][0], h[1][0]) && v[0][0] < Math.max(h[0][0], h[1][0]) && h[0][1] > Math.min(v[0][1], v[1][1]) && h[0][1] < Math.max(v[0][1], v[1][1])) c += 25; }
    }
  } return c;
}
/** the way of every line, in corners. BOX: where everything stands */
export function route(W: Wire[], BOX: Record<string, Box>): Map<Wire, P[]> {
  const ways = new Map<Wire, P[]>(), done: Seg[] = [], ids = Object.keys(BOX), rect = (b: Box, g: number) => [b.x - g, b.y - b.h / 2 - g, b.x + b.w + g, b.y + b.h / 2 + g];
  const ins = new Map<string, Wire[]>(), outs = new Map<string, number>(), port = new Map<Wire, number>();
  for (const w of W) { if (w.kind === "back" || w.kind === "gate") continue; (ins.get(w.b) ?? ins.set(w.b, []).get(w.b)!).push(w); outs.set(w.a, (outs.get(w.a) ?? 0) + 1); }
  for (const [id, L] of ins) {      // each line into a box has its own height, straight from where it comes when it can be
    const b = BOX[id], lo = b.y - b.h / 2 + 7, hi = b.y + b.h / 2 - 7; if (L.length === 1) { const y = BOX[L[0].a].y; port.set(L[0], y > lo && y < hi && b.h > 40 ? y : b.y); continue; }
    L.sort((p, q) => BOX[p.a].y - BOX[q.a].y || BOX[q.a].x - BOX[p.a].x); const gap = Math.min(9, (hi - lo) / (L.length - 1)), Y = L.map(w => Math.max(lo, Math.min(hi, BOX[w.a].y)));
    for (let i = 1; i < Y.length; i++) Y[i] = Math.max(Y[i], Y[i - 1] + gap); if (Y[Y.length - 1] > hi) { Y[Y.length - 1] = hi; for (let i = Y.length - 2; i >= 0; i--) Y[i] = Math.min(Y[i], Y[i + 1] - gap); }
    L.forEach((w, i) => port.set(w, Y[i]));
  }
  const rails = [...new Set(ids.flatMap(i => { const b = BOX[i]; return [b.y - b.h / 2 - 12, b.y + b.h / 2 + 14, b.y - b.h / 2 - 20, b.y + b.h / 2 + 22]; }).map(Math.round))];
  const far = (w: Wire) => Math.abs(BOX[w.a].y - (port.get(w) ?? BOX[w.b].y)) + (w.kind === "back" ? 1e5 : 0) + Math.abs(BOX[w.b].x - BOX[w.a].x) / 1000;
  for (const w of [...W].sort((p, q) => far(p) - far(q))) {
    const s = BOX[w.a], t = BOX[w.b], rects = ids.map(i => rect(BOX[i], i === w.a || i === w.b ? -0.5 : GAP)); let best: P[] = [], least = Infinity;
    const at = (L: P[], more = 0) => { const c = cost(L, w.a, w.kind, rects, done) + more; if (c < least) { least = c; best = L; } };
    if (w.kind === "gate") at([[s.x + s.w, s.y], [t.x, t.y]]);
    else if (w.kind === "back") {
      const x1 = s.x + s.w / 2, x2 = t.x + t.w / 2;
      for (const y of rails) for (const d of [0, 24, -24]) for (const e of [0, 24, -24]) { const up1 = y < s.y, up2 = y < t.y, y1 = up1 ? s.y - s.h / 2 : s.y + s.h / 2, y2 = up2 ? t.y - t.h / 2 : t.y + t.h / 2; if ((up1 ? y1 - y : y - y1) < 10 || (up2 ? y2 - y : y - y2) < 10) continue; at([[x1 + d, y1], [x1 + d, y], [x2 + e, y], [x2 + e, y2]], Math.abs(d) + Math.abs(e)); }
    } else {
      const x1 = s.x + s.w, y1 = s.y, x2 = t.x, y2 = port.get(w) ?? t.y, m = w.kind ? 28 : 14, wide = x2 - x1;
      if (wide >= m + 10) {
        if (y1 === y2) at([[x1, y1], [x2, y2]]);
        else {
          const want = wide < 70 ? Math.max(x1 + m, x1 + wide / 2) : (outs.get(w.a) ?? 1) > 1 && (ins.get(w.b)?.length ?? 1) < 2 ? x1 + Math.max(m, 20) : x2 - 20, X = new Set([Math.round(want)]);
          for (let k = 0; k < 9; k++) { X.add(Math.round(x1 + m + 7 * k)); X.add(Math.round(x2 - 11 - 7 * k)); } if (wide > 150) for (const i of ids) { const b = BOX[i]; X.add(Math.round(b.x - 12)); X.add(Math.round(b.x + b.w + 12)); }
          for (const x of X) if (x >= x1 + m - 1 && x <= x2 - 10) at([[x1, y1], [x, y1], [x, y2], [x2, y2]], Math.abs(x - want) * 0.3);
        }
      }
      if (w.free) {      // up and down as well: a change hangs at its agent, a log comes from its row into another one
        const sx = s.x + s.w / 2, tx = t.x + t.w / 2, up = t.y < s.y, off = (b: Box, u: boolean) => u ? b.y - b.h / 2 : b.y + b.h / 2;
        const l = Math.max(s.x, t.x), r = Math.min(s.x + s.w, t.x + t.w); if (w.kind === "help" && r - l > 24) { const x = Math.round((l + r) / 2); at([[x, off(s, up)], [x, off(t, !up)]], -60); }
        else if (Math.abs(sx - tx) < 3) at([[sx, off(s, up)], [sx, off(t, !up)]], -60);
        else if (Math.abs(t.y - s.y) > (s.h + t.h) / 2 + 10) {
          if (x2 > sx + 24) at([[sx, off(s, up)], [sx, y2], [x2, y2]]); if (tx > x1 + 14) at([[x1, y1], [tx, y1], [tx, off(t, !up)]]);
          for (const y of rails) for (const v of [true, false]) if (v ? y < off(s, true) - 9 && y < off(t, true) - 11 : y > off(s, false) + 9 && y > off(t, false) + 11) at([[sx, off(s, v)], [sx, y], [tx, y], [tx, off(t, v)]], 20);
        }
      }
      if (least > 4000) for (const y of rails) for (const a of [m, m + 7, m + 14, m + 21]) for (const b of [12, 19, 26, 33]) at([[x1, y1], [x1 + a, y1], [x1 + a, y], [x2 - b, y], [x2 - b, y2], [x2, y2]], a + b);
    }
    ways.set(w, best); for (let i = 1; i < best.length; i++) done.push({ a: best[i - 1], b: best[i], from: w.a, kind: w.kind });
  }
  return ways;
}

// ---------- the signs on the lines, and the legend ----------
const NS = "http://www.w3.org/2000/svg";
const svg = (t: string, a: Record<string, string | number>) => { const e = document.createElementNS(NS, t); for (const k in a) e.setAttribute(k, String(a[k])); return e; };
const mark = (k: string, x: number, y: number) => k === "crew" ? [svg("path", { class: "mks", d: `M${x - 6} ${y}l10 -6M${x - 6} ${y}l10 6` })] : k === "wait" ? [svg("circle", { class: "mk ring", cx: x, cy: y, r: 4.5 })] : k === "give" ? [svg("circle", { class: "mk", cx: x, cy: y, r: 6 }), svg("path", { class: "mks", d: `M${x - 3} ${y}h6M${x} ${y - 3}v6` })] : [];
/** where a line carries its sign: at its beginning; a line that waits, in the middle of its longest piece */
function signAt(k: string, L: P[]): P { if (k !== "wait") return [L[0][0] + 14, L[0][1]]; let b = 1; const far = (i: number) => Math.abs(L[i][0] - L[i - 1][0]) + Math.abs(L[i][1] - L[i - 1][1]); for (let i = 2; i < L.length; i++) if (far(i) > far(b)) b = i; return [(L[b][0] + L[b - 1][0]) / 2, (L[b][1] + L[b - 1][1]) / 2]; }
/** an arrow tip at p, for a line that comes from q */
const tip = ([x, y]: P, [a, b]: P) => a === x ? b < y ? `M${x - 4} ${y - 7}l4 7 4-7z` : `M${x - 4} ${y + 7}l4-7 4 7z` : a < x ? `M${x - 7} ${y - 4}l7 4-7 4z` : `M${x + 7} ${y - 4}l-7 4 7 4z`;
const LOOKS: Record<string, string> = { wait: " waitl", out: " outl", help: " helpl" };
/** a small sample of a line, for the legend and the Link menu */
export function sample(k: string) { const s = svg("svg", { width: 46, height: 14, class: "sample" }); s.append(svg("path", { class: k === "back" ? "wire back on" : `wire live${LOOKS[k] ?? ""}`, d: "M2 7H44" }), svg("path", { class: k === "back" ? "ah on" : `ah live${LOOKS[k] ?? ""}`, d: k === "back" ? "M9 3L2 7l7 4z" : "M37 3l7 4-7 4z" }), ...(k === "help" ? [svg("path", { class: "ah live helpl", d: "M9 3L2 7l7 4z" })] : []), ...mark(k, 18, 7)); return s; }
export function legend(s?: Skill | null) {
  const box = make("div", "legend"), row = (a: Element, t: string) => { const d = make("div"); d.append(a, make("span", "", t)); box.append(d); };
  if (s && ofSeats(s)) { for (const [k, t] of s.agents.some(a => a.helps?.length) ? [...SEATS, HELP] : SEATS) row(sample(k), t); row(make("span", "gate"), "your yes"); return box; }
  for (const [k, t] of KINDS) row(sample(k), t); row(make("span", "gate"), "stops for your approval"); row(make("span", "pill"), "made"); row(make("span", "pill variable"), "variable: you give it"); return box;
}

/** a box that is seen or heard, and one that holds words for models */
const looksOf = (r: Res) => (["change", "sound"].includes(r.kind) || r.kind === "video" && r.type === "made" ? " seen" : r.kind === "log" ? " log" : "") + (r.holds?.length ? " tall" : "");
/** the small marks of an agent: ? it asked something (filled: it waits for the answer), ! above the expected credits */
function flags(e: HTMLElement, r: Run | null, a: Agent) {
  const Q = r ? questionsOf(r, a).filter(q => q.state === "open" || q.state === "guess") : [], o = r ? overOf(r, a) : "", k = `${Q.map(q => q.id + q.state)}|${o}`; if (e.dataset.k === k) return; e.dataset.k = k; e.replaceChildren();
  if (Q.length) { const m = make("span", `q${Q.some(q => q.state === "open") ? " open" : ""}`, "?"); m.title = Q.map(q => q.text).join("\n"); e.append(m); } if (o) { const m = make("span", `o over-${o}`, "!"); m.title = o === "stop" ? "At the ceiling" : "Above the expected credits"; e.append(m); }
}

// ---------- the drawing ----------
export class Graph {
  skill: Skill | null = null; run: Run | null = null; sel = ""; wire: Wire | null = null; linkFrom = ""; linking = false;
  pan = { x: 0, y: 0 }; scale = 1; BOX: Record<string, Box> = {}; ways = new Map<Wire, P[]>();
  /** what the page does: a thing or a line was clicked; a box was dragged to a new place */
  onPick: (id: string, wire: Wire | null) => void = () => {}; onMoved: (id: string, x: number, y: number) => void = () => {}; onPan: () => void = () => {};
  private canvas = make("div", "canvas"); private cards = new Map<string, HTMLElement>(); private lines = new Map<Wire, { path: Element; head: Element | null; marks: Element[] }>(); private row = make("div", "names"); private chips = new Map<string, HTMLElement>(); private named = ""; private sight = ""; private later = 0; private held: string[] = []; private K: Stack[] = [];
  /** agents of one work as one box; not while a line is being drawn: a line goes to an agent */
  stacked = true; private drawn = true;
  /** nothing is moved by hand: a drag moves the whole drawing */
  fixed = false;
  private folded() { return this.stacked && !this.linking; }
  /** the drawn box a thing stands in: its own, or its stack */
  boxOf(id: string) { return this.K.find(k => k.agents.some(a => a.id === id))?.id ?? id; }
  /** what is moved with a box: a whole stack goes together */
  private with(id: string) { const s = this.skill!; return (this.K.find(k => k.id === id)?.agents ?? [agentOf(s, id) ?? resOf(s, id)]).filter(x => !!x) as (Agent | Res)[]; }
  private view: HTMLElement; private mini: HTMLElement; private edit: boolean;
  constructor(view: HTMLElement, mini: HTMLElement, edit: boolean) { this.view = view; this.mini = mini; this.edit = edit; view.append(this.canvas); this.hands(); this.bar(); }

  // ---------- the row of names above the drawing: every agent, its state, and which of them are in sight below ----------
  private bar() {
    const more = (way: number, t: string, label: string) => { const b = make("button", "more", t); b.setAttribute("aria-label", label); b.onclick = () => { const r = this.row, L = [...this.chips.values()], c = way > 0 ? L.find(e => e.offsetLeft + e.offsetWidth > r.scrollLeft + r.clientWidth + 1) : L.reverse().find(e => e.offsetLeft < r.scrollLeft - 1); if (c) r.scrollLeft = way > 0 ? c.offsetLeft : c.offsetLeft + c.offsetWidth - r.clientWidth; }; return b; };
    this.mini.append(more(-1, "‹", "Agents before"), this.row, more(1, "›", "Agents after")); this.row.addEventListener("scroll", () => this.whole()); new ResizeObserver(() => { this.room(); this.near(true); }).observe(this.mini);
    this.mini.addEventListener("wheel", e => { e.preventDefault(); this.row.scrollLeft += e.deltaY || e.deltaX; }, { passive: false });
    this.row.addEventListener("click", e => { const id = (e.target as HTMLElement).closest<HTMLElement>(".an")?.dataset.agent; if (!id) return; this.onPick(id, null); this.show(id, true); this.onPan(); });
  }
  /** the names, from left to right as the agents stand on the drawing */
  private names() {
    const L = [...(this.skill ? drawn(this.skill) : []).filter(a => this.boxOf(a.id) === a.id), ...this.K.map(k => ({ id: k.id, name: k.name, x: k.agents[0].x, y: k.agents[0].y }))].sort((a, b) => a.x - b.x || a.y - b.y), k = JSON.stringify(L.map(a => [a.id, a.name])); if (k === this.named) return; this.named = k; this.chips.clear(); this.sight = "";
    this.row.replaceChildren(...L.map(a => { const b = make("button", "an"); b.dataset.agent = a.id; if (!this.edit) b.append(make("i")); b.append(make("span", "", a.name)); if (!this.edit) b.append(make("small"), make("b", "fl"), make("em")); this.chips.set(a.id, b); return b; }));
  }
  /** what the run says of each: an agent whose input the owner still has to give waits for him too */
  private states() {
    const s = this.skill!, r = this.edit ? null : this.run;
    for (const a of s.agents) {
      const c = this.chips.get(a.id); if (!c) continue; let st = r ? stateOf(r, a) : ""; if (r && st === "idle" && readsOf(a).some(x => resState(r, x).state === "give" && !resState(r, x).v)) st = "ask"; const out = this.edit ? !!a.off : !!r && offIn(r, a.id); c.className = `an${st ? ` s-${st}` : ""}${out ? " out" : ""}${this.sel === a.id ? " sel" : ""}`; if (this.edit) continue;
      const w = r && stepsOf(r, a).find(k => k.state === "working"), n = w ? Math.round(100 * w.progress) : 0; const say = r && (["waits"].includes(st) || st === "idle" && !!a.helps?.length || a.rests || out || w?.mode === "request") ? wordOf(s, r, a) : SHORT[st] ?? ""; c.querySelector("small")!.textContent = say + (n ? ` ${n}%` : ""); c.querySelector("em")!.style.width = `${n}%`; c.title = say; flags(c.querySelector<HTMLElement>(".fl")!, r, a);
    }
    for (const k of this.K) {
      const c = this.chips.get(k.id); if (!c) continue; const st = r ? stackState(r, k) : "", out = k.agents.every(a => this.edit ? !!a.off : !!r && offIn(r, a.id)); c.className = `an${st ? ` s-${st}` : ""}${out ? " out" : ""}${this.boxOf(this.sel) === k.id ? " sel" : ""}`; if (this.edit) continue;
      const w = r && k.agents.flatMap(a => stepsOf(r, a)).filter(x => x.state === "working").map(x => x.progress), n = w?.length ? Math.round(100 * w.reduce((a, b) => a + b, 0) / w.length) : 0, say = SHORT[st] ?? ""; c.querySelector("small")!.textContent = say + (n ? ` ${n}%` : ""); c.querySelector("em")!.style.width = `${n}%`; c.title = say;
    } this.room();
  }
  /** the state words of all when there is room, else only of those where something happens; then the row scrolls */
  private room() { const m = this.mini, r = this.row, at = r.scrollLeft; if (!r.clientWidth) return; m.classList.remove("tight", "over"); for (const c of ["tight", "over"]) if (r.scrollWidth > r.clientWidth) m.classList.add(c); r.scrollLeft = at; this.whole(); }
  /** a name stands there whole or not at all */
  private whole() { const r = this.row, l = r.scrollLeft, w = r.clientWidth, [a, b] = this.mini.querySelectorAll<HTMLButtonElement>(".more"); a.disabled = b.disabled = true; for (const c of this.chips.values()) { const before = c.offsetLeft < l - 1, after = c.offsetLeft + c.offsetWidth > l + w + 1; c.classList.toggle("off", before || after); if (before) a.disabled = false; if (after) b.disabled = false; } }
  /** marks the agents that are in sight below; the row goes along when others come into sight */
  private near(again = false) {
    const k = this.scale, vw = this.view.clientWidth, vh = this.view.clientHeight, on: HTMLElement[] = []; let ids = "";
    for (const [id, c] of this.chips) { const b = this.BOX[id], x = b ? (b.x + b.w / 2) * k + this.pan.x : -1, y = b ? b.y * k + this.pan.y : -1, h = x > 0 && x < vw && y > 0 && y < vh; c.classList.toggle("here", h); if (h) { on.push(c); ids += `${id} `; } }
    if (ids !== this.sight || again) { this.sight = ids; this.bring(on); }
  }
  private bring(L: HTMLElement[]) { const r = this.row; if (!L.length) return; const a = L[0].offsetLeft, b = L[L.length - 1].offsetLeft + L[L.length - 1].offsetWidth; if (b - a > r.clientWidth || a < r.scrollLeft) r.scrollLeft = a; else if (b > r.scrollLeft + r.clientWidth) r.scrollLeft = b - r.clientWidth; this.whole(); }

  set(s: Skill | null) {
    if (s) for (const h of this.held) { const a = this.skill && (agentOf(this.skill, h) ?? resOf(this.skill, h)), b = agentOf(s, h) ?? resOf(s, h); if (a && b) { b.x = a.x; b.y = a.y; } }      // what is being dragged stays under the hand
    this.skill = s; if (this.sel && s && !agentOf(s, this.sel) && !resOf(s, this.sel) && !stacksOf(s).some(k => k.id === this.sel)) this.sel = ""; this.draw();
  }
  /** all of it, from the skill */
  draw() {
    const s = this.skill, c = this.canvas; c.replaceChildren(); this.cards.clear(); this.lines.clear(); this.BOX = {}; this.ways.clear(); this.drawn = this.folded(); this.K = s && this.drawn ? stacksOf(s) : []; this.names(); if (!s) { this.frame(); return; }
    const lines = svg("svg", { class: "wires" }); c.append(lines);
    for (const k of this.K) {
      const e = make("div", "card stack"), { x, y } = k.agents[0]; e.dataset.id = k.id; e.append(make("div", "ct cut", k.name), make("div", "mb", `${k.agents.length} agents`)); if (!this.edit) { const f = make("div", "cf"); f.append(make("span", "st"), make("span", "cr")); e.append(f, make("div", "bar")); }
      c.append(e); this.cards.set(k.id, e); const h = e.offsetHeight; e.style.left = `${x}px`; e.style.top = `${y - h / 2}px`; this.BOX[k.id] = { x, y, w: CARD, h };
    }
    for (const a of drawn(s)) {
      if (this.boxOf(a.id) !== a.id) continue;
      const e = make("div", `card ${a.kind}`), top = make("div", "ct cut", a.name), what = a.wants ? a.rests ? `${a.wants}, not used until you have it` : a.wants : a.kind === "tool" ? modelOf(a) : modelName(a.model) + (a.kind === "crew" ? ` · crew${a.crew?.size ? `, ${a.crew.size}` : ""}` : "") + (helpersOf(a) ? ` · ${helpersOf(a)}` : "") + (a.named_in && this.edit ? " · only when named" : ""), list = make("ol"); let n = 0; e.dataset.id = a.id; e.title = "";
      a.steps.forEach((k, i) => { if (k.after) list.append(make("li", "after", "after your approval")); if (k.reads?.length && i) list.append(make("li", "after", `reads ${k.reads.map(x => resOf(s, x)?.name ?? x).join(", ")}`)); for (const w of k.works) { const li = make("li", "", w) as HTMLLIElement; li.value = ++n; li.dataset.step = String(i); li.dataset.work = w; list.append(li); } });
      const more = !!a.wants || !!a.made_with || !!helpersOf(a), mb = make("div", `mb${this.edit && !more ? " cut" : ""}`, this.edit ? what : ""); if (!this.edit) { const w = make("span", more ? "" : "cut", what); w.title = what; mb.append(w, make("span", "ex")); } e.append(top, mb, list); if (!this.edit) { e.append(make("div", "flags")); const f = make("div", "cf"); f.append(make("span", "st"), make("span", "cr")); e.append(f, make("div", "bar")); }
      c.append(e); this.cards.set(a.id, e); const h = e.offsetHeight; e.style.left = `${a.x}px`; e.style.top = `${a.y - h / 2}px`; this.BOX[a.id] = { x: a.x, y: a.y, w: CARD, h };
    }
    for (const r of s.resources) {
      const e = make("div", `pill ${r.type}${looksOf(r)}`), h = TALL + (r.holds?.length ? 6 + 14 * r.holds.length : 0); e.dataset.id = r.id; e.append(make("i"), make("span", "n", label(r)), make("span", "v")); if (r.holds?.length) { const l = make("div", "holds"); for (const t of r.holds) l.append(make("div", "", t)); e.append(l); e.style.height = `${h}px`; } e.style.left = `${r.x}px`; e.style.top = `${r.y - h / 2}px`; e.title = r.name; c.append(e); this.cards.set(r.id, e); this.BOX[r.id] = { x: r.x, y: r.y, w: PILL, h };
      if (r.gate) { const g = make("div", "gate"), x = r.x + PILL + 30; g.dataset.id = r.id; g.title = "Stops for your approval"; g.style.left = `${x}px`; g.style.top = `${r.y}px`; c.append(g); this.cards.set(`gate ${r.id}`, g); this.BOX[`gate ${r.id}`] = { x: x - 13, y: r.y, w: 26, h: 26 }; }
    }
    const W = gathered(wiresOf(s), this.K); this.ways = route(W, this.BOX);
    for (const w of [...W].sort((p, q) => Number(q.kind === "back") - Number(p.kind === "back"))) {
      const L = this.ways.get(w)!, [x, y] = L[L.length - 1], [px, py] = L[L.length - 2] ?? L[0], d = "M" + L.map(p => p.join(" ")).join("L"); if (this.edit && !this.fixed && w.kind !== "gate" && !w.all) { const hit = svg("path", { class: "hit", d }); (hit as any).wire = w; lines.append(hit); }
      const path = svg("path", { d }), head = w.kind === "gate" ? null : svg("path", { d: w.kind === "help" ? tip([x, y], [px, py]) : px === x ? py < y ? `M${x - 4} ${y - 7}l4 7 4-7z` : `M${x - 4} ${y + 7}l4-7 4 7z` : `M${x - 7} ${y - 4}l7 4-7 4z` }), marks = w.kind === "help" ? [svg("path", { d: tip(L[0], L[1] ?? L[0]) })] : mark(w.kind, ...signAt(w.kind, L));      // it goes there and back: a tip at both ends
      lines.append(path); if (head) lines.append(head); lines.append(...marks); this.lines.set(w, { path, head, marks });
    }
    this.paint();
  }
  /** the states, without drawing anything anew */
  paint(run?: Run | null) {
    if (run !== undefined) this.run = run; const s = this.skill, r = this.run; if (!s) return; if (this.drawn !== this.folded()) { this.draw(); return; } const lit = (id: string) => this.sel === id || this.linkFrom === id ? " sel" : "";
    for (const k of this.K) {
      const e = this.cards.get(k.id)!, st = r ? stackState(r, k) : "", out = k.agents.every(a => this.edit ? !!a.off : !!r && offIn(r, a.id)); e.className = `card stack${st ? ` s-${st}` : ""}${out ? " out" : ""}${this.boxOf(this.sel) === k.id ? " sel" : ""}`; if (!r || this.edit) continue;
      const n = k.agents.reduce((m, a) => m + spentOf(r, a), 0), g = assignedOf(r, k), w = k.agents.flatMap(a => stepsOf(r, a)).filter(x => x.state === "working").map(x => x.progress); e.querySelector(".mb")!.textContent = g === null ? `${k.agents.length} agents` : `${g} of ${k.agents.length} agents`; e.querySelector(".st")!.textContent = AGENT_SAYS[st]; e.querySelector(".cr")!.textContent = n ? `${Math.round(n).toLocaleString("en")} cr` : ""; e.querySelector<HTMLElement>(".bar")!.style.width = w.length ? `${Math.round(100 * w.reduce((a, b) => a + b, 0) / w.length)}%` : "0";
    }
    for (const a of drawn(s)) {
      if (this.boxOf(a.id) !== a.id) continue;
      const e = this.cards.get(a.id)!, st = r ? stateOf(r, a) : ""; e.className = `card ${a.kind}${st ? ` s-${st}` : ""}${(this.edit ? a.off : r && offIn(r, a.id)) ? " out" : ""}${lit(a.id)}`; if (this.edit) e.title = a.off ? `Off since ${a.off.since}` : ""; if (!r || this.edit) continue;
      const S = stepsOf(r, a), w = S.find(k => k.state === "working"), n = spentOf(r, a), x = expectedOf(r, a), over = overOf(r, a); e.querySelector(".st")!.textContent = wordOf(s, r, a); const cr = e.querySelector(".cr")!; cr.textContent = n ? `${Math.round(n).toLocaleString("en")} cr` : ""; cr.className = `cr${over ? ` over-${over}` : ""}`; e.querySelector(".ex")!.textContent = !x ? "" : `exp. ${Math.round(x).toLocaleString("en")}`; flags(e.querySelector<HTMLElement>(".flags")!, r, a); e.querySelector<HTMLElement>(".bar")!.style.width = w ? `${Math.round(100 * w.progress)}%` : "0";
      for (const li of e.querySelectorAll<HTMLElement>("li[data-step]")) { const k = S[Number(li.dataset.step)]; li.className = k.unused ? "" : k.state === "working" && (!k.now || k.now === li.dataset.work || !a.steps[Number(li.dataset.step)].works.includes(k.now)) ? "now" : k.state === "done" ? "ok" : k.state === "left" ? "left" : ""; }
    }
    for (const x of s.resources) {
      const e = this.cards.get(x.id)!, q = r ? resState(r, x.id) : null; const out = this.edit ? !!x.off : !!r && offIn(r, x.id); e.className = `pill ${x.type}${looksOf(x)}${q ? ` r-${q.state}` : ""}${out && x.asked_by ? " out" : ""}${lit(x.id)}`; e.title = x.off && this.edit ? `${x.name}: off since ${x.off.since}` : x.name; e.querySelector(".v")!.textContent = q && q.v > 1 ? `v${q.v}` : "";
      const g = this.cards.get(`gate ${x.id}`); if (g) g.className = `gate${!q ? "" : q.state === "approval" ? " wait" : ["ready", "check"].includes(q.state) ? " ok" : " off"}${out ? " out" : ""}`; if (g) g.title = !out ? "Stops for your approval" : x.off && this.edit ? `Off since ${x.off.since}` : "Switched off";
    }
    for (const [w, l] of this.lines) {
      const sel = this.wire && this.wire.from === w.from && this.wire.to === w.to && this.wire.kind === w.kind && w.kind !== "gate" ? " selw" : ""; const looks = (w.all ?? [w]).map(w => { let c = " live";
      if (w.kind === "back") c = ` back${this.edit || r?.back === w.to ? " on" : ""}`;
      else if (r) {
        const from = resOf(s, w.from), to = resOf(s, w.to), a = agentOf(s, w.to), q = from ? resState(r, from.id).state : "", ok = w.kind === "help" ? !!a && ["working", "done"].includes(stateOf(r, a)) : from ? q === "ready" || (q === "give" && resState(r, from.id).v > 0) : ["ready", "approval", "check"].includes(resState(r, w.to).state);
        const hold = (w.kind === "gate" && q === "approval") || (w.kind === "give" && !!to && resState(r, to.id).state === "give") || (w.kind === "wait" && !!a && q !== "ready" && ["idle", "check"].includes(stateOf(r, a)) && readsOf(a).some(x => resState(r, x).state === "ready")); c = hold ? " hold" : ok ? " live" : "";
      } return c; }), c = [" hold", " back on", " live", " back"].find(x => looks.includes(x)) ?? "";
      const own = LOOKS[w.kind] ?? ""; l.path.setAttribute("class", `wire${c}${own}${sel}`); l.head?.setAttribute("class", `ah${c}${own}${sel}`); for (const m of l.marks) m.setAttribute("class", w.kind === "help" ? `ah${c}${own}${sel}` : `${m.tagName === "circle" ? "mk" : "mks"}${w.kind === "wait" ? " ring" : ""}${[" hold", " live"].includes(c) ? c : ""}`);
    }
    this.view.classList.toggle("link", this.linking); this.states(); this.frame();
  }
  // ---------- what is in sight ----------
  private span() { const B = Object.values(this.BOX), all = [...this.ways.values()].flat(); return B.length ? { l: Math.min(...B.map(b => b.x)), r: Math.max(...B.map(b => b.x + b.w)), t: Math.min(...B.map(b => b.y - b.h / 2), ...all.map(p => p[1])), b: Math.max(...B.map(b => b.y + b.h / 2), ...all.map(p => p[1])) } : null; }
  /** as large as the height allows; a workflow is as long as it is, so it is moved left and right */
  fit(most = 1.1, least = 0.6) { const s = this.span(), vh = this.view.clientHeight; if (!vh) return; this.scale = s ? Math.max(least, Math.min(most, (vh - 28) / (s.b - s.t))) : Math.min(1, most); this.pan.y = s ? Math.max(12 - s.t * this.scale, (vh - (s.t + s.b) * this.scale) / 2) : 0; this.clamp(); this.frame(); }
  home() { const s = this.span(); this.pan.x = s ? 16 - s.l * this.scale : 0; this.fit(...(this.edit ? [0.92, 0.7] as const : [] as const)); this.pan.x = s ? 16 - s.l * this.scale : 0; this.frame(); }
  private clamp() {
    const s = this.span(); if (!s) return; const k = this.scale, vw = this.view.clientWidth, vh = this.view.clientHeight, free = this.edit ? 160 : 16;
    if ((s.r - s.l) * k + 32 < vw && !this.edit) this.pan.x = 16 - s.l * k; else this.pan.x = Math.min(free - s.l * k, Math.max(vw - free - s.r * k, this.pan.x));
    if ((s.b - s.t) * k + 24 <= vh && !this.edit) this.pan.y = (vh - (s.t + s.b) * k) / 2; else this.pan.y = Math.min(Math.max(12, this.edit ? vh - 60 : 12) - s.t * k, Math.max(Math.min(vh - 12, this.edit ? 60 : vh - 12) - s.b * k, this.pan.y));
  }
  frame() { const { x, y } = this.pan; this.canvas.style.transform = `translate(${x}px, ${y}px) scale(${this.scale})`; this.view.style.backgroundPosition = `${x}px ${y}px`; this.near(); }
  /** brings a box into sight; middle: into the middle, as the run goes on */
  show(id: string, middle = false) {
    id = this.boxOf(id); const b = this.BOX[id]; if (!b) return; const k = this.scale, vw = this.view.clientWidth, vh = this.view.clientHeight, l = b.x * k + this.pan.x, r = l + b.w * k, t = (b.y - b.h / 2) * k + this.pan.y, u = t + b.h * k;
    if (middle || l < 20 || r > vw - 40) this.pan.x = vw / 2 - (b.x + b.w / 2) * k; if (t < 8) this.pan.y += 12 - t; else if (u > vh - 8) this.pan.y -= u - vh + 12;
    if (middle) { this.canvas.classList.add("glide"); clearTimeout(this.later); this.later = window.setTimeout(() => this.canvas.classList.remove("glide"), 350); } this.clamp(); this.frame(); const c = this.chips.get(id); if (c) this.bring([c]);
  }
  /** a free place near the middle of what is in sight */
  free(w: number, h: number) { const k = this.scale, x = Math.round((this.view.clientWidth / 2 - this.pan.x) / k - w / 2); let y = Math.round((this.view.clientHeight / 2 - this.pan.y) / k); const B = [...Object.values(this.BOX), ...this.K.flatMap(q => q.agents.map(a => ({ x: a.x, y: a.y, w: CARD, h: 90 })))]; while (B.some(b => x < b.x + b.w + 14 && x + w + 14 > b.x && Math.abs(y - b.y) < (h + b.h) / 2 + 10)) y += 20; return { x, y }; }
  /** which box is at a point of the window */
  at(x: number, y: number) { return document.elementFromPoint(x, y)?.closest<HTMLElement>(".card, .pill, .gate")?.dataset.id ?? ""; }
  private hands() {
    const v = this.view; let g: { id: string; wire: Wire | null; x: number; y: number; ox: number; oy: number; all: { id: string; x: number; y: number }[]; moved: boolean } | null = null, next = 0;
    v.addEventListener("pointerdown", e => {
      if (e.button) return; (document.activeElement as HTMLElement | null)?.blur(); const n = (e.target as HTMLElement).closest<HTMLElement>(".card, .pill, .gate"), id = n?.dataset.id ?? "", s = this.skill, all = this.edit && !this.fixed && id && s ? this.with(id).map(x => ({ id: x.id, x: x.x, y: x.y })) : [];
      g = { id, wire: (e.target as any).wire ?? null, x: e.clientX, y: e.clientY, ox: this.pan.x, oy: this.pan.y, all, moved: false }; e.preventDefault();
    });
    addEventListener("pointermove", e => {
      if (!g) return; const dx = e.clientX - g.x, dy = e.clientY - g.y; if (!g.moved && Math.hypot(dx, dy) < 4) return; g.moved = true; this.held = g.all.map(x => x.id); v.classList.add("drag"); this.canvas.classList.remove("glide");
      if (this.edit && !this.fixed && g.id && this.skill) { for (const q of g.all) { const o = agentOf(this.skill, q.id) ?? resOf(this.skill, q.id); if (o) { o.x = Math.round(q.x + dx / this.scale); o.y = Math.round(q.y + dy / this.scale); } } if (!next) next = requestAnimationFrame(() => { next = 0; this.draw(); }); }
      else { this.pan.x = g.ox + dx; this.pan.y = g.oy + dy; this.clamp(); this.frame(); this.onPan(); }
    });
    addEventListener("pointerup", () => { if (!g) return; const q = g; g = null; this.held = []; v.classList.remove("drag"); if (!q.moved) this.onPick(q.id, q.wire); else if (this.edit && !this.fixed && q.id && this.skill) { this.draw(); const s = this.skill; for (const m of q.all) { const o = agentOf(s, m.id) ?? resOf(s, m.id); if (o) this.onMoved(o.id, o.x, o.y); } } });
    addEventListener("pointercancel", () => { g = null; v.classList.remove("drag"); });
    v.addEventListener("wheel", e => { e.preventDefault(); this.canvas.classList.remove("glide"); if (e.shiftKey) this.pan.y -= e.deltaY || e.deltaX; else this.pan.x -= e.deltaY || e.deltaX; this.clamp(); this.frame(); this.onPan(); }, { passive: false });
    if (this.edit) addEventListener("resize", () => { if (v.clientHeight) this.fit(0.92, 0.7); });
    let w = 0, h = 0; new ResizeObserver(() => { const a = v.clientWidth, b = v.clientHeight; if (a === w && b === h) return; const first = !h; w = a; h = b; if (!b) return; if (first) { if (Object.values(this.BOX).some(q => !q.h)) this.draw(); this.home(); }      /* drawn while the page was hidden: nothing had a height */ else if (this.edit) this.frame(); else this.fit(); }).observe(v);
  }
}
