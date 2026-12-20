// The editing page's panel under the preview: the agents of the skill this video is made with, in one row in the order of the links,
// as the boxes of the Skills grid. Live while its run goes on; after it, as the run left them. A box that has worked shows what it reported.
import { make, menu } from "./menu.js";
import { node, modelName, took } from "./skills.js";
import type { Agent } from "./skills.js";

type Box = Agent & { state: string; report?: string };
type Flow = { skill: string; branch: string; agents: Box[]; links: [string, string][]; run: { state: string; waiting?: { agent: string } | null } | null } | null;
let flow: Flow = null, asking = false, again = false, working = "";
const el = () => document.getElementById("flow");
const ARROW = `<svg viewBox="0 0 74 12" preserveAspectRatio="none"><path class="edge" d="M11 6H66"/><path class="arrow" d="M61 2l5 4-5 4"/></svg>`;

/** asks the server again (when a project opens, and at every change of a run) */
export async function load() {
  if (asking) { again = true; return; } asking = true;
  try { const r = await fetch("/project/workflow"); flow = r.ok ? await r.json() : null; } catch { flow = null; }
  asking = false; draw(); if (again) { again = false; void load(); }
}
const worked = (a: Box) => !!a.report || ["done", "failed", "skipped"].includes(a.state);
/** plain words: no marks of markdown, no lines of data (JSON) when there are words besides them */
const plain = (t: string) => { const w = t.replace(/^#+\s*/gm, "").replace(/\*\*|`/g, "").trim(), L = w.split("\n").filter(l => !/^\s*[{\[].*[}\]],?\s*$/.test(l)); return (L.join("\n").trim() || w).replace(/\n{3,}/g, "\n\n"); };
const cut = (t: string, n = 600) => t.length > n ? t.slice(0, n).replace(/\s+\S*$/, "") + " ..." : t;

function draw() {
  const box = el(); if (!box) return; const on = !!flow?.agents?.length, was = document.body.classList.contains("has-flow");
  document.body.classList.toggle("has-flow", on); box.hidden = !on;
  if (on !== was) dispatchEvent(new Event("resize"));                          // the preview takes the room that is left
  if (!on || !flow) { box.replaceChildren(); working = ""; return; }
  let head = box.querySelector<HTMLElement>(".flow-head"), row = box.querySelector<HTMLElement>(".flow-row");
  if (!head || !row) { head = make("div", "flow-head"); row = make("div", "flow-row"); box.replaceChildren(head, row); }
  head.textContent = flow.skill + (flow.branch && flow.branch !== "main" ? ` · ${flow.branch}` : "");
  const waits = flow.run?.waiting?.agent ?? "", st = (a: Box) => a.id === waits ? "waiting for you" : a.state ?? "", L: HTMLElement[] = []; let now = "";
  flow.agents.forEach((a, i) => {
    if (i) { const w = make("div", "flow-arrow"); w.innerHTML = ARROW; const p = st(flow!.agents[i - 1]), q = st(a); if (p === "working" || q === "working" || q === "waiting for you") w.classList.add("live"); L.push(w); }
    const s = st(a), n = node(a, i, s); if (s === "working" || s === "waiting for you") now = a.id;
    if (worked(a)) { n.classList.add("worked"); n.tabIndex = 0; n.setAttribute("role", "button"); n.onclick = () => card(n, a); n.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); card(n, a); } }; }
    L.push(n);
  });
  row.replaceChildren(...L);
  if (now && now !== working) row.querySelector<HTMLElement>(`.sk-node[data-id="${now}"]`)?.scrollIntoView({ inline: "center", block: "nearest", behavior: "smooth" });
  working = now;
}
/** what that agent did: its report in plain words, its model, its credits and time */
function card(n: HTMLElement, a: Box) {
  menu(n, 380, box => { box.classList.add("flow-card"); box.append(make("div", "caption", a.title), make("div", "flow-report", cut(plain(a.report || "")) || "Nothing reported."), make("div", "flow-meta", [modelName(a.model), took(a.credits, a.seconds)].filter(Boolean).join(" · "))); });
}
