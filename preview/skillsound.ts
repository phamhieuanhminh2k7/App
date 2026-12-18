// A skill's sound and resources: what it has (sound effects, music, pictures, clips, a watermark), the allowance, finding and fetching, the voice settings, the log.
// Two kinds of resources: per skill (the style's own, here) and per video (the footage: it stays with its video). Nothing that is heard is made here:
// a voice comes from the voice service, a sound only from a real file. Nothing paid or fetched starts before its plan (megabytes and credits) has been shown.
import { make, question } from "./menu.js";
import { cr, credits } from "./credits.js";
import { allowForm, type Allow, type Source } from "./skillmake.js";

type Post = (what: string, body: object) => Promise<any | null>;
export type Ctx = { post: Post; note: (t: string) => void; again: () => void; ask: (text: string) => void };
type Item = { id: string; kind: string; tags: string[]; for: string; source: { site?: string; url?: string; title?: string; author?: string }; licence: string; size_mb: number | null; length: number | null; description: string; listened: boolean | null; owner_note: string; added: string; path: string; there: boolean; given: boolean };
type Res = { allowance: Allow; sources: Source[]; free_mb: number | null; used_mb: number; items: Item[]; missing: { kind: string; tag: string; line: string }[]; kinds: Record<string, string>; credits_spent: number; refused: Line[]; folder: string; has_sound: boolean };
type Line = { when: string; what: string; from: string; mb: number; credits: number; video: string; refused: string; skill?: string };
const btn = (text: string, cls: string, fn: () => void) => { const b = make("button", cls, text) as HTMLButtonElement; b.type = "button"; b.onclick = fn; return b; };
const src = (p: string) => `/formatfile?path=${encodeURIComponent(p)}`;
const mbWords = (mb: number) => mb >= 1000 ? `${+(mb / 1000).toFixed(2)} GB` : mb >= 10 ? `${Math.round(mb)} MB` : `${+mb.toFixed(1)} MB`;
const secs = (s: number | null) => s == null ? "" : s < 60 ? `${s.toFixed(1)} s` : `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, "0")}`;
const when = (t: string) => { const m = /^(\d{4})-(\d\d)-(\d\d)[ T](\d\d):(\d\d)/.exec(t); if (!m) return t; const d = new Date(+m[1], +m[2] - 1, +m[3], +m[4], +m[5]); return `${d.toLocaleDateString("en-GB", { day: "numeric", month: "short" })}, ${m[4]}:${m[5]}`; };
const sec = (title: string, hint = "") => { const s = make("section", "fsec"); s.append(make("h2", "", title)); if (hint) s.append(make("p", "fhint", hint)); return s; };
const GROUPS: [string, string[]][] = [["Sound effects", ["sound"]], ["Music", ["music"]], ["Pictures", ["picture"]], ["Clips", ["clip"]], ["Watermark", ["watermark"]]];
const KIND_WORDS: [string, string][] = [["sound", "A sound effect"], ["music", "Music"], ["picture", "A picture (a meme, a reaction)"], ["clip", "A short clip"], ["watermark", "A watermark"]];

/** the player or the picture of one thing */
function preview(x: Item) {
  if (!x.there) return make("div", "res-miss", "The file is gone from its place");
  if (x.kind === "picture" || x.kind === "watermark") { const i = document.createElement("img"); i.src = src(x.path); i.alt = x.for || "a picture of this skill"; i.loading = "lazy"; i.className = "res-pic"; return i; }
  if (x.kind === "clip") { const v = document.createElement("video"); v.src = src(x.path); v.controls = true; v.preload = "metadata"; v.className = "res-clip"; return v; }
  const a = document.createElement("audio"); a.src = src(x.path); a.controls = true; a.preload = "none"; a.className = "res-audio"; a.setAttribute("aria-label", `Play: ${x.for || x.id}`); return a;
}
function fromWhere(x: Item) {
  if (x.given) return "Given by you";
  const s = x.source ?? {}, name = [s.title, s.author].filter(Boolean).join(" by "), site = s.site ? ` (${s.site})` : "";
  return `${name || "Unknown source"}${site}${x.licence ? ` · licence: ${x.licence}` : ""}`;
}
function itemBox(x: Item, c: Ctx, name: string, reload: () => void) {
  const b = make("div", `res-item k-${x.kind}`), w = make("div", "words"), top = make("b", "", x.for || x.id);
  w.append(top);
  const from = make("small", "res-from", fromWhere(x)); if (x.source?.url) { const a = document.createElement("a"); a.href = x.source.url; a.target = "_blank"; a.rel = "noopener noreferrer"; a.textContent = "open its page"; a.className = "res-link"; from.append(" · ", a); } w.append(from);
  w.append(make("small", "", [x.size_mb != null ? mbWords(x.size_mb) : "", secs(x.length), x.tags.length ? `for: ${x.tags.join(", ")}` : ""].filter(Boolean).join(" · ")));
  if (x.listened !== null) {
    const l = document.createElement("label"), t = document.createElement("input"); t.type = "checkbox"; t.checked = !!x.listened; l.className = `res-heard${x.listened ? " ok" : ""}`;
    l.append(t, x.listened ? "You listened to it" : "Not listened to: only measured. Nobody but you can hear it. Tick when you have.");
    t.onchange = async () => { if (!t.checked) { t.checked = true; return; } const r = await c.post("skill", { do: "res_listened", name, id: x.id }); if (r) reload(); else t.checked = false; };
    w.append(l);
  }
  const row = make("div", "row res-row"); row.append(btn("Remove", "quiet", async () => {
    if (!await question("Remove this from the skill?", `${x.for || x.id} is deleted from the skill's resources${x.given ? ". It was your own file: the original stays where you keep it" : ", and fetching it again would take storage and credits again"}.`, "Remove")) return;
    if (await c.post("skill", { do: "res_remove", name, id: x.id })) reload();
  })); w.append(row); b.append(preview(x), w); return b;
}
/** what fetching costs, said before: megabytes and credits; "Fetch" is the second step */
async function fetchOne(c: Ctx, name: string, kind: string, line: string, reload: () => void) {
  const p = await c.post("skill", { do: "fetch_plan", name, kind, line }); if (!p) return;
  const lo = p.credits_low ?? 0, hi = p.credits_high ?? 0, price = hi <= 0 ? "free" : lo < 1 ? `up to ${credits(hi)}` : `${credits(lo)} to ${credits(hi)}`;
  if (!await question(`Find and fetch: ${p.line}`, `It looks in ${String(p.source).toLowerCase()}, takes about ${mbWords(p.mb)} (never more than ${mbWords(p.mb_most)}), and a small helper model chooses: ${price}. Nothing is fetched before you press the button.`, "Find and fetch")) return;
  const r = await c.post("skill", { do: "fetch_go", name, kind, line: p.line }); if (!r) return; c.note("Looking for it...");
  for (let i = 0; i < 240; i++) {
    await new Promise(f => setTimeout(f, 2000)); const s = await c.post("skill", { do: "fetch_status", name }); const f = s?.fetching; if (!f) return;
    if (f.state !== "run") { c.note(f.words); reload(); return; }
  }
}
/** what to give: a file of the owner's own, kept as it is */
async function giveFile(c: Ctx, name: string, kind: string, what: string, reload: () => void) {
  const a = await c.post("skill", { do: "pick_files" }); const f: string[] = a?.files ?? []; if (!f.length) return;
  const r = await c.post("skill", { do: "res_give", name, file: f[0], kind, what }); if (r) { c.note("Kept."); reload(); }
}
function kindMenu(c: Ctx, name: string, reload: () => void) {
  const row = make("div", "res-add"), sel = document.createElement("select"), line = document.createElement("input"), find = btn("Find and fetch...", "main", () => { if (!line.value.trim()) { c.note("Say in a few words what you need."); line.focus(); return; } void fetchOne(c, name, sel.value, line.value.trim(), reload); }), give = btn("Give a file...", "", () => void giveFile(c, name, sel.value, line.value.trim(), reload));
  for (const [k, t] of KIND_WORDS) { const o = document.createElement("option"); o.value = k; o.textContent = t; sel.append(o); } sel.setAttribute("aria-label", "What kind of thing");
  line.placeholder = "What it is for, for example: a boom on each new card"; line.setAttribute("aria-label", "What you need"); line.maxLength = 200; line.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); find.click(); } };
  row.append(sel, line, find, give); return row;
}

// ---------- the tab: resources ----------
export function tabResources(name: string, c: Ctx, before: HTMLElement[] = []): HTMLElement {
  const box = make("div", "ftab res-tab"); let data: Res | null = null, dirty: Allow | null = null;
  const draw = () => {
    box.replaceChildren();
    if (!data) { box.append(make("p", "fhint", "Reading the resources...")); return; }
    const d = data, al = d.allowance, s1 = sec("Room, sources and price", "What this skill may keep, where it may fetch from, and what one video may cost. Changing it never removes anything.");
    const pc = al.storage_mb > 0 ? Math.min(100, d.used_mb / al.storage_mb * 100) : 100, bar = make("div", "res-bar"), fill = make("i"); fill.style.width = `${pc}%`; bar.append(fill); bar.setAttribute("role", "img"); bar.setAttribute("aria-label", `${mbWords(d.used_mb)} used of ${mbWords(al.storage_mb)}`); if (pc > 85) bar.classList.add("full");
    s1.append(make("p", "res-used", `${mbWords(d.used_mb)} used of ${mbWords(al.storage_mb)}${d.free_mb != null ? `. ${mbWords(d.free_mb)} are free on the drive.` : "."}`), bar);
    const save = btn("Save these", "main", async () => { if (!dirty) return; const r = await c.post("skill", { do: "set_allowance", name, allowance: dirty }); if (r) { c.note("The allowance is saved."); dirty = null; await load(); } }); (save as HTMLButtonElement).hidden = true;
    s1.append(allowForm(al, d.free_mb, d.sources, a => { dirty = a; (save as HTMLButtonElement).hidden = false; }), save);
    const s2 = sec("What it has", "The style's own sounds, pictures and clips. The footage and files of one video are not here: they stay with that video, in the editor.");
    if (!d.items.length) s2.append(make("div", "nothing", d.has_sound ? "Nothing yet. Fetch or give what is missing below." : "This skill has no sound, pictures or clips yet. Fetch or give some below."));
    for (const [title, kinds] of GROUPS) { const L = d.items.filter(x => kinds.includes(x.kind)); if (!L.length) continue; const g = make("div", "res-group"); g.append(make("h3", "", `${title} (${L.length})`)); for (const x of L) g.append(itemBox(x, c, name, load)); s2.append(g); }
    const s3 = sec("What is missing", d.missing.length ? "These are named by the skill and not here yet." : "");
    for (const m of d.missing) { const r = make("div", "res-miss-row"), w = make("div", "words"); w.append(make("b", "", m.line), make("small", "", `${KIND_WORDS.find(k => k[0] === m.kind)?.[1] ?? m.kind} · tag ${m.tag}`)); r.append(w, btn("Find and fetch...", "main", () => void fetchOne(c, name, m.kind, m.line, load)), btn("Give a file...", "", () => void giveFile(c, name, m.kind, m.line, load))); s3.append(r); }
    if (!d.missing.length) s3.append(make("p", "fhint", "Nothing is missing that the skill has named."));
    s3.append(make("div", "caption", "Something else"), kindMenu(c, name, load));
    const s4 = make("p", "fhint", `Two kinds of resources: the footage of one video stays with that video. What is here belongs to the skill and is used by every video made with it. ${d.credits_spent ? `Spent so far on this skill: ${credits(d.credits_spent)}.` : ""} The folder: ${d.folder}`);
    box.append(s1, s2, ...before, s3, s4);
  };
  const load = async () => { const r = await c.post("skill", { do: "resources", name }); if (r) { data = r; draw(); } }; draw(); void load(); return box;
}

// ---------- the tab: voice ----------
export function tabVoice(name: string, c: Ctx): HTMLElement {
  const box = make("div", "ftab voice-tab"), s = sec("Voices", "Which voice says which part. The voice comes from the voice service (Google's stock voices): the app never makes a voice by itself, and never imitates a real person.");
  box.append(s); const load = async () => {
    const r = await c.post("skill", { do: "voice", name }); if (!r) return; s.replaceChildren(s.children[0], s.children[1]);
    s.append(make("p", `fhint${r.key?.there ? "" : " warn-t"}`, r.key?.there ? `The voice key is at ${r.key.path}. Change it in Settings.` : `No voice key file is there (${r.key?.path ?? "not set"}). Choose it in Settings, or no voice can be made.`));
    if (!r.has) { s.append(make("div", "nothing", "This skill has no voice yet."), btn("Ask Claude to give it a voice", "", () => c.ask(`Give the skill ${name.replaceAll("_", " ")} a voice: which parts of a video are spoken, and which stock voice says each. Tell me the cost first.`))); return; }
    for (const x of r.roles as { role: string; voice: string; style: string; speed: number; says: string[] }[]) s.append(roleBox(x, r.voices));
  };
  const roleBox = (x: { role: string; voice: string; style: string; speed: number; says: string[] }, voices: { name: string; about: string }[]) => {
    const b = make("div", "voice-role"), top = make("div", "words"), sel = document.createElement("select"), style = document.createElement("input"), speed = document.createElement("input"), line = document.createElement("input"), hear = make("div", "voice-hear");
    top.append(make("b", "", x.role.replaceAll("_", " ")), make("small", "", x.says.length ? `Says: ${x.says.join(", ")}` : "Says nothing yet"));
    for (const v of voices) { const o = document.createElement("option"); o.value = v.name; o.textContent = `${v.name}: ${v.about}`; o.selected = v.name === x.voice; sel.append(o); } sel.setAttribute("aria-label", `Voice for ${x.role}`);
    style.value = x.style; style.placeholder = "How it is said, for example calm and curious"; style.maxLength = 200; style.setAttribute("aria-label", "How it is said");
    speed.type = "number"; speed.min = "0.5"; speed.max = "2"; speed.step = "0.05"; speed.value = String(x.speed); speed.setAttribute("aria-label", "Speed, 1 is normal");
    line.value = "This is how this voice sounds in your video."; line.maxLength = 300; line.setAttribute("aria-label", "The line to hear");
    const save = btn("Save", "", async () => { const r = await c.post("skill", { do: "set_voice", name, role: x.role, voice: sel.value, style: style.value, speed: +speed.value }); if (r) { c.note("The voice is saved."); void load(); } });
    const ear = btn("Hear a sample", "main", async () => {
      const body = { name, text: line.value, voice: sel.value, style: style.value, speed: +speed.value }, p = await c.post("skill", { do: "sample_plan", ...body }); if (!p) return;
      if (!p.key?.there) { c.note("There is no voice key file: choose it in Settings first."); return; }
      if (p.credits > 0 && !await question("Make this sample?", `It reads ${p.chars} characters through the voice service and costs ${credits(p.credits)}. The same line with the same voice is never paid twice.`, `Make it (${credits(p.credits)})`)) return;
      (ear as HTMLButtonElement).disabled = true; ear.textContent = "Making it..."; const r = await c.post("skill", { do: "sample_go", ...body }); (ear as HTMLButtonElement).disabled = false; ear.textContent = "Hear a sample";
      if (!r) return; if (!r.ok) { c.note(`${r.stopped?.words ?? "The voice service did not answer"}${r.stopped?.detail ? `: ${r.stopped.detail}` : ""}. Nothing was made.`); return; }
      hear.replaceChildren(); const a = document.createElement("audio"); a.src = src(r.file); a.controls = true; a.autoplay = true; a.setAttribute("aria-label", "The sample"); hear.append(a, make("small", "", `${secs(r.length)} · ${r.paid ? credits(r.credits) : "made before: not paid again"}`));
    });
    const grid = make("div", "voice-grid"); const cell = (l: string, e: HTMLElement) => { const f = make("label", "voice-f"); f.append(make("span", "caption", l), e); return f; };
    grid.append(cell("Voice", sel), cell("How it is said", style), cell("Speed", speed)); const row = make("div", "row"); row.append(save);
    const l2 = make("div", "voice-line"); l2.append(cell("A line to hear", line), ear);
    b.append(top, grid, row, l2, hear); return b;
  };
  void load(); return box;
}

// ---------- the log ----------
export function logTable(lines: Line[], withSkill: boolean): HTMLElement {
  const w = make("div", "ftable-wrap"), t = document.createElement("table"), hr = t.createTHead().insertRow(), heads = ["When", "What", "From", "Size", "Credits", ...(withSkill ? ["Skill"] : [])]; t.className = "ftable log-table";
  for (const h of heads) hr.append(Object.assign(document.createElement("th"), { textContent: h })); const tb = t.createTBody();
  for (const x of lines) {
    const r = tb.insertRow(), cell = (v: string | HTMLElement, label: string) => { const e = r.insertCell(); e.append(v); e.dataset.label = label; return e; };
    cell(when(x.when), "When"); const wh = cell(x.what, "What"); if (x.refused) { wh.append(make("small", "warn-t", `Not done: ${x.refused}`)); r.classList.add("refused"); }
    cell(x.from, "From"); cell(x.mb ? mbWords(x.mb) : "", "Size"); cell(x.refused ? "" : credits(x.credits, ""), "Credits"); if (withSkill) cell((x.skill ?? "").replaceAll("_", " "), "Skill");
  }
  w.append(t); return w;
}
export function tabLog(name: string, c: Ctx): HTMLElement {
  const box = make("div", "ftab log-tab"), s = sec("Downloads and paid calls", "Every file fetched and every call to the voice service for this skill: what, from where, how big, how many credits, when. A line that says \"Not done\" was refused and cost nothing.");
  box.append(s); void c.post("skill", { do: "log", name }).then(r => { if (!r) return; const L: Line[] = r.lines ?? []; if (!L.length) { s.append(make("div", "nothing", "Nothing has been fetched or paid for this skill yet.")); return; } const sum = L.reduce((n, x) => n + (x.refused ? 0 : x.credits || 0), 0), mb = L.reduce((n, x) => n + (x.refused ? 0 : x.mb || 0), 0); s.append(make("p", "res-used", `Together: ${credits(sum, "nothing paid")} and ${mbWords(mb)} fetched.`), logTable(L, false)); }); return box;
}
export { cr };
