// The window: its pages (the home page with the projects, a skill, a video, the settings, the history). On screen a skill is called a project and what joins the preview, the strip, the marks and the conversation.
import * as player from "./player.js";
import * as strip from "./strip.js";
import * as marks from "./marks.js";
import * as chat from "./chat.js";
import * as composer from "./composer.js";
import * as list from "./list.js";
import * as lead from "./lead.js";
import * as skill from "./skill.js";
import * as video from "./video.js";
import * as settings from "./settings.js";
import * as history from "./history.js";
import { make, menu, choice, close, question } from "./menu.js";

type State = { version: number; problem: string; sound: number; left: number; changed: string[]; who: string; project: string | null; undo: number; redo: number };
const el = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
let project: string | null = null, version = 0, busy: Promise<void> = Promise.resolve(), last: State | null = null;

async function post(what: string, body: object): Promise<any> {
  const r = await fetch(`/${what}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  if (!r.ok) { note(await r.text()); return null; } return r.json();
}
let fading = 0;
/** a short message over the picture, or over the page. With buttons it stays a little longer */
function note(text: string, ...does: [string, () => void][]) {
  const n = el("note"), row = n.querySelector<HTMLElement>(".row")!; (page !== "video" ? document.body : el("stage")).append(n); n.querySelector("span")!.textContent = text; n.hidden = !text; row.hidden = !does.length; clearTimeout(fading);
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
let begun = false;
function state(s: State) { busy = busy.then(() => take(s)).catch(e => note(`The preview could not follow: ${e}`)); if (!begun) { begun = true; void busy.then(route); } }
async function take(s: State) {
  last = s;
  if (s.project !== project) { project = s.project; version = 0; el("empty").hidden = true; if (made) making(made); player.forget(); strip.clear(); el("cover").hidden = false; if (page === "video" && project && project !== wanted) list.go("video", project); else titled(); }
  if (!project) return;
  if (s.version && s.version !== version) {
    version = s.version; await player.load(version); el("cover").hidden = true; el("empty").hidden = player.plan.tracks.some(t => t.items.length > 0);
    if (s.changed?.length) {                                                // light up what changed, and go there when Claude did it
      const L = s.changed.map(i => player.items.get(i) ?? player.plan.sounds.flatMap(t => t.items).find(x => x.id === i)).filter(i => i !== undefined).sort((m, n) => m.a - n.a); strip.flash(L.map(i => [i.a, i.b])); marks.flash(s.changed);
      const t = player.now(); if (L.length && s.who === "Claude" && !t.playing && !L.some(i => i.a <= t.at && t.at < i.b)) player.jump(Math.min(L[0].a + 0.3, (L[0].a + L[0].b) / 2));
    }
    label(); void strip.fill(); if (page === "video" && player.plan.title !== list.videoOf(project)?.title) void list.load();      // a run gives the video the title of its script
  }
  if (s.sound && s.sound === s.version) await player.listen(s.sound);
  el("cover").textContent = s.problem && !version ? "Cannot be shown" : "Opening...";
  el("status").textContent = s.problem ? s.problem : !s.version ? "Opening..." : s.sound !== s.version ? "Sound..." : s.left > 3 ? `Reading the footage: ${s.left}` : "";
  el("status").classList.toggle("bad", !!s.problem); el<HTMLButtonElement>("undo").disabled = !s.undo; el<HTMLButtonElement>("redo").disabled = !s.redo;
}
// ---------- the pages: the address says which one ----------
let page = "", wanted = "";
const at = () => { const [k, ...n] = location.hash.slice(1).split("/"); let name = n.join("/"); try { name = decodeURIComponent(name); } catch { /* a name with a bare % */ } return { k, name }; };
async function route() {
  let { k, name } = at(); close(); if (["skill", "video"].includes(k) ? !name : !["settings", "history"].includes(k)) { k = "home"; name = ""; if (location.hash !== "#home") window.history.replaceState(null, "", "#home"); }
  if (page === "video" && k !== "video") { if (player.plan) player.play(false); setFull(false); } page = k; document.body.dataset.page = k; el("homepage").hidden = el("lead").hidden = k !== "home"; el("side").hidden = k === "skill" || k === "video"; el("tohome").classList.toggle("on", k === "home"); el("toprefs").classList.toggle("on", k !== "home"); el("listb").hidden = k !== "skill" && k !== "video"; el("gear").hidden = k === "home"; el("skillpage").hidden = k !== "skill"; el("videopage").hidden = k !== "video"; el("prefs").hidden = k !== "settings" && k !== "history"; el("list").hidden = true; el("export").hidden = k !== "video"; el("gear").classList.toggle("on", k === "settings"); wanted = k === "video" ? name : "";
  if (k === "skill" && name) { list.at(name, ""); await skill.open(name); }
  else if (k === "video") { const v = list.videoOf(name), s = list.skills().find(s => s.videos.some(x => x.name === name)); list.at(s?.name ?? "", name); if (name !== project && !await openVideo(name)) return; await video.open(name); if (!v) void list.load(); dispatchEvent(new Event("resize")); requestAnimationFrame(chat.toEnd); }
  else if (k === "home") { list.at("", ""); void lead.open(); } else if (k === "settings") settings.draw(); else if (k === "history") void history.draw(el("prefs"), () => { location.hash = "settings"; }).catch(() => note("History cannot be read"));
  titled();
}
/** the server opens the video: another video means another conversation, so nothing that still works is stopped without a word */
async function openVideo(name: string) { if (await leave() && await post("open", { name })) return true; if (project) list.go("video", project); else location.hash = ""; return false; }
/** where the owner is, above the page */
function titled() {
  const c = el("crumbs"), { k, name } = at(), v = list.videoOf(name), s = k === "video" ? list.skills().find(x => x.videos.some(y => y.name === name))?.name ?? "" : k === "skill" ? name : "", link = (t: string, f: () => void) => { const b = make("button", "crumb", t); b.onclick = f; return b; }, P: HTMLElement[] = [k === "home" || !k ? make("b", "", "Projects") : link("Projects", () => { location.hash = "home"; })];
  if (k === "video") { if (s) P.push(link(s, () => list.go("skill", s))); P.push(make("b", "cut", v?.title ?? name)); } else if (k === "skill") { if (name) P.push(make("b", "cut", name)); } else if (k === "settings" || k === "history") P.push(make("b", "", k === "history" ? "History" : "Settings"));
  c.replaceChildren(...P.flatMap((x, i) => i ? [make("span", "faint", "/"), x] : [x])); document.title = k === "video" ? `${v?.title ?? name} - Video app` : k === "skill" && name ? `${name} - Video app` : "Video app"; el("listb").classList.toggle("on", k === "skill" ? !document.body.classList.contains("wide") : !el("list").hidden);
}
const nameOf = (n: string | null | undefined) => list.videoOf(n ?? "")?.title ?? "";
/** a message of Windows, only while the owner looks at something else */
function tellOwner(text: string) { if (!S.tell || document.hasFocus() || !("Notification" in window) || Notification.permission !== "granted") return; const n = new Notification(nameOf(project) || "Video app", { body: text, tag: "video-app" }); n.onclick = () => { window.focus(); n.close(); }; }
let wasAtWork = false;
function busyAt() {
  const w = chat.atWork(); if (wasAtWork && !w) tellOwner(chat.restsUntil() ? "Limit reached" : "Claude is done."); wasAtWork = w;
  if (S.tell && "Notification" in window && Notification.permission === "default") void Notification.requestPermission(); }
type Settings = { out: string; tell?: boolean; phone?: boolean; [k: string]: unknown };
let S: Settings = { out: "" }, exporting = "", made: Made | null = null; type Made = { busy: boolean; text: string; share: number; file: string; project?: string };
const when = (s: number) => { const d = new Date(s * 1000), n = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(d).setHours(0, 0, 0, 0)) / 864e5); return n === 0 ? `today at ${d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}` : n === 1 ? "yesterday" : d.toLocaleDateString("en-GB", { day: "numeric", month: "short" }); };
/** another video means another conversation: nothing that still works is stopped without a word */
const leave = async () => { const ok = (composer.empty() || !!await question("Throw away the unsent message?", "", "Throw it away")) && (!project || !(chat.atWork() || chat.restsUntil()) || !!await question("Stop Claude?", "", "Stop it and go")); if (ok && !composer.empty()) composer.clear(); return ok; };
// ---------- the finished file ----------
function making(m: Made) {
  const b = el<HTMLButtonElement>("export"), was = exporting, here = m.busy && m.project === project; made = m; exporting = m.busy ? m.project ?? project ?? "" : ""; b.disabled = m.busy; b.querySelector("span")!.textContent = here ? m.text : "Export"; b.querySelector("i")!.style.width = here ? `${m.share * 100}%` : "0"; busyAt();
  if (!m.busy && was && m.project !== project) m.text = `"${nameOf(m.project) || "Another video"}": ${m.text}`;
  if (!m.busy && was) tellOwner(m.text);
  if (!m.busy && was) note(m.text, ...(m.file ? [["Show", () => void post("reveal", { made: true })] as [string, () => void]] : []));
}
/** where it goes and what it is called, then it starts */
function makeFile() {
  let name = (nameOf(project) || "video").replace(/[<>:"/\\|?*]/g, "");
  menu(el("export"), 360, box => {
    const n = make("input") as HTMLInputElement, where = make("button", "goal"), go = make("button", "main", "Export") as HTMLButtonElement, row = make("div", "row"); n.value = name; n.maxLength = 120; n.setAttribute("aria-label", "Name"); n.oninput = () => { name = n.value; go.disabled = !name.trim(); };
    where.append(make("span", "", S.out), make("small", "", "Choose...")); where.title = S.out; where.onclick = async () => { const a = await post("pick_out", {}); if (a?.out) { S.out = a.out; where.querySelector("span")!.textContent = a.out; } };
    go.onclick = () => { close(); void post("export", { name, folder: S.out, phone: small.checked }); }; n.onkeydown = e => { if (e.key === "Enter" && name.trim()) go.click(); };
    const small = make("input") as HTMLInputElement, tick = make("label", "tick"), t = make("span", "", "Phone copy"); small.type = "checkbox"; small.checked = !!S.phone; small.onchange = () => { S.phone = small.checked; void post("settings", { phone: small.checked }); }; tick.append(small, t);
    row.append(go); box.append(make("div", "caption", "Name"), n, make("div", "caption", "Where"), where, tick, row);
  });
}
function connect() {
  const e = new EventSource("/events");
  e.onmessage = m => { const o = JSON.parse(m.data); if (o.type === "state") state(o); else if (o.type === "chat") { chat.entry(o.entry); if (o.entry.kind === "ask" && !o.entry.done) tellOwner("A question"); } else if (o.type === "chat_all") { video.wipe(); chat.all(o); video.says(); } else if (o.type === "folder") { chat.folders(o); settings.folderIs(o.work); } else if (o.type === "choice") chat.took(o); else if (o.type === "claude") chat.know(o); else if (o.type === "live") chat.live(o.text); else if (o.type === "busy") { chat.setBusy(o.busy); busyAt(); } else if (o.type === "behind") { chat.waits(o); busyAt(); } else if (o.type === "resume") { chat.waitsFor(o.at); busyAt(); } else if (o.type === "making") making(o); else if (o.type === "flow") { list.run(o.video, o.run); if (o.video === video.shown()) { const was = video.waits(); video.news(o.video, o.run); if (video.waits() > was) tellOwner("Waits for you"); } } else if (o.type === "flow_skill") { void list.load(); skill.news(o.name); video.changed(o.name); } else if (o.type === "flow_chat") skill.told(o); else if (o.type === "lead") lead.news(o); else if (o.type === "lead_open") { window.focus(); list.go("video", o.video); } else if (o.type === "settings") { S = o.settings; settings.settings(o.settings); busyAt(); } };
  e.onerror = () => { el("status").textContent = "The app does not answer"; el("status").classList.add("bad"); };
}

/** a message while something of the workflow is chosen goes to the agent that made it, as a note */
async function talk(what: string, body: any) { if (what !== "say") return post(what, body); const n = await video.noted(body.text, body.mentions ?? []); return n.mine ? n.ok ? { ok: true } : null : post(what, body); }
const go = () => { if (player.plan) player.play(!player.now().playing); };
strip.start(el<HTMLCanvasElement>("strip")); marks.start(); chat.start(talk, context, marks.choices, note); settings.start(post); list.start(post, () => { titled(); if (page === "home") lead.draw(); }, note); lead.start(post); skill.start(post); video.start(post, note); marks.onPoint(composer.point); player.onChange(label); void list.load().then(() => { addEventListener("hashchange", () => void route()); connect(); });
{ const v = el("loud").querySelector("input")!, kept = localStorage.getItem("loud"); v.value = kept ?? "100"; player.loud(Number(v.value) / 100); v.oninput = () => { player.loud(Number(v.value) / 100); localStorage.setItem("loud", v.value); }; v.onchange = () => v.blur(); }
el("noting").onclick = () => { if (isFull()) setFull(false); marks.noteHere(); }; { const g = el("guide"), set = () => g.classList.toggle("on", marks.guided()); g.onclick = () => { marks.setGuide(!marks.guided()); set(); }; set(); }
el("snap").onclick = async () => { const a = await post("picture", { at: player.now().at }); if (a?.ok) note(a.name, ["Show", () => void post("reveal", { out: true })]); };
el("versions").onclick = async () => {
  const L: { n: number; sign: string; at: number; who: string; what: string; why: string; now: boolean }[] = await (await fetch("/steps")).json(), here = L.find(s => s.now)?.n ?? 0, few = L.filter((s, k) => s.now || k === 0 || !s.why || L[k - 1].why !== s.why);      // one request, one line: how the video was when it was done
  menu(el("versions"), 400, box => box.append(make("div", "caption", "Versions"), ...few.map(s => choice({ label: s.n === 0 ? "The beginning" : s.why ? `"${s.why.length > 84 ? s.why.slice(0, 84) + "..." : s.why}"` : s.who === "Claude" ? "Changed by Claude" : "Changed by you", about: `${when(s.at)}: ${s.what.length > 90 ? s.what.slice(0, 90) + "..." : s.what}`, on: s.now, run: async () => { if (s.n === here) return; const a = await post("version", { n: s.n, sign: s.sign }); if (a && !a.ok) note(a.answer); } }))));
};
el("play").onclick = go; el("undo").onclick = () => void back("undo"); el("redo").onclick = () => void back("redo"); el("export").onclick = makeFile;
el("gear").onclick = () => { if (page === "settings") window.history.back(); else location.hash = "settings"; };
el("tohome").onclick = () => { location.hash = "home"; }; el("toprefs").onclick = () => { location.hash = "settings"; }; el("newproject").onclick = () => void list.newSkill();
el("listb").onclick = () => { if (page === "skill") { document.body.classList.toggle("wide"); localStorage.setItem("wide", document.body.classList.contains("wide") ? "1" : ""); } else el("list").hidden = !el("list").hidden; titled(); }; if (localStorage.getItem("wide")) document.body.classList.add("wide");
addEventListener("pointerdown", e => { const t = e.target as HTMLElement; if (!el("list").hidden && !t.closest("#list, #listb, .menu, dialog")) { el("list").hidden = true; titled(); } });
// full screen: the picture alone; the controls come when the mouse moves
const isFull = () => document.body.classList.contains("full"); let idle = 0;
function wake() { document.body.classList.remove("still"); clearTimeout(idle); if (isFull()) idle = window.setTimeout(() => { if (isFull() && player.now().playing) document.body.classList.add("still"); }, 2200); }
function setFull(on: boolean) { if (on === isFull() || (on && !player.plan)) return; close(); document.body.classList.toggle("full", on); el("full").title = on ? "Leave full screen (Esc)" : "Full screen (F)"; wake(); dispatchEvent(new Event("resize")); requestAnimationFrame(() => { strip.redraw(); void strip.fill(); label(); });
  if (on) document.documentElement.requestFullscreen().catch(() => { /* then it fills the window */ }); else if (document.fullscreenElement) void document.exitFullscreen(); }
el("full").onclick = () => setFull(!isFull()); addEventListener("pointermove", wake); el("play").addEventListener("click", wake); document.addEventListener("fullscreenchange", () => { if (!document.fullscreenElement) setFull(false); });
addEventListener("keydown", e => {
  const t = e.target as HTMLElement; if (page !== "video" || !player.plan || ["TEXTAREA", "INPUT"].includes(t.tagName) || t.isContentEditable || t.closest(".menu, dialog")) return; const k = e.key.toLowerCase(), c = e.ctrlKey || e.metaKey, by = (d: number) => () => player.jump(player.now().at + d * (e.shiftKey ? 1.01 / player.plan.fps : 1));
  const f = c && k === "z" ? () => void back(e.shiftKey ? "redo" : "undo") : c && k === "y" ? () => void back("redo") : c ? null : k === " " ? go : k === "n" ? () => el("noting").click() : k === "f" ? () => setFull(!isFull()) : k === "escape" && isFull() ? () => setFull(false) : k === "arrowleft" ? by(-1) : k === "arrowright" ? by(1) : null;
  if (f) { e.preventDefault(); (document.activeElement as HTMLElement | null)?.blur(); f(); }
});
Object.assign(window, { app: { context, state: () => last, message: composer.read } });
