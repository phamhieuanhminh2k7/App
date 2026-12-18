// The start page: every video as a card, a new one, and the settings. The editor only shows once a video is open.
import * as history from "./history.js";
import * as crew from "./crew.js";
import * as formats from "./formats.js";
import { make, menu, choice, question } from "./menu.js";
import { setRate, credits, perDollarNow } from "./credits.js";

type Video = { name: string; title: string; at: number; made?: number; length: number | null; width: number | null; height: number | null; size: number; example: boolean; working?: boolean };
type Look = { theme: string; accent: string; text: string };
type Post = (what: string, body: object) => Promise<any | null>;
export const hooks = { open: async (_name: string) => {}, create: async (_title: string, _shape: string, _ask?: string, _format?: string) => {} };

let post: Post, note: (t: string) => void, videos: Video[] = [], S: Record<string, any> = {}, work: Record<string, string> = {}, view = "projects";
const root = document.documentElement, light = matchMedia("(prefers-color-scheme: light)"), $ = <T extends HTMLElement>(s: string) => document.querySelector(s) as T;
const ACCENTS: [string, string][] = [["clay", "Clay"], ["blue", "Blue"], ["green", "Green"], ["violet", "Violet"], ["rose", "Rose"]];
const SHAPES: [string, string, string][] = [["short", "Short with blurred frame", "Upright. Your recording in the middle, a blurred copy of it fills the rest"], ["upright", "Full upright", "Upright. The picture fills the whole screen"], ["wide", "Wide", "Sideways, for normal YouTube videos"]];

// ---------- the look ----------
function apply(l: Partial<Look>) {
  const t = l.theme === "system" ? (light.matches ? "light" : "dark") : l.theme === "light" ? "light" : "dark";
  root.dataset.theme = t; root.dataset.accent = l.accent || "clay"; root.dataset.text = l.text || "normal"; dispatchEvent(new Event("theme"));
}
const kept = (): Partial<Look> => { try { return JSON.parse(localStorage.getItem("look") || "{}"); } catch { return {}; } };
apply(kept()); light.addEventListener("change", () => apply(S.theme ? S as Look : kept()));
/** the settings from the server: at the start and after every change */
export function settings(s: Record<string, any>) {
  S = { ...S, ...s }; setRate(S.credits_per_dollar); apply(S as Look); localStorage.setItem("look", JSON.stringify({ theme: S.theme, accent: S.accent, text: S.text })); if (view === "settings" && document.querySelector("#home .settings")) drawSettings();
}
async function change(k: string, v: any) { const was = S[k]; settings({ [k]: v }); if (await post("settings", { [k]: v }) === null) settings({ [k]: was }); }

// ---------- words ----------
const clock = (s: number) => `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, "0")}`;
const bytes = (n: number) => n < 1e6 ? `${Math.max(1, Math.round(n / 1e3))} KB` : n < 1e9 ? `${(n / 1e6).toFixed(n < 1e7 ? 1 : 0)} MB` : `${(n / 1e9).toFixed(1)} GB`;
function when(s: number) {
  const d = new Date(s * 1000), n = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(d).setHours(0, 0, 0, 0)) / 864e5), hm = d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
  return n === 0 ? `Changed today at ${hm}` : n === 1 ? `Changed yesterday at ${hm}` : `Changed ${d.toLocaleDateString("en-GB", { day: "numeric", month: "short", ...(d.getFullYear() !== new Date().getFullYear() ? { year: "numeric" } : {}) })}`;
}
const wide = (v: Video) => !!v.width && !!v.height && v.width > v.height;

// ---------- the page ----------
export function start(p: Post, n: (t: string) => void) {
  post = p; note = n; const home = $("#home"); home.replaceChildren();
  const rail = make("nav", "rail"); rail.setAttribute("aria-label", "Start page");
  rail.append(make("div", "brand", "Video app"));
  for (const [k, t, d] of [["projects", "Projects", "M2.5 4.5h4l1.2 1.5h5.8v6.5h-11z"], ["formats", "Skills", "M3 2.5h10a1 1 0 0 1 1 1v2a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1v-2a1 1 0 0 1 1-1zM3 9.5h10a1 1 0 0 1 1 1v2a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1v-2a1 1 0 0 1 1-1zM4.5 7.9h7"], ["crew", "Crew", "M2.3 4a1.7 1.7 0 1 0 3.4 0a1.7 1.7 0 1 0-3.4 0M2.3 12a1.7 1.7 0 1 0 3.4 0a1.7 1.7 0 1 0-3.4 0M10.3 8a1.7 1.7 0 1 0 3.4 0a1.7 1.7 0 1 0-3.4 0M5.6 4.8l4.8 2.4M5.6 11.2l4.8-2.4"], ["history", "History", "M2.6 8a5.4 5.4 0 1 0 1.7-3.9L2.5 5.8M2.5 2.8v3h3M8 5.2V8l2 1.4"], ["settings", "Settings", "M8 5.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5zM8 1.8v1.7M8 12.5v1.7M1.8 8h1.7M12.5 8h1.7M3.6 3.6l1.2 1.2M11.2 11.2l1.2 1.2M3.6 12.4l1.2-1.2M11.2 4.8l1.2-1.2"]]) {
    const b = make("button", "go"); b.dataset.view = k; b.innerHTML = `<svg viewBox="0 0 16 16"><path d="${d}"/></svg>`; b.append(t); b.onclick = () => go(k); rail.append(b);
  }
  home.append(rail, make("div", "page")); go("projects", false);
  addEventListener("focus", () => { if (document.body.classList.contains("at-home") && view === "projects") void refresh(); });
}
function go(k: string, load = true) {
  view = k; for (const b of document.querySelectorAll<HTMLElement>("#home .rail .go")) { b.classList.toggle("on", b.dataset.view === k); if (b.dataset.view === k) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current"); }
  if (k === "settings") drawSettings(); else if (k === "formats") void formats.draw($("#home .page")); else if (k === "crew") void crew.draw($("#home .page")); else if (k === "history") void history.draw($("#home .page")).catch(() => note("The history could not be read.")); else { drawProjects(); if (load) void refresh(); }
}
export function show() { document.body.classList.add("at-home"); document.title = "Video app"; go(view); }
export function hide() { document.body.classList.remove("at-home"); }
/** the videos in which something goes on right now, and what */
/** the folder Claude works in (empty on a fresh copy: the start page asks for it) */
let folder = "x";
export function folderIs(f: string) { const was = folder; folder = f; if (was !== f && view === "projects" && document.querySelector("#home .projects")) drawProjects(); }
export function atWork(L: Record<string, string>) { work = L; if (view === "projects") drawCards(); }

async function refresh() {
  try { const a = await (await fetch("/videos")).json(); videos = Array.isArray(a) ? a : a.videos ?? a.items ?? []; } catch { note("The list of videos could not be read."); }
  if (view === "projects") drawCards();
}

// ---------- projects ----------
function drawProjects() {
  const page = make("div", "projects"), head = make("div", "head"), find = make("input") as HTMLInputElement, sort = make("div", "levels sort");
  head.append(make("h1", "", "Your videos")); find.type = "search"; find.placeholder = "Find a video"; find.setAttribute("aria-label", "Find a video"); find.className = "find"; find.oninput = () => drawCards();
  for (const [k, t] of [["new", "Newest"], ["name", "Name"]]) { const b = make("button", "", t); b.dataset.sort = k; b.onclick = () => { localStorage.setItem("sort", k); drawCards(); }; sort.append(b); }
  head.append(find, sort);
  const fresh = make("button", "new main"); fresh.innerHTML = `<svg viewBox="0 0 16 16"><path d="M8 3v10M3 8h10"/></svg>`; fresh.append(make("span", "", "New video")); fresh.onclick = () => void create();
  const top = make("div", "start"); top.append(fresh, make("p", "", "Start empty, then tell Claude what to make."));
  const grid = make("div", "grid"); grid.setAttribute("role", "list"); grid.onkeydown = arrows;
  if (!folder) { const ask = make("div", "start"), b = make("button", "new main", "Choose a folder"); b.onclick = () => void post("pick", {}); ask.append(b, make("p", "", "Claude needs a folder to work in. It follows the rules and has the skills of that folder, so choose one of your own. You can change it later.")); page.append(ask); }
  page.append(head, top, grid); $("#home .page").replaceChildren(page); drawCards();
}
function drawCards() {
  const grid = document.querySelector<HTMLElement>("#home .grid"); if (!grid) return;
  const find = $<HTMLInputElement>("#home .find"), how = localStorage.getItem("sort") === "name" ? "name" : "new", many = videos.length > 6, q = many ? find.value.trim().toLowerCase() : "";
  find.hidden = !many; $("#home .sort").hidden = !many; for (const b of document.querySelectorAll<HTMLElement>("#home .sort button")) b.classList.toggle("on", b.dataset.sort === how);
  const L = videos.filter(v => !q || v.title.toLowerCase().includes(q)).sort((a, b) => (+a.example - +b.example) || (how === "name" ? a.title.localeCompare(b.title, undefined, { numeric: true }) : b.at - a.at));
  const had = (document.activeElement as HTMLElement | null)?.closest<HTMLElement>(".card")?.dataset.name;
  grid.replaceChildren(...L.map(card));
  if (!L.length) grid.append(make("div", "nothing", q ? "No video has these words in its title." : "No videos yet. Start your first one with New video."));
  else if (!videos.some(v => !v.example)) grid.prepend(make("div", "nothing", "No videos of your own yet. Start one with New video, or open the example to see how it works."));
  if (had) grid.querySelector<HTMLElement>(`.card[data-name="${CSS.escape(had)}"] .open`)?.focus();
}
function card(v: Video) {
  const c = make("div", "card"), open = make("button", "open"), pic = make("div", `pic${wide(v) ? " wide" : ""}`), more = make("button", "more"), words = make("span", "words"), meta = make("span", "meta");
  c.dataset.name = v.name; c.setAttribute("role", "listitem");
  const img = new Image(); img.alt = ""; img.decoding = "async"; img.loading = "lazy"; img.src = `/cover?name=${encodeURIComponent(v.name)}&t=${v.at}`;
  const back = img.cloneNode() as HTMLImageElement; back.className = "blur"; back.setAttribute("aria-hidden", "true");
  img.onerror = () => { pic.classList.add("none"); pic.replaceChildren(make("span", "frame"), make("small", "", "No picture yet")); };
  pic.append(back, img); if (v.length) pic.append(make("span", "len", clock(v.length)));
  const t = make("span", "title", v.title); if (v.example) t.append(make("small", "tag", "Example"));
  meta.textContent = `${when(v.at)}${v.size ? ` · ${bytes(v.size)}` : ""}`; words.append(t, meta);
  if (work[v.name]) { c.classList.add("busy"); words.append(make("span", "working", work[v.name])); }
  open.append(pic, words); open.title = `Open "${v.title}"`; open.onclick = () => void hooks.open(v.name);
  more.innerHTML = `<svg viewBox="0 0 16 16"><path d="M3.5 8h.01M8 8h.01M12.5 8h.01" stroke-width="2.4"/></svg>`; more.setAttribute("aria-label", `More for "${v.title}"`); more.setAttribute("aria-haspopup", "true"); more.title = "More";
  more.onclick = e => { e.stopPropagation(); things(v, more); }; c.oncontextmenu = e => { e.preventDefault(); things(v, more); };
  c.append(open, more); return c;
}
function things(v: Video, from: HTMLElement) {
  menu(from, 240, box => {
    box.append(choice({ label: "Open", run: () => void hooks.open(v.name) }), choice({ label: "Rename...", run: () => void rename(v) }), choice({ label: "Make a copy", run: () => void copy(v) }), choice({ label: "Show in folder", run: () => void post("reveal", { name: v.name }) }));
    if (!v.example) box.append(make("hr"), choice({ label: "Move to the recycle bin...", run: () => void binIt(v) }));
  });
}
function ask(title: string, about: string, yes: string, field?: string, value = "") {
  const q = question(title, about, yes, field); const i = [...document.querySelectorAll<HTMLInputElement>("dialog input")].pop(); if (i && value) { i.value = value; i.select(); } return q;
}
async function rename(v: Video) { const t = await ask("Rename", "", "Rename", "Its title", v.title); if (t && t !== v.title && await post("rename", { name: v.name, title: t })) await refresh(); }
async function copy(v: Video) { const a = await post("copy", { name: v.name }); if (!a) return; await refresh(); const n = a.name ?? videos.find(x => x.title === `${v.title} (copy)`)?.name; if (n) document.querySelector<HTMLElement>(`#home .card[data-name="${CSS.escape(n)}"] .open`)?.focus(); }
async function binIt(v: Video) {
  if (work[v.name]) { note(`${work[v.name]}. Wait until it is done, or stop it first.`); return; }
  if (!await ask(`Move "${v.title}" to the recycle bin?`, "You can get it back from the Windows recycle bin, as long as the bin has not been emptied.", "Move to the bin")) return;
  const a = await post("bin", { name: v.name }); if (a && a.ok === false) note("It could not be moved to the recycle bin. Is a file of it still open somewhere?"); await refresh();
}
function arrows(e: KeyboardEvent) {
  const L = [...document.querySelectorAll<HTMLElement>("#home .card .open")], n = L.indexOf(document.activeElement as HTMLElement); if (n < 0 || !["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Home", "End"].includes(e.key)) return;
  const cols = Math.max(1, L.filter(b => b.offsetTop === L[0].offsetTop).length), d = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -cols, ArrowDown: cols, Home: -n, End: L.length - 1 - n }[e.key]!;
  const to = L[Math.max(0, Math.min(L.length - 1, n + d))]; e.preventDefault(); to.focus(); to.scrollIntoView({ block: "nearest" });
}
type Recording = { name: string; path: string; at: number; size: number; analyzed: boolean };
/** title and shape of a new video. Enter makes it */
function create() {
  const d = document.createElement("dialog"), f = document.createElement("form"), t = make("input") as HTMLInputElement, shapes = make("div", "shapes"), row = make("div", "row"), no = make("button", "", "Cancel") as HTMLButtonElement, ok = make("button", "main", "Create") as HTMLButtonElement;
  d.className = "make"; t.placeholder = "Its title (you can change it later)"; t.maxLength = 80; t.setAttribute("aria-label", "Title"); no.type = "button"; shapes.setAttribute("role", "radiogroup"); shapes.setAttribute("aria-label", "Shape");
  let shape = localStorage.getItem("shape") || "short";
  for (const [k, name, about] of SHAPES) {
    const b = make("button", "shape") as HTMLButtonElement; b.type = "button"; b.setAttribute("role", "radio"); b.dataset.shape = k; b.append(make("span", `form ${k}`), make("b", "", name), make("small", "", about));
    b.onclick = () => { shape = k; mark(); }; shapes.append(b);
  }
  const mark = () => { for (const b of shapes.children as HTMLCollectionOf<HTMLElement>) { b.setAttribute("aria-checked", String(b.dataset.shape === shape)); b.tabIndex = b.dataset.shape === shape ? 0 : -1; } };
  shapes.onkeydown = e => { const k = SHAPES.findIndex(s => s[0] === shape), m = e.key === "ArrowRight" || e.key === "ArrowDown" ? 1 : e.key === "ArrowLeft" || e.key === "ArrowUp" ? -1 : 0; if (!m) return; e.preventDefault(); shape = SHAPES[(k + m + 3) % 3][0]; mark(); (shapes.children[(k + m + 3) % 3] as HTMLElement).focus(); };
  let fmt = ""; const kind = make("div", "kind"), pickKind = document.createElement("select"); kind.hidden = true; pickKind.setAttribute("aria-label", "Skill"); pickKind.onchange = () => { fmt = pickKind.value; };
  void fetch("/formats").then(r => r.json()).then((a: { formats: { name: string }[] }) => { if (!a.formats?.length) return; for (const [v, t] of [["", "None"], ...a.formats.map(c => [c.name, formats.pretty(c.name)])]) { const o = document.createElement("option"); o.value = v; o.textContent = t; pickKind.append(o); } kind.hidden = false; }).catch(() => {});
  kind.append(make("div", "caption", "Skill"), pickKind);
  let from: Recording | null = null; const recs = make("div", "recs"), about = make("div", "caption", "Begin with a recording (if you like)"); recs.hidden = about.hidden = true;
  void fetch("/recordings").then(r => r.json()).then((L: Recording[]) => {
    if (!L.length) return; recs.hidden = about.hidden = false;
    for (const r of L.slice(0, 8)) { const b = make("button", "rec") as HTMLButtonElement; b.type = "button"; b.setAttribute("aria-pressed", "false"); b.append(make("b", "", r.name), make("small", "", `${new Date(r.at * 1000).toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" })} · ${bytes(r.size)}${r.analyzed ? " · analyzed already" : ""}`)); b.onclick = () => { from = from === r ? null : r; for (const x of recs.children) x.setAttribute("aria-pressed", String(x === b && !!from)); }; recs.append(b); }
  }).catch(() => {});
  mark(); row.append(no, ok); f.append(make("h2", "", "New video"), t, make("div", "caption", "Shape"), shapes, kind, about, recs, row); d.append(f); document.body.append(d);
  f.onsubmit = e => { e.preventDefault(); const title = t.value.trim() || "New video"; localStorage.setItem("shape", shape); d.close(); d.remove(); void hooks.create(title, shape, from ? `Make a new video from the recording "${from.name}". ${from.analyzed ? "It is analyzed already." : "Analyze it first."} Show me the script to approve before anything else.` : undefined, fmt || undefined); };
  no.onclick = () => { d.close(); d.remove(); }; d.onclose = () => d.remove(); d.showModal(); t.focus();
}

// ---------- settings ----------
function row(label: string, about: string, control: HTMLElement) { const r = make("div", "set"), w = make("div", "words"); w.append(make("b", "", label)); if (about) w.append(make("small", "", about)); r.append(w, control); return r; }
function pickOne(k: string, L: [number, string][]) { const s = make("div", "levels"); for (const [v, t] of L) { const b = make("button", S[k] === v ? "on" : "", t); b.setAttribute("aria-pressed", String(S[k] === v)); b.onclick = () => void change(k, v); s.append(b); } return s; }
function toggle(k: string, label: string, about: string) {
  const b = make("button", "switch"); b.setAttribute("role", "switch"); b.setAttribute("aria-checked", String(!!S[k])); b.setAttribute("aria-label", label); b.onclick = () => void change(k, !S[k]); return row(label, about, b);
}
function drawSettings() {
  const page = make("div", "settings"), sec = (t: string) => { const s = make("section"); s.append(make("h2", "", t)); page.append(s); return s; };
  page.append(make("h1", "", "Settings"));
  const look = sec("Look"), tiles = make("div", "tiles"); tiles.setAttribute("role", "radiogroup"); tiles.setAttribute("aria-label", "Theme");
  for (const [k, t] of [["system", "Like Windows"], ["dark", "Dark"], ["light", "Light"]]) {
    const b = make("button", `tile ${k}`); b.setAttribute("role", "radio"); b.setAttribute("aria-checked", String((S.theme || "dark") === k)); b.append(make("span", "mini"), make("span", "", t)); b.onclick = () => void change("theme", k); tiles.append(b);
  }
  look.append(row("Theme", "", tiles));
  const dots = make("div", "dots"); dots.setAttribute("role", "radiogroup"); dots.setAttribute("aria-label", "Colour");
  for (const [k, t] of ACCENTS) { const b = make("button", `dot-${k}`); b.setAttribute("role", "radio"); b.setAttribute("aria-checked", String((S.accent || "clay") === k)); b.setAttribute("aria-label", t); b.title = t; b.onclick = () => void change("accent", k); dots.append(b); }
  look.append(row("Colour", "Main buttons, selections and focus", dots));
  const size = make("div", "levels"); for (const [k, t] of [["small", "Small"], ["normal", "Normal"], ["large", "Large"]]) { const b = make("button", (S.text || "normal") === k ? "on" : "", t); b.setAttribute("aria-pressed", String((S.text || "normal") === k)); b.onclick = () => void change("text", k); size.append(b); }
  look.append(row("Text size", "In the conversation with Claude and on this page", size));
  const out = sec("Finished videos"), where = make("div", "where"), pick = make("button", "", "Choose..."), see = make("button", "", "Open") as HTMLButtonElement;
  pick.onclick = async () => { const a = await post("pick_out", {}); if (a?.ok) settings({ out: a.out }); }; see.onclick = () => void post("reveal", { out: true }); see.disabled = !S.out;
  const path = make("code", "", S.out || "Not chosen yet"); path.title = S.out || ""; where.append(path, pick, see);
  out.append(row("Folder", "Where a finished video file goes when it is made", where));
  const cl = sec("Claude and usage");
  cl.append(toggle("small", "Light memory", "When a long chat has rested for more than an hour, Claude goes on from short notes instead of reading everything again. Saves a lot of usage."),
    toggle("resume", "Go on after the limit resets", "When the usage limit is reached in the middle of a job, Claude carries on by itself as soon as the limit resets."),
    toggle("awake", "Keep the PC awake", "While Claude works or a video is being made, the PC does not go to sleep."),
    row("Stop a job that takes too much", "When one request has taken this much of your 5-hour limit, Claude stops and you decide. A whole video took about 30% in December 2026.", pickOne("guard", [[0, "Never"], [15, "15%"], [30, "30%"], [50, "50%"]])),
    toggle("tell", "Tell me when Claude is done", "A Windows message when Claude has finished, has a question, or a video file is ready, and you are looking at something else."));
  const mo = sec("Money and the voice"), key = (S.voice_key ?? {}) as { path?: string; there?: boolean; default?: boolean }, kp = make("div", "where"), kc = make("code", "", key.path || "Not set"), kb = make("button", "", "Choose..."), kd = make("button", "quiet", "Use the usual place") as HTMLButtonElement;
  kc.title = key.path || ""; kb.onclick = async () => { const a = await post("skill", { do: "voice_key" }); if (a?.key) settings({ voice_key: a.key }); }; kd.onclick = async () => { const a = await post("skill", { do: "voice_key_default" }); if (a?.key) settings({ voice_key: a.key }); }; kd.hidden = !!key.default; kp.append(kc, kb, kd);
  mo.append(row("What a credit is", `Every price in the app is in credits. For now ${credits(perDollarNow(), "0 credits")} are worth one US dollar, for every model and service. Later a credit will be the money of this app, and a model that costs more will cost more credits.`, make("span", "", "")),
    row("Voice key", `The file that lets the app ask Google for a voice. Only its place is kept here, and ${key.there ? "a file is there" : "no file is there yet"}. The app never shows what is inside it.`, kp));
  const hist = sec("History"), logs = make("button", "", "Open the folder"); logs.onclick = () => void post("logs", {});
  hist.append(row("The files behind it", "Everything that happens in the chats is written down, on this PC only. The page History on the left tells it in plain words.", logs));
  const had = (document.activeElement as HTMLElement | null)?.getAttribute("aria-label") ?? (document.activeElement as HTMLElement | null)?.textContent;
  $("#home .page").replaceChildren(page);
  if (had) [...page.querySelectorAll<HTMLElement>("button")].find(b => (b.getAttribute("aria-label") ?? b.textContent) === had)?.focus();
}
