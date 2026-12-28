// The left bar: the map of the app. The places are buttons in index.html (data-go is the address); here their marks: the open one, the assistant's name and work, how much waits.
import * as lead from "./lead.js";
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T, body = document.body;
let page = "", asks = true, soon = 0;
const all = () => [...document.querySelectorAll<HTMLElement>("#side [data-go]")];
/** narrow: when the user wants it, beside a skill or a video, in a small window */
function shape() {
  const kept = localStorage.getItem("bar") === "narrow", own = page === "skill" || page === "video" || innerWidth < 900, n = kept || own; body.classList.toggle("narrow", n); el("narrow").hidden = own; el("narrow").title = n ? "Widen" : "Narrow"; el("narrow").setAttribute("aria-label", n ? "Widen the bar" : "Narrow the bar"); el("narrow").setAttribute("aria-expanded", String(!n));
  for (const b of all()) b.title = n ? b.querySelector("span")!.textContent ?? "" : "";
}
/** the open place; a skill, a video belong to Projects, the history to the settings */
export function at(k: string) { page = k; const p = k === "skill" || k === "video" || k === "files" ? "home" : k === "history" ? "settings" : k; for (const b of all()) { const on = b.dataset.go === p; b.classList.toggle("on", on); if (on) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current"); } shape(); }
export function named() { el("tolead").querySelector("span")!.textContent = lead.name(); el("tolead").querySelector(".works")!.classList.toggle("run", lead.working()); el("askname").textContent = lead.name(); shape(); }
/** the user's name; nothing while nobody is signed in */
export function who(name: string) { el("toprofile").querySelector("span")!.textContent = name || "Not signed in"; shape(); }
function count(n: number) { const c = el("waiting"); c.hidden = !n; c.textContent = n > 99 ? "99+" : String(n); el("tonotifications").setAttribute("aria-label", n ? `Notifications, ${n}` : "Notifications"); }
/** what waits: the number comes from engine/desk.py. A server without that route is not asked again */
export function waiting(now = false) {
  if (!asks) return; clearTimeout(soon); soon = window.setTimeout(async () => {
    try { const r = await fetch("/desk/notifications"); if (!r.ok) { asks = r.status !== 404; count(0); return; } const a = await r.json(); count(typeof a?.waits === "number" ? a.waits : typeof a?.count === "number" ? a.count : 0); } catch { /* the status line says that the app does not answer */ }
  }, now ? 0 : 700);
}
export function start() {
  for (const b of all()) b.onclick = () => { location.hash = b.dataset.go!; };
  el("narrow").onclick = () => { localStorage.setItem("bar", body.classList.contains("narrow") ? "wide" : "narrow"); shape(); dispatchEvent(new Event("resize")); };
  el("side").addEventListener("keydown", e => { if ((e.key !== "ArrowDown" && e.key !== "ArrowUp") || !(e.target as HTMLElement).dataset?.go) return; e.preventDefault(); const L = all(), n = L.indexOf(e.target as HTMLElement); L[(n + (e.key === "ArrowDown" ? 1 : -1) + L.length) % L.length].focus(); });
  addEventListener("resize", () => { if ((innerWidth < 900) !== el("narrow").hidden || page === "skill" || page === "video") shape(); }); waiting(true);
}
