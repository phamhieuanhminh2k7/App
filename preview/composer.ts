// The box where the owner writes to Claude. What they point at (a thing in the picture, a moment, a shot, a line, a sound, a
// subagent, a file) becomes a small chip inside the sentence, so one message can name several things exactly.
// Every change goes through the browser's own editing commands: then Ctrl+Z works for chips as for words.
import * as player from "./player.js";
import { make } from "./menu.js";

export type Mention = { kind: string; id: string; label: string; about: string; at?: number; crop?: string; whole?: string; file?: string; thumb?: string; up?: boolean };
export type Group = { caption: string; list: (Mention & { hint?: string })[] };
const ICON: Record<string, string> = { thing: "◧", area: "⬚", moment: "▶", shot: "▣", line: "▦", sound: "♪", agent: "☺", recording: "●", file: "▤" };
const KIND: Record<string, string> = { thing: "In the picture", area: "Part of the picture", moment: "Moment", shot: "Shot", line: "Voice line", sound: "Sound", agent: "Subagent", recording: "Recording", file: "File" };
const ZW = "\u200b", HTML = "text/html", SP = /^[ \u00a0]$/;
export const clock = (t: number) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;
const kept = new Map<string, Mention>(), inLog = new WeakMap<HTMLElement, Mention>();
let box: HTMLElement, saved: Range | null = null, composing = false, seq = 0, changed = () => {}, sources: (() => Group[] | Promise<Group[]>)[] = [];
export let noting = false;

// ---------- chips ----------
function chipOf(m: Mention, k = "") {
  const c = make("span", `chip ${m.kind}`); c.append(make("i", "", ICON[m.kind] ?? "•"), make("span", "", m.label));
  if (k) { c.contentEditable = "false"; c.dataset.k = k; } else { c.tabIndex = 0; inLog.set(c, m); c.setAttribute("role", "button"); }
  c.setAttribute("aria-label", `${KIND[m.kind] ?? m.kind}: ${m.label}${m.at !== undefined ? ` at ${clock(m.at)}` : ""}`); return c;
}
const mentionOf = (c: HTMLElement) => c.dataset.k ? kept.get(c.dataset.k) : inLog.get(c);
/** the text of a sent message with its chips: [1], [2]... are the places */
export function said(to: HTMLElement, text: string, L: Mention[]) {
  for (const p of text.split(/(\[\d+\])/)) { const n = /^\[(\d+)\]$/.exec(p), m = n ? L[+n[1] - 1] : undefined; to.append(m ? chipOf(m) : p); }
}

// ---------- the card over a chip ----------
const card = make("div", "chipcard"); card.hidden = true; let cardFor: HTMLElement | null = null;
function showCard(c: HTMLElement) {
  const m = mentionOf(c); if (!m || cardFor === c) return; cardFor = c; card.replaceChildren(); const pic = m.crop || (m.file && m.kind === "area" ? `/mark/${m.file}` : m.thumb ? `/mark/${m.thumb}` : "");
  if (pic) { const im = make("img") as HTMLImageElement; im.src = pic; im.alt = ""; card.append(im); }
  card.append(make("small", "", KIND[m.kind] ?? m.kind), make("b", "", m.label)); if (m.id && m.id !== m.label && !m.up && m.kind !== "moment") card.append(make("code", "", m.id));
  if (m.at !== undefined) card.append(make("small", "", `At ${clock(m.at)} (${m.at.toFixed(2)} s). Click to go there`));
  if (["agent", "line", "recording", "file", "sound"].includes(m.kind) && m.about) card.append(make("p", "", m.about.length > 220 ? m.about.slice(0, 220) + "…" : m.about));
  document.body.append(card); card.hidden = false; const r = c.getBoundingClientRect(), z = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--z")) || 1; card.style.zoom = String(z);
  const w = card.offsetWidth * z, h = card.offsetHeight * z; card.style.left = `${Math.max(8, Math.min(r.left, innerWidth - w - 8)) / z}px`; card.style.top = `${(r.top - h - 8 > 8 ? r.top - h - 8 : r.bottom + 8) / z}px`;
}
function hideCard() { cardFor = null; card.hidden = true; }
const chipAt = (e: Event) => (e.target as HTMLElement | null)?.closest?.<HTMLElement>(".chip") ?? null;
addEventListener("mouseover", e => { const c = chipAt(e); if (c) showCard(c); else if (cardFor) hideCard(); });
addEventListener("focusin", e => { const c = chipAt(e); if (c) showCard(c); else if (cardFor) hideCard(); });
addEventListener("scroll", hideCard, true);
addEventListener("click", e => { const c = chipAt(e), m = c && mentionOf(c); if (m?.at !== undefined && player.plan) { player.play(false); player.jump(m.at); } });
addEventListener("keydown", e => { const c = chipAt(e); if (c && !c.dataset.k && e.key === "Enter") c.click(); });

// ---------- where the caret is, and what lies beside it ----------
const sel = () => getSelection()!;
const inside = () => { const s = sel(); return !!s.rangeCount && box.contains(s.anchorNode); };
/** what lies right before (-1) or after (1) the caret: a chip, a character, or nothing */
function beside(dir: -1 | 1): HTMLElement | string | null {
  const s = sel(); if (!s.rangeCount || !box.contains(s.focusNode)) return null; let n: Node | null = s.focusNode, o = s.focusOffset;
  if (n instanceof Text) { if (dir < 0 ? o > 0 : o < n.length) return n.data[dir < 0 ? o - 1 : o]; } else { n = n!.childNodes[dir < 0 ? o - 1 : o] ?? null; if (n) return look(n, dir); n = s.focusNode; }
  for (let x: Node | null = n; x && x !== box; x = x.parentNode) { const y = dir < 0 ? x.previousSibling : x.nextSibling; if (y) return look(y, dir); }
  return null;
}
function look(n: Node, dir: -1 | 1): HTMLElement | string | null {
  if (n instanceof HTMLElement && n.classList.contains("chip")) return n; if (n.nodeName === "BR") return "\n";
  if (n instanceof Text) { if (n.length) return n.data[dir < 0 ? n.length - 1 : 0]; const y = dir < 0 ? n.previousSibling : n.nextSibling; return y ? look(y, dir) : null; }
  const c = dir < 0 ? n.lastChild : n.firstChild; return c ? look(c, dir) : "\n";
}
const move = (dir: -1 | 1, extend: boolean) => sel().modify(extend ? "extend" : "move", dir < 0 ? "backward" : "forward", "character");
/** one step over a chip and the invisible space after it */
function step(dir: -1 | 1, extend: boolean) {
  for (let i = 0; i < 4; i++) { const x = beside(dir); move(dir, extend); if (x === ZW) continue; if (x instanceof HTMLElement && dir > 0 && beside(1) === ZW) move(1, extend); return; }
}
function keep() { if (inside()) saved = sel().getRangeAt(0).cloneRange(); }
/** the caret where it was last in the box, or at the end */
function place() {
  const r = saved && box.contains(saved.startContainer) ? saved : (() => { const x = document.createRange(); x.selectNodeContents(box); x.collapse(false); return x; })();
  const at = r.cloneRange(); at.collapse(false);              // after Ctrl+Z the browser leaves the brought-back chip selected: never write over it
  box.focus({ preventScroll: true }); const s = sel(); s.removeAllRanges(); s.addRange(at);
}
const run = (what: string, value = "") => document.execCommand(what, false, value);
const chipHtml = (x: Mention & { hint?: string }) => { const k = `m${++seq}`, { hint: _, ...m } = x; kept.set(k, m); return chipOf(m, k).outerHTML + ZW; };
/** a chip at the caret; the caret goes right after it (the browser would leave it before) */
function chipIn(m: Mention) {
  run("insertHTML", chipHtml(m)); const c = box.querySelector(`[data-k="m${seq}"]`); if (!c) return; const n = c.nextSibling, r = document.createRange();
  if (n instanceof Text && n.data.startsWith(ZW)) r.setStart(n, 1); else r.setStartAfter(c); r.collapse(true); const s = sel(); s.removeAllRanges(); s.addRange(r);
}
function typeText(t: string) { t.replace(/\r/g, "").split("\n").forEach((l, i) => { if (i) run("insertLineBreak"); if (l) run("insertText", l); }); }

// ---------- putting things in ----------
/** a chip at the caret, or where the caret was last. line: on a line of its own (a note while watching) */
export function point(m: Mention, line = false) {
  place(); remember(m);
  if (line) { const b = beside(-1); if (b !== null && b !== "\n") run("insertLineBreak"); }
  else { const b = beside(-1); if (typeof b === "string" && b !== "\n" && !SP.test(b) && b !== ZW) run("insertText", " "); }
  chipIn(m); if (!SP.test(String(beside(1)))) run("insertText", " "); keep(); changed(); box.scrollTop = box.scrollHeight;
}
export function noteStarted(playing: boolean) { noting = playing; hint(); }
function hint() { const h = document.getElementById("hint"); if (h) h.hidden = !noting; }

// ---------- reading it out ----------
export function read(): { text: string; mentions: Mention[] } {
  let text = ""; const L: Mention[] = [];
  const go = (n: Node) => {
    for (const c of n.childNodes) {
      if (c instanceof HTMLElement && c.classList.contains("chip")) { const m = kept.get(c.dataset.k ?? ""); if (!m) continue; let i = L.findIndex(x => x === m || (x.kind === m.kind && x.id === m.id && m.kind !== "area" && m.kind !== "moment") || (m.kind === "moment" && x.kind === "moment" && x.at === m.at)); if (i < 0) i = L.push(m) - 1; text += `[${i + 1}]`; }
      else if (c instanceof Text) text += c.data.replaceAll(ZW, "").replaceAll("\u00a0", " ");
      else if (c.nodeName === "BR") text += "\n";
      else { if (/^(DIV|P)$/.test(c.nodeName) && text && !text.endsWith("\n")) text += "\n"; go(c); }
    }
  };
  go(box); return { text: text.replace(/[ \t]+\n/g, "\n").trim(), mentions: L };
}
// ---------- the box as notes for the crew ----------
export type Note = { at: number | null; text: string; about: string };
const NOT_FOR_CREW: Record<string, string> = { file: "files", area: "dragged boxes", recording: "recordings", agent: "crew agents" };
/** the second a chip stands for: a moment's own, the middle of an item's time */
function midOf(m: Mention): number | undefined {
  const p = player.plan; if (m.kind === "moment" || !p) return m.at; let x: { a: number; b: number } | undefined;
  if (m.kind === "line") x = p.say.find(l => l.id === m.id); else if (m.kind === "sound") x = p.sounds.flatMap(t => t.items).find(i => i.id === m.id); else if (m.kind === "thing" || m.kind === "shot") x = player.items?.get(m.id);
  return x ? Math.round((x.a + x.b) * 50) / 100 : m.at;
}
/** every line one note; its chips give the moment and the exact item. blocked: what the crew cannot take. moments: lines with a moment and words */
export function notes(): { notes: Note[]; said: string; blocked: string[]; moments: number } {
  const { text, mentions: L } = read(), out: Note[] = [], blocked = new Set<string>(); let moments = 0;
  for (const line of text.split("\n")) {
    const ms = [...line.matchAll(/\[(\d+)\]/g)].map(x => L[+x[1] - 1]).filter(m => m !== undefined), words = line.replace(/\[(\d+)\]/g, (_, n) => L[+n - 1]?.label ?? "").replace(/\s+/g, " ").trim();
    if (!words) continue; for (const m of ms) if (NOT_FOR_CREW[m.kind]) blocked.add(NOT_FOR_CREW[m.kind]);
    const at = ms.map(midOf).find(t => t !== undefined); if (ms.some(m => m.kind === "moment") && line.replace(/\[(\d+)\]/g, "").trim()) moments++;
    out.push({ at: at === undefined ? null : Math.round(at * 100) / 100, text: words, about: ms.filter(m => m.kind !== "moment" && !NOT_FOR_CREW[m.kind]).map(m => m.about).join("; ") });
  }
  return { notes: out, said: out.map(n => n.text).join("\n"), blocked: [...blocked], moments };
}
export const empty = () => !box.querySelector(".chip") && !box.textContent!.replaceAll(ZW, "").trim();
export const snapshot = () => box.innerHTML;
/** after sending: empty, with one more Ctrl+Z to get it back */
export function clear() { box.focus({ preventScroll: true }); run("selectAll"); run("delete"); if (box.childNodes.length && empty()) box.replaceChildren(); saved = null; noting = false; hint(); changed(); }
export function restore(html: string) { if (!empty()) return; box.focus(); run("insertHTML", html); changed(); }
export function put(t: string) { box.focus(); run("selectAll"); typeText(t); changed(); }
export function focus() { place(); }

// ---------- copy and paste, chips included ----------
function cutOut(e: ClipboardEvent, cut: boolean) {
  const s = sel(); if (!s.rangeCount || s.isCollapsed || !inside()) return; e.preventDefault(); const f = s.getRangeAt(0).cloneContents(), d = make("div");
  const go = (n: Node, to: HTMLElement) => { for (const c of [...n.childNodes]) { if (c instanceof HTMLElement && c.classList.contains("chip")) { const m = kept.get(c.dataset.k ?? ""); if (m) { const x = make("span", "", m.label); x.dataset.m = JSON.stringify(m); to.append(x); } } else if (c instanceof Text) to.append(c.data.replaceAll(ZW, "")); else if (c.nodeName === "BR") to.append(make("br")); else go(c, to); } };
  go(f, d); e.clipboardData!.setData("text/plain", d.innerText); e.clipboardData!.setData(HTML, d.innerHTML); if (cut) run("delete");
}
function paste(e: ClipboardEvent) {
  const d = e.clipboardData; if (!d || d.files.length) return;                       // pictures and files: the window takes them in
  e.preventDefault(); e.stopPropagation(); const h = d.getData(HTML);
  if (h.includes("data-m=")) {
    const doc = new DOMParser().parseFromString(h, HTML);
    const go = (n: Node) => { for (const c of [...n.childNodes]) { if (c instanceof HTMLElement && c.dataset.m) { try { const m = JSON.parse(c.dataset.m) as Mention; if (m && typeof m.label === "string" && typeof m.kind === "string") chipIn(m); } catch { /* not ours */ } } else if (c instanceof Text) typeText(c.data); else if (c.nodeName === "BR") run("insertLineBreak"); else go(c); } };
    go(doc.body);
  } else typeText(d.getData("text/plain"));
  changed();
}

// ---------- the @ list ----------
const pop = make("div", "menu mentions"); pop.id = "mention-list"; pop.setAttribute("role", "listbox"); pop.hidden = true;
let moved = false, rows: { m: Mention; el: HTMLElement }[] = [], active = 0, asked = 0, where: { node: Text; from: number; q: string } | null = null;
const recent = (): string[] => { try { return JSON.parse(localStorage.getItem("mentioned") ?? "[]"); } catch { return []; } };
function remember(m: Mention) { if (m.kind === "moment" || m.kind === "area") return; const k = `${m.kind}:${m.id}`; localStorage.setItem("mentioned", JSON.stringify([k, ...recent().filter(x => x !== k)].slice(0, 40))); }
function typed() {
  const s = sel(); if (composing || !s.isCollapsed || !(s.focusNode instanceof Text) || !box.contains(s.focusNode)) return null;
  const t = s.focusNode.data.slice(0, s.focusOffset), m = /(?:^|[\s\u200b(])@([^@\n\u200b]{0,40})$/.exec(t); return m ? { node: s.focusNode, from: s.focusOffset - m[1].length - 1, q: m[1] } : null;
}
export const listOpen = () => !pop.hidden;
function shut() { pop.hidden = true; where = null; box.removeAttribute("aria-activedescendant"); box.setAttribute("aria-expanded", "false"); }
/** the list for what was typed after @: what the video knows at once, what the app is asked for (the crew, the recordings) a moment later */
function lookUp(): Promise<void> {
  const w = typed(); if (!w) { shut(); return Promise.resolve(); } where = w; const n = ++asked, parts = sources.map(f => { try { return f(); } catch { return []; } });
  draw(w, parts.map(p => p instanceof Promise ? [] : p).flat(), parts.some(p => p instanceof Promise));
  return latest = Promise.all(parts.map(p => Promise.resolve(p).catch(() => []))).then(G => { if (n === asked && where) draw(w, G.flat(), false); });
}
let latest: Promise<void> = Promise.resolve();
function draw(w: NonNullable<ReturnType<typeof typed>>, G: Group[], more: boolean) {
  const q = w.q.toLowerCase().trim(), R = recent(), rank = (m: Mention) => { const i = R.indexOf(`${m.kind}:${m.id}`); return i < 0 ? 999 : i; }, was = moved ? rows[active]?.m : undefined;
  pop.replaceChildren(); rows = [];
  // what is called so comes first: its name starts with what was typed, then has it in its name, then only in its details
  const fit = (m: Mention & { hint?: string }) => { const l = m.label.toLowerCase(); return !q ? 0 : l.startsWith(q) || l.split(/\s+/).some(w => w.startsWith(q)) ? 0 : l.includes(q) ? 1 : `${m.id} ${m.hint ?? ""}`.toLowerCase().includes(q) ? 2 : 9; };
  const best = (g: Group) => Math.min(9, ...g.list.map(fit));
  for (const g of [...G].sort((a, b) => best(a) - best(b))) {
    const L = g.list.filter(m => fit(m) < 9).map((m, i) => ({ m, i })).sort((a, b) => fit(a.m) - fit(b.m) || rank(a.m) - rank(b.m) || a.i - b.i).slice(0, q ? 8 : 6); if (!L.length) continue;
    pop.append(make("div", "caption", g.caption));
    for (const { m } of L) { const r = make("div", "choice"); r.id = `mention-${rows.length}`; r.setAttribute("role", "option"); const t = make("span", "words"); t.append(make("span", "head", m.label)); if (m.hint) t.append(make("small", "", m.hint)); r.append(make("span", "icon", ICON[m.kind] ?? "•"), t); const k = rows.length; r.onpointerdown = e => e.preventDefault(); r.onclick = () => pick(k); r.onpointermove = () => { if (active !== k) { moved = true; mark(k); } }; rows.push({ m, el: r }); pop.append(r); }
  }
  if (!rows.length) { if (more) return; if (/\s/.test(w.q)) { shut(); return; } pop.append(make("p", "", w.q ? `Nothing called "${w.q}" here.` : "Nothing to mention yet.")); }
  if (!pop.isConnected) document.body.append(pop); pop.hidden = false; box.setAttribute("aria-expanded", "true"); mark(Math.max(0, rows.findIndex(r => r.m === was))); spot();
}
function mark(k: number) { active = k; rows.forEach((r, i) => { r.el.classList.toggle("on", i === k); r.el.setAttribute("aria-selected", String(i === k)); }); const r = rows[k]; if (r) { box.setAttribute("aria-activedescendant", r.el.id); r.el.scrollIntoView({ block: "nearest" }); } }
function spot() {
  const z = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--z")) || 1, s = sel(), b = box.getBoundingClientRect(); let r = s.rangeCount ? s.getRangeAt(0).getBoundingClientRect() : b; if (!r.height) r = b;
  const w = Math.min(330 * z, innerWidth - 16); pop.style.zoom = String(z); pop.style.width = `${w / z}px`; pop.style.left = `${Math.max(8, Math.min(r.left - 12, innerWidth - w - 8)) / z}px`; pop.style.top = "auto"; pop.style.bottom = `${(innerHeight - r.top + 6) / z}px`; pop.style.maxHeight = `${Math.min(380 * z, r.top - 16) / z}px`;
}
function pick(k: number) {
  const r = rows[k], w = where; if (!r || !w || !w.node.isConnected) { shut(); return; } shut(); box.focus({ preventScroll: true });
  const x = document.createRange(), end = Math.min(w.node.length, w.from + 1 + w.q.length); x.setStart(w.node, w.from); x.setEnd(w.node, end); const s = sel(); s.removeAllRanges(); s.addRange(x);
  remember(r.m); chipIn(r.m); if (!SP.test(String(beside(1)))) run("insertText", " "); keep(); changed();
}

export function start(o: { changed: () => void; send: () => void; crew: () => void; sources: (() => Group[] | Promise<Group[]>)[]; leave: () => void }) {
  box = document.getElementById("say")!; changed = () => { box.classList.toggle("blank", empty()); o.changed(); }; sources = o.sources; card.className = "chipcard";
  box.setAttribute("aria-autocomplete", "list"); box.setAttribute("aria-controls", "mention-list"); box.setAttribute("aria-expanded", "false");
  box.addEventListener("compositionstart", () => { composing = true; shut(); }); box.addEventListener("compositionend", () => { composing = false; void lookUp(); });
  box.addEventListener("input", () => { changed(); keep(); moved = false; if (!composing) void lookUp(); });
  box.addEventListener("keydown", e => {
    if (e.isComposing || e.keyCode === 229) return; const open = listOpen();
    if (open && (e.key === "ArrowDown" || e.key === "ArrowUp")) { e.preventDefault(); moved = true; if (rows.length) mark((active + (e.key === "ArrowDown" ? 1 : -1) + rows.length) % rows.length); return; }
    if (open && (e.key === "Enter" || e.key === "Tab") && rows.length) { e.preventDefault(); pick(active); return; }
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey) && !e.shiftKey) { e.preventDefault(); if (noting) { noting = false; hint(); } o.crew(); return; }      // Ctrl+Enter: to the crew, whoever is chosen
    const w0 = typed(); if (!open && (e.key === "Enter" || e.key === "Tab") && !e.shiftKey && w0?.q) { e.preventDefault(); void lookUp().then(() => latest).then(() => { const w = typed(); if (w?.node !== w0.node || w.q !== w0.q) return; if (rows.length && listOpen()) pick(active); else if (e.key === "Enter") o.send(); }); return; }      // typed faster than the list came
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); if (open) shut(); else { if (noting) { noting = false; hint(); } box.blur(); o.leave(); } return; }
    if (e.key === "Enter" && e.shiftKey) { e.preventDefault(); run("insertLineBreak"); return; }
    if (e.key === "Enter") { e.preventDefault(); if (noting) { noting = false; hint(); box.blur(); player.play(true); return; } o.send(); return; }
    const plain = !e.ctrlKey && !e.metaKey && !e.altKey;
    if (plain && /^[.,;:!?)]$/.test(e.key) && sel().isCollapsed) { const s = sel(), n = s.focusNode, o = s.focusOffset; if (n instanceof Text && o >= 2 && SP.test(n.data[o - 1]) && n.data[o - 2] === ZW) { const r = document.createRange(); r.setStart(n, o - 1); r.setEnd(n, o); s.removeAllRanges(); s.addRange(r); run("delete"); e.preventDefault(); run("insertText", e.key); return; } }      // no space between a chip and a full stop
    if ((e.key === "ArrowLeft" || e.key === "ArrowRight") && plain) { const d = e.key === "ArrowLeft" ? -1 : 1, x = beside(d); if (x instanceof HTMLElement || x === ZW) { e.preventDefault(); step(d, e.shiftKey); } return; }
    if ((e.key === "Backspace" || e.key === "Delete") && sel().isCollapsed && !e.ctrlKey) {
      const d = e.key === "Backspace" ? -1 : 1, x = beside(d);
      if (x instanceof HTMLElement || (x === ZW && d < 0)) { e.preventDefault(); step(d, true); run("delete"); changed(); }
    }
  });
  box.addEventListener("keyup", keep); box.addEventListener("mouseup", keep); box.addEventListener("blur", () => setTimeout(() => { if (document.activeElement !== box) shut(); }, 120));
  document.addEventListener("selectionchange", () => { if (inside()) { keep(); if (listOpen()) void lookUp(); } });
  box.addEventListener("copy", e => cutOut(e, false)); box.addEventListener("cut", e => { cutOut(e, true); changed(); }); box.addEventListener("paste", paste);
  box.addEventListener("drop", e => { if (!e.dataTransfer?.types.includes("Files")) e.preventDefault(); });
  addEventListener("resize", () => { if (listOpen()) spot(); }); changed();
}
