// The page "History": what was asked on a day, what Claude did for it, what it took of the plan, and what went wrong.
import { make } from "./menu.js";
import { write } from "./chat.js";
import { cr } from "./credits.js";
import { logTable } from "./skillsound.js";
type Told = { at: string; kind: "ask" | "auto" | "file" | "crew" | "format"; video: string; text: string; steps: string[]; answer: string; problems: string[]; worth: number; seconds: number; subagents: number; percent?: number; light?: [number, number] };
let day = "", round = 0;
const named = (d: string) => { const t = new Date(`${d}T12:00`), n = Math.round((new Date().setHours(12, 0, 0, 0) - t.getTime()) / 864e5); return n === 0 ? "Today" : n === 1 ? "Yesterday" : t.toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" }); };
const long = (s: number) => s < 60 ? `${Math.round(s)} s` : s < 3600 ? `${Math.round(s / 60)} min` : `${Math.floor(Math.round(s / 60) / 60)} h ${Math.round(s / 60) % 60} min`;
const money = (w: number) => cr(w);
/** steps with the same beginning become one line: "Reads a file (14 times)" */
function few(L: string[]) { const out: [string, number][] = []; for (const s of L) { const k = out.at(-1); if (k && k[0] === s) k[1]++; else out.push([s, 1]); } return out.map(([s, n]) => n > 1 ? `${s} (${n} times)` : s); }

function one(x: Told) {
  const d = document.createElement("details"), s = make("summary"), w = make("div", "words"), side = make("div", "side"); d.className = `entry k-${x.kind}`;
  const first = [x.text.replace(/^The crew: (.)/, (_, c: string) => c.toUpperCase()).split("\n").filter(Boolean).join(" / ")], t = make("b", "", first[0].length > 220 ? first[0].slice(0, 220) + "..." : first[0]); if (x.kind === "crew") t.prepend(make("small", "ctag", "Crew")); else if (x.kind === "format") t.prepend(make("small", "ctag", "Skill")); w.append(t);
  w.append(make("small", "", [x.video.replaceAll("_", " "), x.steps.length ? `${x.steps.length} ${x.steps.length === 1 ? "step" : "steps"}` : "", x.subagents ? `${x.subagents} ${x.subagents === 1 ? "subagent" : "subagents"}` : "", x.seconds ? long(x.seconds) : ""].filter(Boolean).join(" · ")));
  for (const p of x.problems) w.append(make("small", "wrong", p));
  const part = x.percent ?? (x.worth ? x.worth * 2 : undefined);      // not measured: worked out from its tokens
  if (part !== undefined) { const c = make("span", `took${part >= 10 ? " much" : ""}`, part < 1 ? "under 1%" : `${Math.round(part)}%`); c.title = "of your 5-hour limit. Other chats that ran at the same time are counted too"; side.append(c); }
  if ((x.kind === "crew" || x.kind === "format") && x.worth) { const m = make("small", "worth", `${money(x.worth)} of tokens`); m.title = "What the crew's agents used, at the price of their models"; side.append(m); }
  s.append(make("time", "", x.at), w, side); d.append(s); const body = make("div", "body");
  d.ontoggle = () => {
    if (!d.open || body.childElementCount) return;
    if (first[0].length > 220) { const t = make("div", "asked"); t.textContent = x.text; body.append(make("div", "caption", "You wrote"), t); }
    if (x.light) body.append(make("p", "", `Claude started from short notes of the chat (${Math.round(x.light[1] / 1000)},000 instead of ${Math.round(x.light[0] / 1000)},000 tokens).`));
    if (x.steps.length) { const o = make("ol"); for (const t of few(x.steps)) o.append(make("li", "", t)); body.append(make("div", "caption", x.kind === "crew" ? "What each agent did" : "What Claude did"), o); }
    if (x.answer) { const a = make("div", "line claude"); write(a, x.answer); body.append(make("div", "caption", x.kind === "file" ? "The file" : x.kind === "crew" ? "What the crew says at the end" : x.kind === "format" ? "What came of it" : "Its answer"), a); }
  }; d.append(body); return d;
}
export async function draw(page: HTMLElement) {
  const mine = ++round, box = make("div", "history"), head = make("div", "head"), list = make("div", "list"); head.append(make("h1", "", "History")); box.append(head, list); page.replaceChildren(box);
  const days: string[] = await (await fetch("/days")).json(); if (mine !== round) return; if (!days.length) { list.append(make("div", "nothing", "Nothing yet. Everything you and Claude do from now on is written down here.")); return; } if (!days.includes(day)) day = days[0];
  const pick = document.createElement("select"); pick.setAttribute("aria-label", "Day"); for (const d of days) { const o = document.createElement("option"); o.value = d; o.textContent = named(d); o.selected = d === day; pick.append(o); } pick.onchange = () => { day = pick.value; void draw(page); }; head.append(pick);
  const L: Told[] = await (await fetch(`/day/${day}`)).json(); if (mine !== round) return; const asked = L.filter(x => x.kind === "ask").length, crews = L.filter(x => x.kind === "crew").length, all = L.reduce((n, x) => n + (x.percent ?? 0), 0);
  void fetch_log(box);
  list.append(L.length ? make("p", "sum", `${asked} ${asked === 1 ? "request" : "requests"}${crews ? `, ${crews} ${crews === 1 ? "crew run" : "crew runs"}` : ""}${all ? `. Together they took about ${all}% of a 5-hour limit${all > 100 ? ` (more than one)` : ""}` : ""}.`) : make("div", "nothing", "Nothing was asked on this day."), ...L.map(one));
}

/** every download and paid call of every skill, newest first */
async function fetch_log(box: HTMLElement) {
  try {
    const r = await (await fetch("/skill", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ do: "log" }) })).json(), L = r?.lines ?? [];
    box.querySelector(".fetchlog")?.remove(); const d = document.createElement("details"); d.className = "fread fetchlog"; d.append(make("summary", "", `Downloads and paid calls (${L.length})`));
    d.append(L.length ? logTable(L.slice(0, 200), true) : make("p", "fhint", "Nothing has been fetched or paid for by a skill yet.")); box.append(d);
  } catch { /* the app does not answer: the days above say so */ }
}
