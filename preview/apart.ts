// A finished video being taken apart (engine/take_apart.py): given here, seen here row under row while the watchers find things, and read here at any moment of it.
// The wide view is the whole of it; the narrow one is the column beside the drawing once a workflow stands. Nothing here changes a workflow.
import { make, question } from "./menu.js";
import { credits } from "./credits.js";

type Any = Record<string, any>;
type Row = { n: number; from: number; to: number; begins: string; colours: [string, number][] } & Any;
export type Apart = { id: string; project: string; state: "new" | "working" | "done" | "stopped" | "failed"; why?: string; took: number; began: number; video: { title: string; seconds: number; width: number; height: number; fps: number; has_sound: boolean };
  steps: { id: string; name: string; state: "waits" | "works" | "done"; done: number; of: number }[]; rows: Row[]; layers: Any; whole?: Any; code: Any; credits: Record<string, number>; strip?: number[]; film?: boolean };
type Post = (what: string, body: object) => Promise<any | null>;
/** what the page around it does: make the workflow from it, go to the drawing; has: agents stand there already; maker: what the chat does with it */
export type Around = { post: Post; make: () => void; flow: () => void; wide: () => void; note: (t: string) => void };

const NAMES: [string, string][] = [["picture", "Picture"], ["telling", "Spoken words"], ["text", "Text on screen"], ["movement", "Movement"], ["joins", "Cuts"], ["sound", "Sound"]];
const SORT: Record<string, string> = { "filmed person": "Person", "filmed hands": "Person", "filmed place or things": "Place", photo: "Photo", "drawn flat": "Drawn", "drawn 3D or clay": "Drawn", "game world": "Game", "screen of a program": "Screen", "chart or number": "Number", map: "Map", "plain ground": "Ground", "card or panel": "Card", "mark or logo": "Mark", effect: "Effect" };
export const clock = (s: number, fine = false) => `${Math.floor(s / 60)}:${(fine ? (s % 60).toFixed(1) : String(Math.floor(s % 60))).padStart(fine ? 4 : 2, "0")}`;
const list = (x: unknown): Any[] => Array.isArray(x) ? x.filter(i => i && typeof i === "object") : [], words = (x: unknown): string[] => Array.isArray(x) ? x.map(String).filter(Boolean) : x ? [String(x)] : [];

export class Taken {
  /** the chat can make a workflow from it */
  can = true; a: Apart | null = null; at = 0; zoom = 1; has = false; maker = "";
  private box: HTMLElement; private o: Around; private video = document.createElement("video"); private pic = new Image(); private pics = 0; private shape = ""; private drawn = 0; private strips = ""; private open = new Set<string>(); private loading = 0;
  private track = make("div", "tk"); private scroll = make("div", "tkscroll"); private left = make("div", "tkl"); private right = make("div", "tkr"); private head = make("div", "head"); private now = make("div", "body rnow"); private all = make("div", "body rall"); private line = make("div", "tkat"); private rows = make("div", "tkrows");
  constructor(box: HTMLElement, o: Around) {
    this.box = box; this.o = o; this.video.controls = true; this.video.preload = "auto"; this.video.playsInline = true; this.scroll.append(this.track); this.track.append(this.rows, this.line);
    const go = () => { if (this.video.paused) return; this.at = this.video.currentTime; this.place(); this.moment(); requestAnimationFrame(go); };
    this.video.onplay = () => requestAnimationFrame(go); this.video.onseeked = () => { if (this.video.paused) { this.at = this.video.currentTime; this.place(); this.moment(); } };
    let held = false; const to = (e: PointerEvent) => { if (!this.a) return; const r = this.track.getBoundingClientRect(); this.jump((e.clientX - r.left) / r.width * this.a.video.seconds); };
    this.track.addEventListener("pointerdown", e => { if (e.button) return; held = true; this.track.setPointerCapture(e.pointerId); to(e); e.preventDefault(); }); this.track.addEventListener("pointermove", e => { if (held) to(e); });
    for (const x of ["pointerup", "pointercancel"]) this.track.addEventListener(x, () => { held = false; });
    this.scroll.addEventListener("wheel", e => { if (!e.ctrlKey) return; e.preventDefault(); this.zoomed(this.zoom * (e.deltaY < 0 ? 1.4 : 1 / 1.4), e.clientX); }, { passive: false });
    new ResizeObserver(() => { if (this.scroll.clientWidth) this.soon(); }).observe(this.scroll);
  }
  set(a: Apart | null) { const other = a?.id !== this.a?.id; this.a = a; if (other) { this.at = 0; this.zoom = 1; this.shape = ""; this.strips = ""; this.open.clear(); this.source(); } this.draw(true); }
  /** the film itself is there only while it is looked at; afterwards its kept pictures stand in its place */
  private source() { if (this.a?.film) this.video.src = `/apart/video?name=${encodeURIComponent(this.a.project)}&v=${this.a.id}`; else if (this.video.hasAttribute("src")) { this.video.removeAttribute("src"); this.video.load(); } }
  /** one finding came */
  news(o: { path?: (string | number)[]; value?: any; all?: Apart }) {
    if (o.all) { this.set(o.all); return; } if (!this.a || !o.path?.length) return; let x: any = this.a; for (const k of o.path.slice(0, -1)) x = x[k] ??= {}; x[o.path[o.path.length - 1]] = o.value; if (o.path[0] === "film" && !o.value) this.source(); this.soon();
  }
  soon() { if (!this.drawn) this.drawn = requestAnimationFrame(() => { this.drawn = 0; this.draw(); }); }
  jump(t: number, play = false) { if (!this.a) return; this.at = Math.max(0, Math.min(this.a.video.seconds - .02, t)); if (this.a.film) this.video.currentTime = this.at; this.place(); this.moment(); if (play && this.a.film) void this.video.play(); }
  rest() { this.video.pause(); }
  private still(t: number, w: number) { return `/apart/still?name=${encodeURIComponent(this.a!.project)}&v=${this.a!.id}&t=${t.toFixed(2)}&w=${w}`; }

  // ---------- giving a video ----------
  private give(small: boolean) {
    const d = make("div", `giving${small ? " small" : ""}`), i = document.createElement("input"), b = make("button", small ? "" : "main", small ? "Give a video" : "Choose a video"); i.type = "file"; i.accept = "video/*,.mkv"; i.id = "givefile"; i.hidden = true; i.onchange = () => { if (i.files?.[0]) void this.send(i.files[0]); }; b.onclick = () => i.click(); b.id = "giveb";
    if (!small) d.append(make("div", "frame"), make("b", "", "A finished video")); if (this.loading) { const p = make("div", "load"), f = make("i"); f.style.width = `${Math.round(this.loading * 100)}%`; p.append(f); d.append(p); } else d.append(b, i); if (!small && !this.loading) d.append(make("span", "faint", "or drop it here")); return d;
  }
  async send(f: File) {
    if (this.loading) return; if (this.a?.state === "working") { this.o.note("Stop the one that is being taken apart first"); return; } if (this.a && !await question(`Take "${f.name}" apart?`, "This page shows the new one then.", "Take it apart")) return;
    const name = this.a?.project ?? this.project; this.rest(); this.loading = .01; this.draw(true);
    const r = await new Promise<{ ok: boolean; text: string }>(done => { const x = new XMLHttpRequest(); x.open("POST", "/upload"); x.setRequestHeader("Content-Type", "application/octet-stream"); x.setRequestHeader("X-Name", encodeURIComponent(f.name)); x.setRequestHeader("X-Reference", encodeURIComponent(name)); x.upload.onprogress = e => { if (e.lengthComputable) { this.loading = Math.max(.01, e.loaded / e.total); const i = this.box.querySelector<HTMLElement>(".load i"); if (i) i.style.width = `${Math.round(this.loading * 100)}%`; } }; x.onload = () => done({ ok: x.status === 200, text: x.responseText }); x.onerror = () => done({ ok: false, text: "The app does not answer" }); x.send(f); });
    this.loading = 0; if (!r.ok) { this.o.note(r.text || "This file could not be taken"); this.draw(true); return; } const a = JSON.parse(r.text).apart as Apart; if (this.a?.id !== a.id) this.set(a); this.o.wide();
  }
  project = ""; /** the name of the video the workflow was made from, when what was found in it was cleared */ from = "";

  // ---------- drawing ----------
  draw(whole = false) {
    const m = document.getElementById("skillpage")!.dataset.mode!, k = `${m}|${this.a?.id ?? ""}|${this.a?.film ? 1 : 0}|${this.from}|${this.loading ? 1 : 0}`; if (whole || k !== this.shape) { this.shape = k; this.frame(m); } if (!this.a) return;
    if (m === "flow") { this.narrow(); return; } this.heading(); this.tracks(); this.place(); this.moment(true); this.over();
  }
  private frame(m: string) {
    const B = this.box; B.replaceChildren(); if (!this.a || this.loading) { const h = make("div", "head"); const from = m === "flow" && !this.a && this.from; h.append(make("b", "", from ? "Made from" : "Video")); B.append(h); if (from) { const n = make("p", "madefrom cut", from); n.title = from; B.append(n); } B.append(this.give(m === "flow")); return; }
    if (m === "flow") return; const top = make("div", "rtop"), v = make("div", "rvid"), tl = make("div", "rtl"), low = make("div", "rlow"); v.classList.toggle("up", this.a.video.height > this.a.video.width); if (this.a.film) v.append(this.video); else { this.pic.alt = ""; this.pic.draggable = false; this.pic.className = "rpic"; this.pic.removeAttribute("src"); this.pic.dataset.at = ""; v.append(this.pic); }
    const t = make("div", "rname"); t.append(make("b", "cut", this.a.video.title), make("span", "faint", `${clock(this.a.video.seconds)} · ${this.a.video.width} × ${this.a.video.height}`)); v.append(t); tl.append(this.left, this.scroll, this.right); top.append(v, tl);
    const n = make("section", "rbox"), a = make("section", "rbox"), nh = make("div", "rhead"), ah = make("div", "rhead"); nh.append(make("span", "", "At"), make("b", "rat")); ah.append(make("span", "", "Over the whole video")); n.append(nh, this.now); a.append(ah, this.all); low.append(n, a); B.append(this.head, top, low); this.now.dataset.k = "";
  }
  private heading() {
    const a = this.a!, h = this.head, on = a.state === "working", sum = Object.values(a.credits ?? {}).reduce((x, y) => x + y, 0), b = (t: string, f: () => void, cls = "", id = "") => { const x = make("button", cls, t); if (id) x.id = id; x.onclick = f; return x; }; h.replaceChildren(make("b", "", "Video"));
    for (const s of a.steps ?? []) { const c = make("span", `rstep s-${s.state}`), p = s.of ? s.done / s.of : 0; c.append(make("i"), make("span", "", s.name)); if (s.state === "works" && s.of) c.append(make("small", "", `${s.done} of ${s.of}`)); if (s.state === "works") { const e = make("em"); e.style.width = `${p * 100}%`; c.append(e); } h.append(c); }
    { const s = this.maker, c = make("span", `rstep s-${s || (this.has ? "done" : "waits")}`); c.append(make("i"), make("span", "", "Workflow")); if (s === "works") c.append(make("small", "", "being made")); h.append(c); }
    h.append(make("span", "sp")); if (a.why) h.append(make("span", "rwhy cut", a.why)); if (sum) h.append(make("span", "faint", credits(sum)));
    if (on) h.append(b("Stop", () => void this.o.post("flow/apart", { name: a.project, do: "stop" }), "", "rstop")); else if (a.state === "stopped" || a.state === "failed") h.append(b("Go on", () => void this.o.post("flow/apart", { name: a.project, do: "go" }), "main", "rgo"));
    if (this.can && a.state === "done" && this.maker !== "works") h.append(b(this.has ? "Make the workflow anew" : "Make the workflow", () => this.o.make(), this.has ? "" : "main", "rmake")); if (!on && this.maker !== "works") h.append(b("Another video", () => { const i = document.createElement("input"); i.type = "file"; i.accept = "video/*,.mkv"; i.onchange = () => { if (i.files?.[0]) void this.send(i.files[0]); }; i.click(); }, "", "rother")); if (this.has) h.append(b("Show the workflow", () => this.o.flow(), "", "rflow"));
  }
  private zoomed(z: number, x?: number) { z = Math.max(1, Math.min(12, z)); if (z === this.zoom) return; const r = this.scroll.getBoundingClientRect(), p = (x ?? r.left + r.width / 2) - r.left, s = (this.scroll.scrollLeft + p) / this.zoom; this.zoom = z; this.tracks(); this.place(); this.scroll.scrollLeft = s * z - p; }
  /** the rows under each other. What is still being looked at breathes */
  private tracks() {
    const a = this.a!, L = a.video.seconds, C = a.code ?? {}, R = a.rows ?? [], W = Math.max(200, this.scroll.clientWidth * this.zoom), on = a.state === "working", pc = (t: number) => `${t / L * 100}%`; this.track.style.width = `${this.zoom * 100}%`; const out: HTMLElement[] = [], names: HTMLElement[] = [], says: HTMLElement[] = [];
    const row = (id: string, name: string, h: number, E: (Node | null)[], say = "", cls = "") => { const r = make("div", `tr t-${id} ${cls}`), n = make("div", `tn ${cls}`, name), s = make("div", `ts ${cls}`); for (const x of [r, n, s]) x.style.height = `${h}px`; r.append(...E.filter(x => !!x) as Node[]); if (say) { const q = make("span", "", say); q.title = say; s.append(q); } out.push(r); names.push(n); says.push(s); return r; };
    const bar = (f: number, t: number, cls = "", text = "", y = 0, h = 0, title = "") => { const e = make("div", `tb ${cls}`, text); e.style.left = pc(f); e.style.width = pc(Math.max(.05, t - f)); if (h) { e.style.top = `${y}px`; e.style.height = `${h}px`; } e.title = title || text; return e; };
    const looks = (q: string) => on ? R.filter(r => r[q] === undefined && !(q === "join" && !/cut|change/.test(r.begins))).map(r => bar(r.from, r.to, "looks")) : [], waits = () => on ? [bar(0, L, "looks")] : [], short = (i: string) => a.layers?.[i]?.short ?? "";
    /** things with their seconds, laid under each other where they are seen at once */
    const lanes = (T: { from: number; to: number; text: string; cls?: string; title?: string }[], h: number, most: number, gap = .05) => { const end: number[] = [], E: HTMLElement[] = []; for (const t of T) { let k = end.findIndex(x => x <= t.from + gap); if (k < 0) k = end.length < most ? end.length : end.indexOf(Math.min(...end)); end[k] = t.to; E.push(bar(t.from, t.to, t.cls ?? "", t.text, 2 + k * h, h - 2, t.title)); } return { E, h: 4 + Math.max(1, end.length) * h }; };
    // seconds
    const step = [1, 2, 5, 10, 15, 30, 60, 120, 300].find(s => s / L * W >= 58) ?? 600, ruler: Node[] = []; for (let t = 0; t < L - step * .3; t += step) { const e = make("span", "tick", clock(t)); e.style.left = pc(t); ruler.push(e); } const rl = row("time", "", 18, ruler);
    { const z = make("span", "zooms"), m = make("button", "", "−"), p = make("button", "", "+"); m.title = "Shorter (Ctrl + wheel)"; p.title = "Longer (Ctrl + wheel)"; m.onclick = () => this.zoomed(this.zoom / 1.6); p.onclick = () => this.zoomed(this.zoom * 1.6); z.append(m, p); says[says.length - 1].append(z); } void rl;
    // the picture, and what it is made of
    const h = 58, one = Math.min(h * a.video.width / a.video.height, 62), n = Math.max(1, Math.ceil(W / Math.max(28, one))), k = `${a.id}|${n}|${!!a.strip}`; const film = make("div", "film");
    if (a.strip) for (let i = 0; i < n; i++) { const m = new Image(); m.loading = "lazy"; m.src = this.still((i + .5) * L / n, 200); m.alt = ""; m.draggable = false; film.append(m); } const kept = this.rows.querySelector<HTMLElement>(".film"); row("film", "Picture", h, a.strip ? [this.strips === k && kept ? kept : film] : waits(), short("picture")); this.strips = k;
    const G = new Map<string, { from: number; to: number; text: string }[]>(); for (const r of R) { const seen = new Map<string, string[]>(); for (const l of list(r.made?.layers)) { const s = SORT[l.kind]; if (s) seen.set(s, [...seen.get(s) ?? [], String(l.what)]); } for (const [s, w] of seen) { const T = G.get(s) ?? [], p = T[T.length - 1], t = w.join(" · "); if (p && Math.abs(p.to - r.from) < .06) { p.to = r.to; if (!p.text.split("\n").includes(t)) p.text += `\n${t}`; } else T.push({ from: r.from, to: r.to, text: t }); G.set(s, T); } }
    const order = ["Person", "Place", "Photo", "Game", "Screen", "Map", "Drawn", "Number", "Card", "Effect"], S = [...G].filter(x => order.includes(x[0])).sort((x, y) => order.indexOf(x[0]) - order.indexOf(y[0])); for (const [s, T] of S) row("layer", s, 17, T.map(t => bar(t.from, t.to, "", (t.to - t.from) / L * W > 54 ? t.text.split("\n")[0] : "", 0, 0, t.text)), "", "sub"); if (on && R.some(r => r.made === undefined)) row("layer", S.length ? "" : "Layers", 17, looks("made"), "", "sub");
    // the words
    const sound = C.sound, V: [string, number, number][] = sound?.words ?? [], sent: { from: number; to: number; text: string }[] = []; for (const [w, f, t] of V) { const p = sent[sent.length - 1]; if (p && !/[.?!]$/.test(p.text) && p.text.length < 90 && f - p.to < .9) { p.text += ` ${w}`; p.to = t; } else sent.push({ from: f, to: t, text: w }); }
    row("words", "Spoken words", 24, sound ? sent.map(s => bar(s.from, s.to, "said", s.text)) : waits(), short("telling"));
    // writing: as soon as the watchers read it; exact seconds when code has laid them beside its own reading
    const T: { from: number; to: number; text: string; cls: string; title: string }[] = C.text ? list(C.text).map((t: Any) => ({ from: t.from, to: t.to, text: t.text, cls: /big|title|number/.test(t.job) ? "big" : "", title: `${t.text}\n${t.look}` })) : R.flatMap(r => list(r.text?.writing).filter(w => w.job !== "in the scene").map(w => ({ from: r.from, to: r.to, text: String(w.text), cls: /big|title|number/.test(w.job) ? "big" : "", title: `${w.text}\n${w.look ?? ""}` })));
    { const l = lanes(T, 18, 5), r = row("text", "Text on screen", l.h, [...(C.text ? [] : looks("text")), ...l.E], short("text")); if (!T.length && !on) r.append(make("span", "none", "none")); }
    // movement: how much changes, by code, and the things that move, by the watchers
    { const M = R.flatMap(r => list(r.move?.things).map(t => { const f = Number(t.from_s), u = Number(t.to_s), ok = isFinite(f) && isFinite(u) && u >= f && f >= r.from - 1 && u <= r.to + 1; return { from: ok ? f : r.from, to: ok ? Math.max(u, f + .15) : r.to, text: "", cls: "mv", title: `${t.what}: ${t.does}` }; })).sort((x, y) => x.from - y.from), l = lanes(M, 6, 5, 0), E: Node[] = [...looks("move")];
      if (C.activity) { const top = [...C.activity].sort((x: number, y: number) => x - y)[Math.floor(C.activity.length * .97)] || 1; E.push(curve(C.activity.map((v: number) => Math.min(1, Math.sqrt(v / top))), 30)); } const r = row("move", "Movement", 34 + l.h, C.activity ? E : waits(), short("movement")); const low = make("div", "mvs"); low.append(...l.E); r.append(low); }
    // where the picture becomes another one
    { const J: Any[] = C.scenes ?? []; row("cuts", "Cuts", 26, C.scenes ? J.map(s => { const r = R.find(r => Math.abs(r.from - s.at) < .06), j = r?.join, e = make("div", `cut1${s.hard ? " hard" : ""}`, s.hard ? "" : ""); e.style.left = pc(s.from); e.style.width = `max(2px, ${pc(s.to - s.from)})`; e.title = `${s.at} s: ${j?.join ?? (s.hard ? "hard cut" : "quick change")}${j?.how ? `\n${j.how}` : ""}`; return e; }) : waits(), short("joins")); }
    { const D: number[] = sound?.db ?? []; const r = row("sound", "Sound", 40, sound ? [D.length ? waves(D, sound.every, L, V, sound.hits ?? []) : make("span", "none", sound.lost ? "not measured" : "none")] : waits(), sound ? "measured, not heard" : ""); void r; }
    const s = this.scroll.scrollLeft; this.rows.replaceChildren(...out); this.left.replaceChildren(...names); this.right.replaceChildren(...says); this.scroll.scrollLeft = s;
  }
  private place() { const a = this.a; if (!a) return; this.line.style.left = `${this.at / a.video.seconds * 100}%`; this.seen(); const b = this.box.querySelector(".rat"); if (b) b.textContent = clock(this.at, true); if (this.zoom > 1 && !this.video.paused) { const x = this.at / a.video.seconds * this.scroll.scrollWidth, s = this.scroll; if (x < s.scrollLeft || x > s.scrollLeft + s.clientWidth - 40) s.scrollLeft = x - 60; } }
  /** without the film: the kept picture of this moment. One is asked for after the other, so that pulling along the line stays quick */
  private seen() {
    if (!this.a || this.a.film || !this.a.strip || !this.pic.isConnected || this.pics) return; const t = Math.round(this.at * 3) / 3, k = t.toFixed(2); if (this.pic.dataset.at === k) return; this.pic.dataset.at = k; const id = ++this.pics; const next = () => { if (this.pics === id) { this.pics = 0; this.seen(); } }; this.pic.onload = this.pic.onerror = next; window.setTimeout(next, 1500); this.pic.src = this.still(t, 800);
  }
  /** everything that was found at this moment */
  private moment(fresh = false) {
    const a = this.a; if (!a || !this.now.isConnected) return; const t = this.at, C = a.code ?? {}, r = (a.rows ?? []).find(r => t >= r.from && t < r.to) ?? a.rows?.[a.rows.length - 1], V: [string, number, number][] = C.sound?.words ?? [], w = V.findIndex(x => t < x[2]), text = list(C.text).filter(x => t >= x.from - .05 && t <= x.to + .05), key = [r?.n, w, text.map(x => x.text).join("|"), Math.round(t * 5)].join("/"); if (!fresh && key === this.now.dataset.k) return; this.now.dataset.k = key;
    const out: HTMLElement[] = [], add = (id: string, L: (HTMLElement | string | null | false | undefined)[]) => { const M = L.filter(x => !!x) as (HTMLElement | string)[], d = make("div", "fd"), v = make("div"); d.append(make("div", "fn", NAMES.find(n => n[0] === id)![1]), v); for (const x of M) v.append(typeof x === "string" ? make("p", "", x) : x); const c = list(a.layers?.[id]?.corrections).filter(c => typeof c.at === "number" && Math.abs(c.at - t) < 1.2); for (const x of c) { const p = make("p", "fix"); p.append(make("span", "", String(x.is)), make("small", "", ` not: ${x.was}`)); v.append(p); } if (!v.childElementCount) v.append(make("p", "faint", a.state === "working" ? "looking" : "nothing")); out.push(d); };
    const two = (b: string, s: string) => { const p = make("p"); p.append(make("b", "", b)); if (s) p.append(make("span", "", ` ${s}`)); return p; }, join = (...L: unknown[]) => L.filter(x => x && String(x).toLowerCase() !== "empty" && x !== "-").join(", ");
    if (r) {
      add("picture", [...list(r.made?.layers).filter(l => l.kind !== "words").map(l => two(String(l.what), join(l.where, l.look))), r.made?.shot && make("p", "faint", join(r.made.shot, r.made.style))]);
      const f = w < 0 ? null : (() => { const p = make("p"), i0 = Math.max(0, w - 7); V.slice(i0, w + 9).forEach((x, i) => { const on = i0 + i === w && t >= x[1] - .05; p.append(make(on ? "b" : "span", on ? "word" : "", x[0]), " "); }); return p; })(); add("telling", [f, r.act?.answer && !/no words/.test(r.act.answer) && make("p", "faint", join(`${r.act.answer}${r.act.word && r.act.word !== "empty" ? `: "${r.act.word}"` : ""}`, r.act.shows))]);
      add("text", (C.text ? text : list(r.text?.writing).filter(x => x.job !== "in the scene")).map((x: Any) => two(`"${x.text}"`, join(x.job, x.where, x.look, x.comes && `comes: ${x.comes}`)))); 
      add("movement", [...list(r.move?.things).filter(x => !(Number(x.from_s) > t + .6 || Number(x.to_s) < t - .9)).map(x => two(String(x.what), String(x.does))), r.move?.camera && !/unsure/.test(r.move.camera) && make("p", "faint", `camera: ${r.move.camera}`)]);
      const s = list(C.scenes).find(s => t > s.from - .5 && t < s.to + .5), j = s && a.rows.find(x => Math.abs(x.from - s.at) < .06)?.join; if (s) add("joins", [two(j?.join ?? (s.hard ? "hard cut" : "quick change"), join(j?.how)), j?.before && make("p", "faint", `${j.before} › ${j.after}`)]);
    }
    if (C.sound) { const D: number[] = C.sound.db ?? [], d = D[Math.round(t / C.sound.every)], hit = (C.sound.hits ?? []).find((x: number) => Math.abs(x - t) < .15); add("sound", [d === undefined ? "" : `${Math.round(d)} dB${hit !== undefined ? ", a sudden louder moment" : ""}`]); } this.now.replaceChildren(...out);
  }
  /** what a layer is over the whole video: its reader's words, each sort with the seconds where it stands */
  private over() {
    const a = this.a!, k = JSON.stringify([a.whole, a.layers, a.code?.sound?.told, [...this.open]]); if (this.all.dataset.k === k && this.all.childElementCount) return; this.all.dataset.k = k; const out: HTMLElement[] = [], w = a.whole, secs = (L: unknown) => { const d = make("span", "secs"); for (const x of Array.isArray(L) ? L.slice(0, 24) : []) { const f = Number(Array.isArray(x) ? x[0] : x); if (!isFinite(f)) continue; const b = make("button", "sec", clock(f)); b.onclick = () => this.jump(f + .1); d.append(b); } return d; };
    if (w?.kind) { const d = make("div", "kindof"); d.append(make("b", "", w.kind), make("p", "", w.about ?? "")); const s = make("div", "shape"); for (const x of list(w.shape)) { const b = make("button", "sec"), f = Number(x.from); b.append(make("b", "", clock(f || 0)), make("span", "", ` ${x.job}: ${x.what}`)); b.onclick = () => this.jump((f || 0) + .05); s.append(b); } d.append(s); if (w.level) d.append(make("p", "faint", w.level)); out.push(d); }
    for (const [id, name] of NAMES) {
      const l = a.layers?.[id], told: string[] = id === "sound" ? a.code?.sound?.told ?? [] : [], d = make("div", "ov"), h = make("button", `ovh${this.open.has(id) ? " open" : ""}`), wait = a.state === "working" ? "looking" : "nothing"; h.append(make("b", "", name), make("span", l || told.length ? "" : "faint", l ? l.short ?? wait : told[0] ?? wait)); h.setAttribute("aria-expanded", String(this.open.has(id))); h.onclick = () => { if (this.open.has(id)) this.open.delete(id); else this.open.add(id); this.over(); }; d.append(h);
      if (this.open.has(id)) { const b = make("div", "ovb"); for (const x of [...told, ...words(l?.always)]) b.append(make("p", "", x)); for (const s of list(l?.kinds)) { const q = make("div", "sort"); q.append(make("b", "", String(s.name)), secs(s.at)); for (const [t, v] of [["looks", s.looks], ["where", s.where], ["comes", s.comes], ["when", s.when]] as [string, unknown][]) if (v) { const p = make("p"); p.append(make("i", "", t), make("span", "", ` ${v}`)); q.append(p); } b.append(q); } if (l?.together) b.append(make("p", "", l.together)); for (const x of words(l?.unsure)) b.append(make("p", "faint", `unsure: ${x}`)); d.append(b); } out.push(d);
    } const s = this.all.scrollTop; this.all.replaceChildren(...out); this.all.scrollTop = s;
  }
  // ---------- beside the drawing ----------
  private narrow() {
    const a = this.a!, B = this.box, h = make("div", "head"), b = make("div", "body rnar"), c = make("button", "learnt"), m = new Image(), t = make("span", "lt"); h.append(make("b", "", "Made from")); m.src = a.strip ? this.still(a.video.seconds * .05, 160) : ""; m.alt = ""; t.append(make("b", "cut", a.video.title), make("small", "", `${clock(a.video.seconds)}${a.state === "working" ? " · being taken apart" : ""}`)); c.append(m, t); c.id = "rwide"; c.onclick = () => this.o.wide(); b.append(c);
    if (a.whole?.kind) b.append(make("p", "kd", a.whole.kind)); for (const [id, name] of NAMES) { const s = id === "sound" ? "" : a.layers?.[id]?.short; if (!s) continue; const d = make("div", "nl"); d.append(make("b", "", name), make("span", "", s)); b.append(d); } B.replaceChildren(h, b);
  }
}
const NS = "http://www.w3.org/2000/svg", svg = (t: string, o: Record<string, string>) => { const e = document.createElementNS(NS, t); for (const k in o) e.setAttribute(k, o[k]); return e; };
function curve(V: number[], h: number) { const s = svg("svg", { class: "curve", viewBox: `0 0 ${Math.max(1, V.length - 1)} 1`, preserveAspectRatio: "none", height: String(h) }); s.append(svg("path", { d: `M0 1L${V.map((v, i) => `${i} ${(1 - v).toFixed(3)}`).join("L")}L${V.length - 1} 1Z` })); return s; }
/** the loudness; brighter where somebody speaks; a point over each sudden louder moment */
function waves(D: number[], every: number, L: number, V: [string, number, number][], hits: number[]) {
  const s = svg("svg", { class: "waves", viewBox: `0 0 ${L} 2`, preserveAspectRatio: "none", height: "32" }), n = 420, talk = (t: number) => V.some(w => t >= w[1] - .05 && t <= w[2] + .05), P = ["", ""]; const w = L / n;
  for (let i = 0; i < n; i++) { const t = (i + .5) * w, k = D.slice(Math.floor(i * w / every), Math.max(Math.floor(i * w / every) + 1, Math.floor((i + 1) * w / every))), v = Math.max(.03, Math.min(1, ((k.length ? Math.max(...k) : -60) + 42) / 33)); P[talk(t) ? 1 : 0] += `M${(i * w + w * .2).toFixed(3)} ${(1 - v).toFixed(3)}h${(w * .6).toFixed(3)}V${(1 + v).toFixed(3)}h-${(w * .6).toFixed(3)}Z`; }
  s.append(svg("path", { d: P[0], class: "under" }), svg("path", { d: P[1], class: "talk" })); const d = make("div", "wv"); d.append(s); for (const h of hits) if (!V.some(x => Math.abs(x[1] - h) < .12)) { const p = make("i"); p.style.left = `${h / L * 100}%`; p.title = `${h} s: a sudden louder moment`; d.append(p); } return d;
}
