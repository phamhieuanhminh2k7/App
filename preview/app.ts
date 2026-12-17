// The window: joins the preview, the strip, the marks and the conversation.
import * as player from "./player.js";
import * as strip from "./strip.js";
import * as marks from "./marks.js";
import * as chat from "./chat.js";
import { make, menu, choice, question } from "./menu.js";

type State = { version: number; problem: string; sound: number; left: number; changed: string[]; who: string; project: string | null; undo: number; redo: number };
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
let project: string | null = null, version = 0, busy: Promise<void> = Promise.resolve(), last: State | null = null;

async function post(what: string, body: object): Promise<any> {
  const r = await fetch(`/${what}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  if (!r.ok) { note(await r.text()); return null; } return r.json();
}
let fading = 0;
function note(text: string) { const n = el("note"); n.textContent = text; n.hidden = !text; clearTimeout(fading); if (text) fading = window.setTimeout(() => { n.hidden = true; }, 7000); }
async function back(what: "undo" | "redo") { const a = await post("edit", { calls: [{ do: what }] }); if (a && !a.ok) note(a.answer.replace(/^Refused, nothing was changed:\n/, "")); }

function label() {
  if (!player.plan) return; const { at, playing } = player.now();
  el("time").textContent = `${at.toFixed(1)} of ${player.plan.total.toFixed(1)} s`; el("play").classList.toggle("on", playing); el("spoken").textContent = player.plan.say.find(l => l.a <= at && at < l.b)?.text ?? "";
}
/** what Claude is told about the moment, with every message */
const context = () => player.plan ? `the preview stands at ${marks.moment(player.now().at)}; length ${player.plan.total.toFixed(2)} s` : "the video is still being opened";

// ---------- news from the engine ----------
function state(s: State) { busy = busy.then(() => take(s)).catch(e => note(`The preview could not follow: ${e}`)); }
async function take(s: State) {
  last = s; if (s.project !== project) { project = s.project; version = 0; player.forget(); strip.clear(); marks.clear(); el("cover").hidden = false; void list(); }
  if (s.version && s.version !== version) {
    version = s.version; await player.load(version); el("cover").hidden = true; el("empty").hidden = player.plan.tracks.some(t => t.items.length > 0);
    if (s.changed?.length) {                                                // light up what changed, and go there when Claude did it
      const L = s.changed.map(i => player.items.get(i) ?? player.plan.sounds.flatMap(t => t.items).find(x => x.id === i)).filter(i => i !== undefined).sort((m, n) => m.a - n.a); strip.flash(L.map(i => [i.a, i.b])); marks.flash(s.changed);
      const t = player.now(); if (L.length && s.who === "Claude" && !t.playing && !L.some(i => i.a <= t.at && t.at < i.b)) player.jump(Math.min(L[0].a + 0.3, (L[0].a + L[0].b) / 2));
    }
    label(); void strip.fill();
  }
  if (s.sound && s.sound === s.version) await player.listen(s.sound);
  el("status").textContent = s.problem ? `This cannot be shown${version ? " (you see how it was before)" : ""}: ${s.problem}` : !s.version ? "Opening the video..." : s.sound !== s.version ? "Getting the sound ready..." : s.left > 3 ? `Reading the footage, ${s.left} pieces to go...` : "";
  el("status").classList.toggle("bad", !!s.problem); el<HTMLButtonElement>("undo").disabled = !s.undo; el<HTMLButtonElement>("redo").disabled = !s.redo;
}
let videos: { name: string; title: string; at: number }[] = [];
async function list() { videos = await (await fetch("/videos")).json(); const t = videos.find(v => v.name === project)?.title ?? project ?? ""; el("videos").querySelector("span")!.textContent = t; document.title = t ? `${t} - Video app` : "Video app"; }
const when = (s: number) => { const d = new Date(s * 1000), n = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(d).setHours(0, 0, 0, 0)) / 864e5); return n === 0 ? `today at ${d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}` : n === 1 ? "yesterday" : d.toLocaleDateString("en-GB", { day: "numeric", month: "short" }); };
/** another video means another conversation: nothing that still works is stopped without a word */
const leave = async () => !chat.atWork() || !!await question("Claude is still working here", "Going to another video stops Claude and its subagents. What they did so far stays.", "Stop them and go");
async function choose() {
  await list(); menu(el("videos"), 340, box => box.append(choice({ label: "+ New video...", run: async () => { const t = await question("New video", "It starts empty. Then tell Claude what to make.", "Start", "Its title"); if (t && await leave()) void post("new", { title: t }); } }), make("hr"), make("div", "caption", "Your videos"), ...videos.map(v => choice({ label: v.title, about: `Changed ${when(v.at)}`, on: v.name === project, run: async () => { if (v.name !== project && await leave()) void post("open", { name: v.name }); } }))));
}
function making(m: { busy: boolean; text: string; share: number; file: string }) { const b = el<HTMLButtonElement>("export"); b.disabled = m.busy; b.querySelector("span")!.textContent = m.busy ? `Making the file: ${m.text}` : "Make the video file"; b.querySelector("i")!.style.width = m.busy ? `${m.share * 100}%` : "0"; if (!m.busy) note(m.text); }
function connect() {
  const e = new EventSource("/events");
  e.onmessage = m => { const o = JSON.parse(m.data); if (o.type === "state") state(o); else if (o.type === "chat") chat.entry(o.entry); else if (o.type === "chat_all") chat.all(o); else if (o.type === "folder") chat.folders(o); else if (o.type === "choice") chat.took(o); else if (o.type === "claude") chat.know(o); else if (o.type === "live") chat.live(o.text); else if (o.type === "busy") chat.setBusy(o.busy); else if (o.type === "behind") chat.waits(o); else if (o.type === "making") making(o); };
  e.onerror = () => { el("status").textContent = "The app's engine does not answer. Close this window and open the app again."; el("status").classList.add("bad"); };
}

const go = () => { if (player.plan) player.play(!player.now().playing); };
strip.start(el<HTMLCanvasElement>("strip")); marks.start(); chat.start(post, context, marks.waiting, marks.clear, note); player.onChange(label); connect();
el("play").onclick = go; el("undo").onclick = () => void back("undo"); el("redo").onclick = () => void back("redo"); el("export").onclick = () => void post("export", {}).then(a => a && note(a.answer));
el("videos").onclick = () => void choose();
{ // the line between the preview and the conversation
  const d = el("divider"), set = (w: number) => document.body.style.setProperty("--panel", `${Math.round(Math.max(340, Math.min(innerWidth * 0.6, w)))}px`), kept = Number(localStorage.getItem("panel")); if (kept) set(kept);
  d.onpointerdown = e => { d.setPointerCapture(e.pointerId); d.classList.add("on"); }; d.onpointermove = e => { if (d.classList.contains("on")) set(innerWidth - e.clientX); }; d.onpointerup = d.onpointercancel = () => { d.classList.remove("on"); localStorage.setItem("panel", String(parseInt(document.body.style.getPropertyValue("--panel")) || "")); };
}
addEventListener("keydown", e => {
  const t = e.target as HTMLElement; if (!player.plan || ["TEXTAREA", "INPUT"].includes(t.tagName) || t.closest(".menu, dialog")) return; const k = e.key.toLowerCase(), c = e.ctrlKey || e.metaKey, by = (d: number) => () => player.jump(player.now().at + d * (e.shiftKey ? 1.01 / player.plan.fps : 1));
  const f = c && k === "z" ? () => void back(e.shiftKey ? "redo" : "undo") : c && k === "y" ? () => void back("redo") : c ? null : k === " " ? go : k === "arrowleft" ? by(-1) : k === "arrowright" ? by(1) : k === "escape" ? marks.clear : null;
  if (f) { e.preventDefault(); (document.activeElement as HTMLElement | null)?.blur(); f(); }
});
Object.assign(window, { app: { context, state: () => last, marks: marks.waiting } });
