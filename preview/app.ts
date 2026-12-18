// The window: joins the preview, the strip, the marks and the conversation.
import * as player from "./player.js";
import * as strip from "./strip.js";
import * as marks from "./marks.js";
import * as chat from "./chat.js";
import * as composer from "./composer.js";
import * as home from "./home.js";
import * as crew from "./crew.js";
import * as formats from "./formats.js";
import * as skillrun from "./skillrun.js";
import { make, menu, choice, close, question } from "./menu.js";

type Skill = { name: string; file: string; gone?: boolean } | null;
type State = { version: number; problem: string; sound: number; left: number; changed: string[]; who: string; project: string | null; undo: number; redo: number; format?: string | null; skill?: Skill };
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
let project: string | null = null, version = 0, busy: Promise<void> = Promise.resolve(), last: State | null = null;

async function post(what: string, body: object): Promise<any> {
  const r = await fetch(`/${what}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  if (!r.ok) { note(await r.text()); return null; } return r.json();
}
let fading = 0;
/** a short message over the picture, or over the start page. With buttons it stays a little longer */
function note(text: string, ...does: [string, () => void][]) {
  const n = el("note"), row = n.querySelector<HTMLElement>(".row")!; (document.body.classList.contains("at-home") ? document.body : el("stage")).append(n); n.querySelector("span")!.textContent = text; n.hidden = !text; row.hidden = !does.length; clearTimeout(fading);
  row.replaceChildren(...[...does, ...(does.length ? [["Close", () => {}] as [string, () => void]] : [])].map(([t, f]) => { const b = make("button", "", t); b.onclick = () => { n.hidden = true; f(); }; return b; })); if (text) fading = window.setTimeout(() => { n.hidden = true; }, does.length ? 25000 : 7000);
}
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
  last = s; { const k = s.skill?.name ?? s.format; const chip = el("format"); chip.querySelector("span")!.textContent = k ? `Skill: ${formats.pretty(k)}${s.skill?.gone ? " (file gone)" : ""}` : "Skill: none"; chip.title = s.skill?.gone ? "The file of this skill is gone from its place. Open the Skills page to write it again." : s.skill?.file ? `The skill file of this video: ${s.skill.file}` : "The skill file this video uses. It decides which rules the crew follows"; }
  if (s.project !== project) { project = s.project; version = 0; el("empty").hidden = true; if (made) making(made); player.forget(); strip.clear(); el("cover").hidden = false; void list(); void chat.crewHere(); }
  if (!project) { if (!document.body.classList.contains("at-home")) goHome(); return; }
  if (s.version && s.version !== version) {
    version = s.version; await player.load(version); el("cover").hidden = true; el("empty").hidden = player.plan.tracks.some(t => t.items.length > 0);
    if (s.changed?.length) {                                                // light up what changed, and go there when Claude did it
      const L = s.changed.map(i => player.items.get(i) ?? player.plan.sounds.flatMap(t => t.items).find(x => x.id === i)).filter(i => i !== undefined).sort((m, n) => m.a - n.a); strip.flash(L.map(i => [i.a, i.b])); marks.flash(s.changed);
      const t = player.now(); if (L.length && s.who === "Claude" && !t.playing && !L.some(i => i.a <= t.at && t.at < i.b)) player.jump(Math.min(L[0].a + 0.3, (L[0].a + L[0].b) / 2));
    }
    label(); void strip.fill();
  }
  if (s.sound && s.sound === s.version) await player.listen(s.sound);
  el("cover").textContent = s.problem && !version ? "This video cannot be shown. Tell Claude on the right: \"repair this video\"." : "Opening the video...";
  el("status").textContent = s.problem ? `This cannot be shown${version ? " (you see how it was before)" : ""}: ${s.problem}` : !s.version ? "Opening the video..." : s.sound !== s.version ? "Getting the sound ready..." : s.left > 3 ? `Reading the footage, ${s.left} pieces to go...` : "";
  el("status").classList.toggle("bad", !!s.problem); el<HTMLButtonElement>("undo").disabled = !s.undo; el<HTMLButtonElement>("redo").disabled = !s.redo;
}
// ---------- the start page and the editor ----------
function goHome() { if (player.plan) player.play(false); close(); setFull(false); sessionStorage.setItem("view", "home"); home.show(); document.title = "Video app"; busyAt(); }
function goEdit() { close(); sessionStorage.setItem("view", "edit"); home.hide(); void list(); dispatchEvent(new Event("resize")); requestAnimationFrame(() => { chat.toEnd(); composer.focus(); }); }
/** the start page says in which video Claude is at work */
/** a message of Windows, only while the owner looks at something else */
function tellOwner(text: string) { if (!settings.tell || document.hasFocus() || !("Notification" in window) || Notification.permission !== "granted") return; const n = new Notification(videos.find(v => v.name === project)?.title ?? "Video app", { body: text, tag: "video-app" }); n.onclick = () => { window.focus(); n.close(); }; }
let wasAtWork = false, crewRun: { id: string; state: string; video: string } | null = null, crewWorks = false;
const crewAtWork = () => crewRun?.state === "run";
function busyAt() {
  const w = chat.atWork(); if (wasAtWork && !w) tellOwner(chat.restsUntil() ? "The limit is reached. Claude goes on by itself after the reset." : "Claude is done."); wasAtWork = w;
  if (settings.tell && "Notification" in window && Notification.permission === "default") void Notification.requestPermission();
  const r = chat.restsUntil(), L: Record<string, string> = {}; if (exporting) L[exporting] = "The video file is being made";
  if (crewAtWork()) L[crewRun!.video] = "The crew is working"; if (crewWorks && !crewAtWork()) tellOwner("The crew is done."); crewWorks = crewAtWork();
  if (project && (chat.atWork() || r)) L[project] = chat.atWork() ? "Claude is working" : `Claude goes on at ${new Date(r * 1000).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}`; home.atWork(L); }
home.hooks.open = async name => { if (name !== project) { if (!await leave() || !await post("open", { name })) return; } goEdit(); };
home.hooks.create = async (title, shape, ask, format) => { if (await leave() && await post("new", { title, shape, ...(format ? { format } : {}) })) { goEdit(); if (ask) chat.put(ask); } };
type Settings = { out: string; tell?: boolean; phone?: boolean; [k: string]: unknown };
let settings: Settings = { out: "" }, exporting = "", made: Made | null = null; type Made = { busy: boolean; text: string; share: number; file: string; project?: string; format?: string | null };
let videos: { name: string; title: string; at: number }[] = [];
async function list() { videos = await (await fetch("/videos")).json(); const t = videos.find(v => v.name === project)?.title ?? project ?? ""; el("videos").querySelector("span")!.textContent = t; if (!document.body.classList.contains("at-home")) document.title = t ? `${t} - Video app` : "Video app"; }
const when = (s: number) => { const d = new Date(s * 1000), n = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(d).setHours(0, 0, 0, 0)) / 864e5); return n === 0 ? `today at ${d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}` : n === 1 ? "yesterday" : d.toLocaleDateString("en-GB", { day: "numeric", month: "short" }); };
/** another video means another conversation: nothing that still works is stopped without a word */
const leave = async () => { const ok = (composer.empty() || !!await question("Your message is not sent yet", "Going to another video throws it away.", "Throw it away")) && (!project || !(chat.atWork() || crewAtWork() || chat.restsUntil()) || !!await question(chat.atWork() || crewAtWork() ? "Claude is still working" : "Claude waits for the limit", `It is at work on "${videos.find(v => v.name === project)?.title ?? "another video"}". Going to another video stops it${chat.atWork() ? " and its subagents. What they did so far stays." : " from going on by itself."}`, "Stop it and go")); if (ok && !composer.empty()) composer.clear(); return ok; };
async function chooseFormat() {
  let L: { name: string; title?: string; file?: string | null; gone?: boolean }[] = []; try { const a = await (await fetch("/skills")).json(); L = a.formats ?? []; if (a.problem) note(a.problem); } catch { note("The skills could not be read. Is the app still running?"); return; } const mine = last?.skill?.name ?? last?.format ?? null;
  menu(el("format"), 320, box => box.append(make("div", "caption", "Which skill does this video use?"), ...L.map(c => choice({ label: c.title || formats.pretty(c.name), about: c.gone ? "The file is gone from its place" : (c.file ?? "").split(/[\\/]/).pop() || "No file yet", on: c.name === mine, run: () => void post("skill", { do: "use", name: c.name }) })), make("hr"),
    choice({ label: "Choose a file...", run: async () => { const f = await post("skill", { do: "pick_skill" }); if (!f?.file) return; const o = await post("skill", { do: "open", file: f.file }); if (o?.name) { await post("skill", { do: "use", name: o.name, file: f.file }); note(`This video uses the skill ${formats.pretty(o.name)}.`); } } }),
    ...(mine ? [choice({ label: "Make a video with this skill...", run: () => void skillrun.open(post, note, mine, formats.pretty(mine)) })] : []),
    choice({ label: "None", on: !mine, run: () => void post("skill", { do: "use", name: "" }) }), make("hr"), make("p", "fhint", "Two kinds of files: this video's own footage and files stay with this video. A skill's own sounds, pictures and clips belong to the skill: see its page, tab Resources.")));
}
async function choose() {
  await list(); menu(el("videos"), 340, box => box.append(choice({ label: "+ New video...", run: async () => { const t = await question("New video", "It starts empty. Then tell Claude what to make.", "Start", "Its title"); if (t && await leave()) void post("new", { title: t }); } }), make("hr"), make("div", "caption", "Your videos"), ...videos.map(v => choice({ label: v.title, about: `Changed ${when(v.at)}`, on: v.name === project, run: async () => { if (v.name !== project && await leave()) void post("open", { name: v.name }); } }))));
}
// ---------- the finished file ----------
function making(m: Made) {
  const b = el<HTMLButtonElement>("export"), was = exporting, here = m.busy && m.project === project; made = m; exporting = m.busy ? m.project ?? project ?? "" : ""; b.disabled = m.busy; b.title = m.busy && !here ? "Another video is being made into a file right now. One at a time" : "Makes the finished video file; you choose where it goes"; b.querySelector("span")!.textContent = here ? `Making the video: ${m.text}` : "Make the video file"; b.querySelector("i")!.style.width = here ? `${m.share * 100}%` : "0"; busyAt();
  if (!m.busy && was && m.project !== project) m.text = `"${videos.find(v => v.name === m.project)?.title ?? "Another video"}": ${m.text}`;
  if (!m.busy && was) tellOwner(m.text);
  if (!m.busy && was) { const fmt = m.format, keep: [string, () => void][] = fmt && m.file ? [[`Keep as an example of the skill ${formats.pretty(fmt)}`, async () => { const a = await post("format", { do: "keep_example", name: fmt, made: true }); if (a) note(`It is now example ${a.n} of ${formats.pretty(fmt)}.`); }]] : [];
    note(m.text, ...(m.file ? [["Show it in its folder", () => void post("reveal", { made: true })] as [string, () => void]] : []), ...keep); }
}
/** where it goes and what it is called, then it starts */
function makeFile() {
  let name = (videos.find(v => v.name === project)?.title ?? "video").replace(/[<>:"/\\|?*]/g, "");
  menu(el("export"), 360, box => {
    const n = make("input") as HTMLInputElement, where = make("button", "goal"), go = make("button", "main", "Make the video") as HTMLButtonElement, row = make("div", "row"); n.value = name; n.maxLength = 120; n.setAttribute("aria-label", "Name of the file"); n.oninput = () => { name = n.value; go.disabled = !name.trim(); };
    where.append(make("span", "", settings.out), make("small", "", "Change...")); where.title = settings.out; where.onclick = async () => { const a = await post("pick_out", {}); if (a?.out) { settings.out = a.out; where.querySelector("span")!.textContent = a.out; } };
    go.onclick = () => { close(); void post("export", { name, folder: settings.out, phone: small.checked }); }; n.onkeydown = e => { if (e.key === "Enter" && name.trim()) go.click(); };
    const small = make("input") as HTMLInputElement, tick = make("label", "tick"), t = make("span", "", "Also a small copy for the phone"); small.type = "checkbox"; small.checked = !!settings.phone; small.onchange = () => { settings.phone = small.checked; void post("settings", { phone: small.checked }); }; t.append(make("small", "", "Under 30 MB, beside the big one")); tick.append(small, t);
    row.append(go); box.append(make("div", "caption", "Name"), n, make("div", "caption", "Save it in this folder"), where, tick, make("p", "", "It takes a few minutes. You can go on working meanwhile."), row);
  });
}
function connect() {
  const e = new EventSource("/events");
  e.onmessage = m => { const o = JSON.parse(m.data); if (o.type === "state") state(o); else if (o.type === "chat") { chat.entry(o.entry); if (o.entry.kind === "ask" && !o.entry.done) tellOwner("Claude has a question for you."); } else if (o.type === "chat_all") chat.all(o); else if (o.type === "folder") { chat.folders(o); home.folderIs(o.work); } else if (o.type === "choice") chat.took(o); else if (o.type === "claude") chat.know(o); else if (o.type === "live") chat.live(o.text); else if (o.type === "busy") { chat.setBusy(o.busy); busyAt(); } else if (o.type === "behind") { chat.waits(o); busyAt(); } else if (o.type === "resume") { chat.waitsFor(o.at); busyAt(); } else if (o.type === "making") making(o); else if (o.type === "formats") void formats.news(); else if (o.type === "format_work") formats.work(o.work); else if (o.type === "crew") { const fresh = crewRun?.video !== o.run?.video || crewRun?.id !== o.run?.id; crewRun = o.run; crew.live(o.run); if (fresh && o.run?.video === project) chat.crewNews(o.run.id); busyAt(); } else if (o.type === "settings") { settings = o.settings; home.settings(o.settings); busyAt(); } };
  e.onerror = () => { el("status").textContent = "The app's engine does not answer. Close this window and open the app again."; el("status").classList.add("bad"); };
}

const go = () => { if (player.plan) player.play(!player.now().playing); };
strip.start(el<HTMLCanvasElement>("strip")); marks.start(); chat.start(post, context, marks.choices, note); home.start(post, note); formats.start(post, note); crew.start(post, note, s => player.jump(s)); crew.hooks.video = () => project; formats.hooks.video = n => { home.hooks.create(formats.pretty(n), "short", undefined, n); }; formats.hooks.ask = t => { if (!project) { note("Open a video first, then ask Claude."); return; } goEdit(); chat.put(t); }; crew.hooks.ask = t => { if (!project) { note("Open a video first, then ask Claude for it."); return; } goEdit(); chat.put(t); }; marks.onPoint(composer.point); player.onChange(label); if (sessionStorage.getItem("view") === "edit") home.hide(); else home.show(); connect();
{ const v = el("loud").querySelector("input")!, kept = localStorage.getItem("loud"); v.value = kept ?? "100"; player.loud(Number(v.value) / 100); v.oninput = () => { player.loud(Number(v.value) / 100); localStorage.setItem("loud", v.value); }; v.onchange = () => v.blur(); }
el("noting").onclick = () => { if (isFull()) setFull(false); marks.noteHere(); }; { const g = el("guide"), set = () => g.classList.toggle("on", marks.guided()); g.onclick = () => { marks.setGuide(!marks.guided()); set(); }; set(); }
el("snap").onclick = async () => { const a = await post("picture", { at: player.now().at }); if (a?.ok) note(`Saved as a picture: ${a.name}`, ["Show the folder", () => void post("reveal", { out: true })]); };
el("versions").onclick = async () => {
  const L: { n: number; sign: string; at: number; who: string; what: string; why: string; now: boolean }[] = await (await fetch("/steps")).json(), here = L.find(s => s.now)?.n ?? 0, few = L.filter((s, k) => s.now || k === 0 || !s.why || L[k - 1].why !== s.why);      // one request, one line: how the video was when it was done
  menu(el("versions"), 400, box => box.append(make("div", "caption", "Versions of this video, newest first"), make("p", "", L.length > 1 ? "Click one to go back to it. Nothing is lost: the newer ones stay here until the video is changed again." : "There is no other version yet. Every change makes one."), ...few.map(s => choice({ label: s.n === 0 ? "The beginning" : s.why ? `"${s.why.length > 84 ? s.why.slice(0, 84) + "..." : s.why}"` : s.who === "Claude" ? "Changed by Claude" : "Changed by you", about: `${when(s.at)}: ${s.what.length > 90 ? s.what.slice(0, 90) + "..." : s.what}`, on: s.now, run: async () => { if (s.n === here) return; const a = await post("version", { n: s.n, sign: s.sign }); if (a && !a.ok) note(a.answer); } }))));
};
el("play").onclick = go; el("undo").onclick = () => void back("undo"); el("redo").onclick = () => void back("redo"); el("export").onclick = makeFile; el("back").onclick = goHome;
el("videos").onclick = () => void choose(); el("format").onclick = () => void chooseFormat();
{ // the line between the preview and the conversation
  const d = el("divider"), set = (w: number) => document.body.style.setProperty("--panel", `${Math.round(Math.max(340, Math.min(innerWidth * 0.6, w)))}px`), kept = Number(localStorage.getItem("panel")); if (kept) set(kept);
  d.onpointerdown = e => { d.setPointerCapture(e.pointerId); d.classList.add("on"); }; d.onpointermove = e => { if (d.classList.contains("on")) set(innerWidth - e.clientX); }; d.onpointerup = d.onpointercancel = () => { d.classList.remove("on"); localStorage.setItem("panel", String(parseInt(document.body.style.getPropertyValue("--panel")) || "")); };
}
// full screen: the picture alone; the controls come when the mouse moves
const isFull = () => document.body.classList.contains("full"); let idle = 0;
function wake() { document.body.classList.remove("still"); clearTimeout(idle); if (isFull()) idle = window.setTimeout(() => { if (isFull() && player.now().playing) document.body.classList.add("still"); }, 2200); }
function setFull(on: boolean) { if (on === isFull() || (on && !player.plan)) return; close(); document.body.classList.toggle("full", on); el("full").title = on ? "Leave full screen (Esc)" : "Full screen (F)"; wake(); dispatchEvent(new Event("resize")); requestAnimationFrame(() => { strip.redraw(); void strip.fill(); label(); });
  if (on) document.documentElement.requestFullscreen().catch(() => { /* then it fills the window */ }); else if (document.fullscreenElement) void document.exitFullscreen(); }
el("full").onclick = () => setFull(!isFull()); addEventListener("pointermove", wake); el("play").addEventListener("click", wake); document.addEventListener("fullscreenchange", () => { if (!document.fullscreenElement) setFull(false); });
addEventListener("keydown", e => {
  const t = e.target as HTMLElement; if (document.body.classList.contains("at-home") || !player.plan || ["TEXTAREA", "INPUT"].includes(t.tagName) || t.isContentEditable || t.closest(".menu, dialog")) return; const k = e.key.toLowerCase(), c = e.ctrlKey || e.metaKey, by = (d: number) => () => player.jump(player.now().at + d * (e.shiftKey ? 1.01 / player.plan.fps : 1));
  const f = c && k === "z" ? () => void back(e.shiftKey ? "redo" : "undo") : c && k === "y" ? () => void back("redo") : c ? null : k === " " ? go : k === "n" ? () => el("noting").click() : k === "f" ? () => setFull(!isFull()) : k === "escape" && isFull() ? () => setFull(false) : k === "arrowleft" ? by(-1) : k === "arrowright" ? by(1) : null;
  if (f) { e.preventDefault(); (document.activeElement as HTMLElement | null)?.blur(); f(); }
});
Object.assign(window, { app: { context, state: () => last, message: composer.read } });
