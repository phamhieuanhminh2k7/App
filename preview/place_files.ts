// The page Files of a project (#files/<project>): everything that lies in it and how much room it takes. The recordings with the videos they belong to, the materials,
// the workflows before this one, and by its name the video each was made from. What is cleared goes to the trash. Behind it: engine/project_files.py.
import type { Given } from "./place.js";
import { make, menu, choice, question } from "./menu.js";
import { limitMenu, sayLimit } from "./limit.js";
import * as list from "./list.js";
type Vid = { name: string; title: string; state: string };
type Rec = { id: string; name: string; seconds: number; size: number; state: "here" | "missing" | "cleared"; added: string; what: string; outside: string; analysis: string[]; videos: Vid[] };
type Mat = { file: string; name: string; kind: string; size: number; at: number; from?: { page?: string; site?: string; for?: string } };
type Old = { file: string; at: number; agents: number; names: string[]; from: string };
type Files = { project: string; room: Record<string, number>; recordings: Rec[]; materials: Mat[]; earlier: Old[]; agents: number; from: string; limit: { used: number; mb: number | null; own: number | null; default: number | null }; finder: boolean };
let g: Given, F: Files | null = null, name = "", busy = "";
const picked = new Set<string>();
export const title = () => "Files";
export const size = (n: number) => n >= 1e9 ? `${(n / 1e9).toFixed(1)} GB` : n >= 1e6 ? `${Math.round(n / 1e6)} MB` : n ? `${Math.max(1, Math.round(n / 1e3))} KB` : "0";
const clock = (s: number) => s >= 3600 ? `${Math.floor(s / 3600)}:${String(Math.floor(s % 3600 / 60)).padStart(2, "0")}:${String(Math.floor(s % 60)).padStart(2, "0")}` : `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`, many = (n: number, one: string) => `${n} ${one}${n === 1 ? "" : "s"}`;
const day = (t: number | string) => { const d = new Date(typeof t === "number" ? t * 1000 : t.replace(" ", "T")); return isNaN(+d) ? "" : d.toLocaleDateString("en-GB", { day: "numeric", month: "short", ...(d.getFullYear() !== new Date().getFullYear() ? { year: "numeric" } : {}) }); };
const thumb = (of: string, id: string) => `/thing?name=${encodeURIComponent(name)}&of=${of}&id=${encodeURIComponent(id)}`;
const PARTS: [string, string][] = [["recordings", "Recordings"], ["videos", "Videos"], ["materials", "Materials"], ["analysis", "Analysis"], ["workflow", "Workflow"]];

function style() {
  if (document.getElementById("filescss")) return; const s = make("style"); s.id = "filescss"; s.textContent = `
.files { max-width: 1060px; padding-bottom: 40px; } .files h2 { font-size: 14px; font-weight: 600; margin: 0; } .files .part { margin-top: 26px; } .files .phead { gap: 10px; border-bottom: 1px solid var(--line); padding: 0 0 7px; margin-bottom: 4px; min-height: 34px; } .files .phead .sp { flex: 1; } .files .phead button { padding: 3px 11px; border-radius: 6px; } .files .none { color: var(--faint); margin: 10px 2px; }
.files .sum { font-size: 22px; font-weight: 650; } .files .roombar { display: flex; height: 10px; border-radius: 5px; overflow: hidden; background: var(--line); margin: 10px 0 9px; gap: 1px; } .files .roombar i { min-width: 2px; } .files .keys { display: flex; flex-wrap: wrap; gap: 4px 18px; color: var(--soft); } .files .keys i { display: inline-block; width: 9px; height: 9px; border-radius: 3px; margin-right: 7px; } .files .keys b { font-weight: 550; color: var(--text); margin-left: 6px; }
.rec { display: grid; grid-template-columns: 22px 76px minmax(150px, 1.4fr) 58px 70px 70px minmax(120px, 1fr) 210px; align-items: center; gap: 0 12px; min-height: 54px; padding: 4px 6px; border-radius: 8px; } .rec:hover { background: var(--lift); } .rec input { width: 15px; height: 15px; margin: 0; accent-color: var(--accent); } .rec .pic { width: 76px; height: 44px; border-radius: 5px; background: var(--card); object-fit: cover; display: block; } .rec .n { text-align: right; font-variant-numeric: tabular-nums; color: var(--soft); white-space: nowrap; } .rec small { display: block; color: var(--faint); font-size: 12px; } .rec .cut { display: block; } .rec.gone .pic, .rec.gone .rn { opacity: .55; }
.rec .in { display: flex; flex-wrap: wrap; gap: 4px; } .rec .in button { padding: 1px 9px; border-radius: 6px; font-size: 12.5px; max-width: 100%; } .rec .missing { color: var(--bad); } .rec .do { display: flex; align-items: center; gap: 8px; justify-content: flex-end; } .rec .do button { padding: 2px 10px; border-radius: 6px; font-size: 12.5px; }
.mats { display: grid; grid-template-columns: repeat(auto-fill, minmax(118px, 1fr)); gap: 10px; margin-top: 10px; } .mat1 { position: relative; border: 1px solid var(--line); border-radius: 9px; overflow: hidden; background: var(--card); padding: 0; text-align: left; } .mat1 .pic { width: 100%; height: 86px; object-fit: contain; display: grid; place-items: center; color: var(--faint); background: repeating-conic-gradient(var(--line) 0 25%, transparent 0 50%) 0 0 / 14px 14px; } .mat1 .pic.word { background: var(--back); } .mat1 .cut { display: block; padding: 5px 8px; font-size: 12px; } .mat1 .x { position: absolute; top: 4px; right: 4px; width: 22px; height: 22px; padding: 0; border-radius: 6px; opacity: 0; } .mat1:hover .x, .mat1 .x:focus-visible { opacity: 1; }
.fline { display: grid; grid-template-columns: minmax(150px, 1fr) 58px 70px 80px 250px; align-items: center; gap: 0 12px; min-height: 38px; padding: 2px 6px; border-radius: 8px; } .fline:hover { background: var(--lift); } .fline .n { text-align: right; color: var(--soft); font-variant-numeric: tabular-nums; } .fline .do { display: flex; align-items: center; gap: 8px; justify-content: flex-end; } .fline button { padding: 2px 10px; border-radius: 6px; font-size: 12.5px; } .fline.old { grid-template-columns: 110px 80px minmax(120px, 1fr) auto; }
.mat1 .src { display: block; padding: 0 8px 6px; font-size: 11.5px; color: var(--accent); } .finds { display: inline-flex; align-items: center; gap: 8px; } .menu .mline { height: 1px; background: var(--line); margin: 5px 4px; } .files .phead .limit.over { color: var(--bad); }
.files .from { color: var(--soft); margin: 9px 6px; } .files .from.small { margin: 1px 0 0; font-size: 12px; color: var(--faint); } .fline.old { padding-top: 5px; padding-bottom: 5px; }
.files.over { outline: 2px dashed var(--accent); outline-offset: 8px; border-radius: 8px; }`; document.head.append(s);
}
const COLOURS = ["var(--accent)", "#6ea8fe", "#57b583", "#5bbfc8", "var(--line3)"];
const button = (t: string, run: (b: HTMLButtonElement) => void, cls = "") => { const b = make("button", cls, t) as HTMLButtonElement; b.onclick = () => run(b); return b; };
async function act(body: object) { const a = await g.post("flow/files", { name, ...body }); if (a?.files) { F = a.files; draw(); } return a; }

// ---------- the parts ----------
function part(head: string, count: string, ...does: HTMLElement[]) { const d = make("div", "part"), h = make("div", "phead"); d.dataset.part = head; h.append(make("h2", "", head), make("span", "soft", count), make("span", "sp"), ...does); d.append(h); return d; }
function roomOf(f: Files) {
  const d = make("div"), t = f.room.total || 0, bar = make("div", "roombar"), keys = make("div", "keys"); d.append(make("span", "sum", size(t)));
  PARTS.forEach(([k, w], i) => { const n = f.room[k] ?? 0; if (!n) return; const p = make("i"); p.style.cssText = `background:${COLOURS[i]};flex:${n / t} 0 0`; bar.append(p); const q = make("span"), c = make("i"); c.style.background = COLOURS[i]; q.append(c, w, make("b", "", size(n))); keys.append(q); }); d.append(bar, keys); return d;
}
function recordings(f: Files) {
  for (const x of [...picked]) if (!f.recordings.some(r => r.id === x && r.state === "here" && !r.outside)) picked.delete(x);
  const P = f.recordings.filter(r => picked.has(r.id)), done = f.recordings.filter(r => r.state === "here" && !r.outside && r.videos.length && r.videos.every(v => v.state === "finished")), here = f.recordings.filter(r => r.state === "here"), does: HTMLElement[] = [];
  if (done.length && !P.length) { const b = button("Select those of finished videos", () => { done.forEach(r => picked.add(r.id)); draw(); }, "quiet"); does.push(b); }
  if (P.length) does.push(button("Select none", () => { picked.clear(); draw(); }, "quiet"), button(`Clear ${P.length} (${size(P.reduce((n, r) => n + r.size, 0))})`, () => void clear(P)));
  const d = part("Recordings", f.recordings.length ? `${here.length}, ${size(here.reduce((n, r) => n + r.size, 0))}` : "", ...does, button("Add...", b => void adding(b, "recordings"), "main")); if (!f.recordings.length) d.append(make("p", "none", "No recording yet."));
  for (const r of f.recordings) {
    const l = make("div", `rec${r.state === "here" ? "" : " gone"}`), c = make("input") as HTMLInputElement, pic = make("img", "pic") as HTMLImageElement, n = make("div", "rn"), t = make("span", "cut", r.name), v = make("div", "in"), D = make("div", "do"); l.dataset.recording = r.id;
    c.type = "checkbox"; c.checked = picked.has(r.id); c.disabled = r.state !== "here" || !!r.outside; c.setAttribute("aria-label", `Select ${r.name}`); c.onchange = () => { if (c.checked) picked.add(r.id); else picked.delete(r.id); draw(); }; pic.alt = ""; pic.loading = "lazy"; pic.src = thumb("recording", r.id); pic.onerror = () => { pic.style.visibility = "hidden"; };
    t.title = r.outside || r.name; n.append(t); const about = r.what || (r.outside ? r.outside : ""); if (about) { const s = make("small", "cut", about); s.title = about; n.append(s); } if (r.videos.length) for (const x of r.videos) { const b = button(x.title, () => list.go("video", x.name)); b.classList.add("cut"); b.title = `${x.title}: ${list.SAYS[x.state] ?? ""}`; v.append(b); } else v.append(make("span", "faint", "in no video"));
    if (r.state === "missing") D.append(make("span", "missing", "Missing"), button("Show where it is...", b => void waits(b, act({ do: "point", id: r.id })))); else if (r.state === "cleared") D.append(make("span", "faint", "Cleared")); else if (r.analysis.length) { const a = make("span", "faint", "Analysed"); a.title = r.analysis.join(", "); D.append(a); }
    l.append(c, pic, n, make("span", "n", r.seconds ? clock(r.seconds) : ""), make("span", "n", size(r.size)), make("span", "n", day(r.added)), v, D); d.append(l);
  }
  return d;
}
async function waits(b: HTMLButtonElement, p: Promise<unknown>) { b.disabled = true; try { await p; } finally { b.disabled = false; } }
async function clear(P: Rec[]) {
  const V = [...new Set(P.flatMap(r => r.videos.filter(v => v.state !== "finished").map(v => v.title)))], one = P.length === 1; if (!await question(`Clear ${one ? `"${P[0].name}"` : many(P.length, "recording")}?`, `The ${one ? "recording goes" : "recordings go"} to the trash. The skills, the analysis and the finished films stay.${V.length ? ` Not finished yet: ${V.join(", ")}.` : ""}`, "Clear")) return;
  if (await act({ do: "clear", ids: P.map(r => r.id) })) { picked.clear(); draw(); g.note(`${many(P.length, "recording")} in the trash. The room is free when the trash is emptied.`); }
}
/** how much the materials of this project may take, his own and what the Finder brings together; the same can hold for the other projects */
function limitOf(f: Files) {
  const l = f.limit, mb = l.mb ?? 0, same = (l.default ?? 0) === mb, b = button(mb ? `${size(l.used)} of ${sayLimit(mb)}` : `${size(l.used)}, no limit`, () => limitMenu(b, mb, n => void act({ do: "room", mb: n }), g.note, [make("div", "mline"),
    choice({ label: "The default for other projects", about: same ? "" : `Now: ${sayLimit(l.default ?? 0)}`, on: same, run: () => { if (!same || mb) void act({ do: "room", mb, default: !same }); } })]), `quiet limit${mb && l.used > mb * 1e6 ? " over" : ""}`);
  b.setAttribute("aria-label", "How much the materials may take"); return b;
}
/** may the Finder download for this project without asking */
function finderMay(f: Files) {
  const d = make("span", "finds"), L: [boolean, string][] = [[false, "Ask me first"], [true, "Without asking"]], b = button(L[Number(f.finder)][1], () => menu(b, 200, box => box.append(...L.map(([y, t]) => choice({ label: t, on: y === f.finder, run: () => void act({ do: "finder", yes: y }) })))), "quiet");
  b.setAttribute("aria-label", "May the Finder download from the internet"); d.append(make("span", "soft", "From the internet:"), b); return d;
}
function materials(f: Files) {
  const d = part("Materials", f.materials.length ? `${f.materials.length}` : "", ...(f.agents ? [finderMay(f)] : []), limitOf(f), button("Add...", b => void adding(b, "materials"), "main")), box = make("div", "mats"); if (!f.materials.length) { d.append(make("p", "none", "No material yet.")); return d; }
  for (const m of f.materials) {
    const t = make("div", "mat1"), x = button("×", () => void throwAway("material", m.file, m.name), "x"), n = make("span", "cut", m.name); t.dataset.material = m.file; t.title = `${m.file}\n${size(m.size)}${m.from?.site ? `\nfrom ${m.from.site}\nfor: ${m.from.for ?? ""}` : ""}`; x.setAttribute("aria-label", `Move ${m.name} to the trash`);
    if (m.kind === "picture") { const i = make("img", "pic") as HTMLImageElement; i.alt = ""; i.loading = "lazy"; i.src = thumb("material", m.file); t.append(i); } else if (m.kind === "video") { const v = make("video", "pic") as HTMLVideoElement; v.muted = v.loop = true; v.preload = "metadata"; v.src = thumb("material", m.file); t.onpointerenter = () => void v.play().catch(() => {}); t.onpointerleave = () => v.pause(); t.append(v); } else t.append(make("span", "pic word", m.kind || "file"));
    if (m.from?.site && /^https:\/\//.test(m.from.page ?? "")) { const a = make("a", "src", m.from.site) as HTMLAnchorElement; a.href = m.from.page!; a.target = "_blank"; a.rel = "noreferrer noopener"; t.append(n, a, x); } else t.append(n, x); box.append(t);
  }
  d.append(box); return d;
}
const madeFrom = (n: string) => { const p = make("div", "from cut", `Made from: ${n}`); p.title = n; return p; };
function workflow(f: Files) {
  const d = part("Workflow", many(f.agents, "agent")); if (f.from) d.append(madeFrom(f.from)); if (!f.earlier.length) d.append(make("p", "none", "No earlier workflow."));
  for (const o of f.earlier) { const l = make("div", "fline old"), t = make("span", "cut soft", o.names.join(", ")); t.title = o.names.join("\n"); const cell = make("span", "cut"); t.style.display = "block"; cell.append(t); if (o.from) { const m = madeFrom(o.from); m.classList.add("small"); cell.append(m); } l.dataset.earlier = o.file; l.append(make("span", "", new Date(o.at * 1000).toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" })), make("span", "soft", many(o.agents, "agent")), cell, button("Bring back", async b => { if (await question("Bring this workflow back?", f.agents ? "The one that stands now is kept here in its place." : "", "Bring it back")) await waits(b, act({ do: "bring_back", id: o.file })); })); d.append(l); } return d;
}
async function throwAway(what: string, id: string, t: string) { if (await question(`Move "${t}" to the trash?`, "", "Move to the trash")) await act({ do: "throw", what, id }); }
async function adding(b: HTMLButtonElement, to: string) { await waits(b, act({ do: "add", to })); }

// ---------- dropped on the page ----------
const FILM = /\.(mp4|mov|mkv|webm|avi|m4v)$/i;
async function drop(L: File[], to: string) {
  for (const f of L) {
    const w = to || (FILM.test(f.name) ? "recordings" : "materials"); busy = `${f.name}: 0%`; status();
    const r = await new Promise<{ ok: boolean; text: string }>(done => { const x = new XMLHttpRequest(); x.open("POST", "/upload"); x.setRequestHeader("Content-Type", "application/octet-stream"); x.setRequestHeader("X-Name", encodeURIComponent(f.name)); x.setRequestHeader("X-Project", encodeURIComponent(name)); x.setRequestHeader("X-To", w); x.upload.onprogress = e => { if (e.lengthComputable) { busy = `${f.name}: ${Math.round(e.loaded / e.total * 100)}%`; status(); } }; x.onload = () => done({ ok: x.status === 200, text: x.responseText }); x.onerror = () => done({ ok: false, text: "" }); x.send(f); });
    if (!r.ok) g.note(r.text || `${f.name} could not be taken`); else { const a = JSON.parse(r.text); if (a.files?.project === name) F = a.files; } busy = ""; draw();
  }
}
const status = () => { const s = g.box.querySelector(".arrives"); if (s) s.textContent = busy; };
function draw() {
  const b = g.box, top = b.parentElement?.parentElement?.scrollTop ?? 0; b.className = "files"; if (!F) { b.replaceChildren(make("p", "none", "This cannot be read now.")); return; }
  b.replaceChildren(roomOf(F), make("span", "arrives soft", busy), recordings(F), materials(F), workflow(F)); if (b.parentElement?.parentElement) b.parentElement.parentElement.scrollTop = top;
}
export async function load() { const n = name, a = await g.get(`flow/files?name=${encodeURIComponent(n)}`); if (n !== name) return; F = a?.files ?? null; if (F) name = F.project; draw(); }
export async function open(given: Given) {
  style(); g = given; const h = location.hash.split("/").slice(1).join("/"); let n = h; try { n = decodeURIComponent(h); } catch { /* a bare % */ } if (n !== name) { F = null; picked.clear(); } name = n; busy = "";
  g.tools.append(button("Open the folder", () => void g.post("reveal", { project: name }), "quiet"));
  const box = g.box; box.ondragover = e => { e.preventDefault(); box.classList.add("over"); }; box.ondragleave = e => { if (!box.contains(e.relatedTarget as Node)) box.classList.remove("over"); };
  box.ondrop = e => { e.preventDefault(); e.stopPropagation(); box.classList.remove("over"); const L = [...e.dataTransfer?.files ?? []], on = (e.target as HTMLElement).closest<HTMLElement>("[data-part]")?.dataset.part; if (L.length) void drop(L, on === "Materials" ? "materials" : ""); }; await load();
}
let soon = 0;
export function news(o: any) { if (o.type === "flow_skill" && (!o.name || o.name === name) || o.type === "desk" || o.type === "files" && o.name === name) { clearTimeout(soon); soon = window.setTimeout(() => void load(), 400); } }
