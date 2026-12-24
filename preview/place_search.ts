// The search field at the top of the bar: projects and videos by name, from what the list has. Without a word: the videos opened last.
import { make } from "./menu.js";
import * as list from "./list.js";
type Hit = { kind: "skill" | "video"; name: string; title: string; about: string; state: string };
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T, MOST = 9;
let hits: Hit[] = [], on = 0;
const last = (): string[] => { try { return JSON.parse(localStorage.getItem("recent") || "[]"); } catch { return []; } };
/** a video was opened */
export function opened(video: string) { localStorage.setItem("recent", JSON.stringify([video, ...last().filter(v => v !== video)].slice(0, 6))); }
const hit = (v: list.Listed): Hit => ({ kind: "video", name: v.name, title: v.title, about: list.skills().find(s => s.videos.some(x => x.name === v.name))?.name ?? "", state: v.state || "none" });
function find(q: string): Hit[] {
  const W = q.toLowerCase().split(/\s+/).filter(Boolean); if (!W.length) return last().map(n => list.videoOf(n)).filter(v => !!v).map(v => hit(v!));
  const fits = (t: string) => W.every(w => t.toLowerCase().includes(w)), begins = (h: Hit) => h.title.toLowerCase().startsWith(W[0]) ? 0 : 1;
  return [...list.skills().filter(s => fits(s.name)).map((s): Hit => ({ kind: "skill", name: s.name, title: s.name, about: `${s.videos.length} ${s.videos.length === 1 ? "video" : "videos"}`, state: "" })), ...list.all().filter(v => fits(v.title)).map(hit)].map((h, i) => ({ h, i })).sort((a, b) => begins(a.h) - begins(b.h) || a.i - b.i).map(x => x.h).slice(0, MOST);
}
function go(h: Hit | undefined) { if (!h) return; const f = el<HTMLInputElement>("find"); f.value = ""; f.blur(); shut(); list.go(h.kind, h.name); }
function shut() { el("found").hidden = true; el("side").classList.remove("finding"); el("find").setAttribute("aria-expanded", "false"); el("find").removeAttribute("aria-activedescendant"); }
function mark() { [...el("found").querySelectorAll(".hit1")].forEach((b, i) => { b.classList.toggle("on", i === on); b.setAttribute("aria-selected", String(i === on)); if (i === on) { b.scrollIntoView({ block: "nearest" }); el("find").setAttribute("aria-activedescendant", b.id); } }); if (!hits.length) el("find").removeAttribute("aria-activedescendant"); }
/** the results under the field; again when the projects or videos changed */
export function draw() {
  const f = el<HTMLInputElement>("find"), box = el("found"), q = f.value.trim(); if (document.activeElement !== f) return; hits = find(q); on = Math.min(on, Math.max(0, hits.length - 1)); box.hidden = !q && !hits.length; f.setAttribute("aria-expanded", String(!box.hidden));
  box.replaceChildren(...(q ? [] : [make("div", "caption", "Recent")]), ...hits.map((h, i) => { const b = make("div", "hit1"); b.id = `hit${i}`; b.setAttribute("role", "option"); b.dataset.kind = h.kind; b.append(make("span", h.kind === "video" ? `state ${h.state}` : "folded"), make("span", "cut", h.title), make("small", "cut", h.about)); b.onpointerdown = e => { e.preventDefault(); }; b.onclick = () => go(h); b.onpointermove = () => { if (on !== i) { on = i; mark(); } }; return b; }), ...(q && !hits.length ? [make("div", "caption", "None")] : [])); mark();
}
/** the field, also from a narrow bar */
export function open() { el("side").classList.add("finding"); const f = el<HTMLInputElement>("find"); f.focus(); f.select(); }
export function start() {
  const f = el<HTMLInputElement>("find"); f.onfocus = () => { on = 0; draw(); }; f.oninput = () => { on = 0; draw(); }; f.onblur = shut; el("findb").onclick = open;
  f.onkeydown = e => { if (e.isComposing) return; if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); if (hits.length) { on = (on + (e.key === "ArrowDown" ? 1 : -1) + hits.length) % hits.length; mark(); } } else if (e.key === "Enter") { e.preventDefault(); go(hits[on]); } else if (e.key === "Escape") { e.preventDefault(); if (f.value) { f.value = ""; on = 0; draw(); } else { f.blur(); } } };
  addEventListener("keydown", e => { if ((e.ctrlKey || e.metaKey) && !e.shiftKey && !e.altKey && e.key.toLowerCase() === "k" && !document.querySelector("dialog[open]") && !document.body.classList.contains("full")) { e.preventDefault(); open(); } });
}
