// The settings: the look, where finished videos go, Claude, the voice key, the phone. The page History opens from here.
import { make } from "./menu.js";
import { setRate } from "./credits.js";

type Look = { theme: string; accent: string; text: string };
type Post = (what: string, body: object) => Promise<any | null>;
let post: Post, S: Record<string, any> = {}, folder = "";
const root = document.documentElement, light = matchMedia("(prefers-color-scheme: light)"), $ = <T extends HTMLElement>(s: string) => document.querySelector(s) as T;
const ACCENTS: [string, string][] = [["clay", "Clay"], ["blue", "Blue"], ["green", "Green"], ["violet", "Violet"], ["rose", "Rose"]];
export function start(p: Post) { post = p; }
/** the folder Claude works in */
export function folderIs(f: string) { if (folder === f) return; folder = f; if (document.querySelector("#prefs .settings")) draw(); }

// ---------- the look ----------
function apply(l: Partial<Look>) {
  const t = l.theme === "system" ? (light.matches ? "light" : "dark") : l.theme === "light" ? "light" : "dark";
  root.dataset.theme = t; root.dataset.accent = l.accent || "clay"; root.dataset.text = l.text || "normal"; dispatchEvent(new Event("theme"));
}
const kept = (): Partial<Look> => { try { return JSON.parse(localStorage.getItem("look") || "{}"); } catch { return {}; } };
apply(kept()); light.addEventListener("change", () => apply(S.theme ? S as Look : kept()));
/** the settings from the server: at the start and after every change */
export function settings(s: Record<string, any>) {
  S = { ...S, ...s }; setRate(S.credits_per_dollar); apply(S as Look); localStorage.setItem("look", JSON.stringify({ theme: S.theme, accent: S.accent, text: S.text })); if (document.querySelector("#prefs .settings")) draw();
}
async function change(k: string, v: any) { const was = S[k]; settings({ [k]: v }); if (await post("settings", { [k]: v }) === null) settings({ [k]: was }); }

// ---------- the page ----------
function row(label: string, _about: string, control: HTMLElement) { const r = make("div", "set"), w = make("div", "words"); w.append(make("b", "", label)); r.append(w, control); return r; }
function pickOne(k: string, L: [number, string][]) { const s = make("div", "levels"); for (const [v, t] of L) { const b = make("button", S[k] === v ? "on" : "", t); b.setAttribute("aria-pressed", String(S[k] === v)); b.onclick = () => void change(k, v); s.append(b); } return s; }
function toggle(k: string, label: string, about: string) {
  const b = make("button", "switch"); b.setAttribute("role", "switch"); b.setAttribute("aria-checked", String(!!S[k])); b.setAttribute("aria-label", label); b.onclick = () => void change(k, !S[k]); return row(label, about, b);
}
type Door = { on: boolean; address: string; code: string; until: number; page: string; pages: string[]; lead: string; problem: string; phones: { id: string; name: string; at: number; seen: number }[] };
/** the phone: its door on this PC (engine/phone_app.py), the pairing code, the paired phones */
function phone(s: HTMLElement) {
  const d = (S.phone_door ?? {}) as Partial<Door>, go = async (body: object) => { const a = await post("phone", body); if (a?.phone) settings({ phone_door: a.phone }); }, when = (t: number) => new Date(t * 1000).toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  const b = make("button", "switch"); b.setAttribute("role", "switch"); b.setAttribute("aria-checked", String(!!d.on)); b.setAttribute("aria-label", "Phone app"); b.onclick = () => void go({ do: d.on ? "off" : "on" }); s.append(row("Phone app", "", b));
  if (d.problem) s.append(row(d.problem, "", make("span")));
  if (d.on) {
    const at = make("div", "where"), a = make("code", "", d.address || "None"); a.style.userSelect = "text"; at.append(a); s.append(row("Address", "", at));
    const cw = make("div", "where"), live = !!d.code && (d.until ?? 0) * 1000 > Date.now(), c = make("code", "", live ? `${d.code!.slice(0, 3)} ${d.code!.slice(3)}` : "None"), n = make("button", "", "New code"); if (live) { c.style.fontSize = "20px"; c.style.color = "var(--text)"; c.style.userSelect = "text"; } n.onclick = () => void go({ do: "code" });
    cw.append(c, ...(live ? [make("span", "", `until ${new Date(d.until! * 1000).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}`)] : []), n); s.append(row("Pairing code", "", cw));
    if ((d.pages?.length ?? 0) > 1) { const p = make("div", "levels"); for (const x of d.pages!) { const o = make("button", d.page === x ? "on" : "", x.toUpperCase()); o.setAttribute("aria-label", `Design ${x.toUpperCase()}`); o.setAttribute("aria-pressed", String(d.page === x)); o.onclick = () => void go({ do: "page", page: x }); p.append(o); } s.append(row("Design", "", p)); }
  }
  for (const p of d.phones ?? []) { const w = make("div", "where"), x = make("button", "", "Remove"); x.setAttribute("aria-label", `Remove ${p.name}, paired ${when(p.at)}`); x.onclick = () => void go({ do: "remove", id: p.id }); w.append(make("code", "", `Last seen ${when(p.seen)}`), x); s.append(row(p.name, "", w)); }
}
/** the page */
export function draw() {
  const page = make("div", "settings"), sec = (t: string) => { const s = make("section"); s.append(make("h2", "", t)); page.append(s); return s; };
  page.append(make("h1", "", "Settings"));
  const look = sec("Look"), tiles = make("div", "tiles"); tiles.setAttribute("role", "radiogroup"); tiles.setAttribute("aria-label", "Theme");
  for (const [k, t] of [["system", "Like Windows"], ["dark", "Dark"], ["light", "Light"]]) {
    const b = make("button", `tile ${k}`); b.setAttribute("role", "radio"); b.setAttribute("aria-checked", String((S.theme || "dark") === k)); b.append(make("span", "mini"), make("span", "", t)); b.onclick = () => void change("theme", k); tiles.append(b);
  }
  look.append(row("Theme", "", tiles));
  const dots = make("div", "dots"); dots.setAttribute("role", "radiogroup"); dots.setAttribute("aria-label", "Colour");
  for (const [k, t] of ACCENTS) { const b = make("button", `dot-${k}`); b.setAttribute("role", "radio"); b.setAttribute("aria-checked", String((S.accent || "clay") === k)); b.setAttribute("aria-label", t); b.title = t; b.onclick = () => void change("accent", k); dots.append(b); }
  look.append(row("Colour", "", dots));
  const size = make("div", "levels"); for (const [k, t] of [["small", "Small"], ["normal", "Normal"], ["large", "Large"]]) { const b = make("button", (S.text || "normal") === k ? "on" : "", t); b.setAttribute("aria-pressed", String((S.text || "normal") === k)); b.onclick = () => void change("text", k); size.append(b); }
  look.append(row("Text size", "", size));
  const out = sec("Finished videos"), where = make("div", "where"), pick = make("button", "", "Choose..."), see = make("button", "", "Open") as HTMLButtonElement;
  pick.onclick = async () => { const a = await post("pick_out", {}); if (a?.ok) settings({ out: a.out }); }; see.onclick = () => void post("reveal", { out: true }); see.disabled = !S.out;
  const path = make("code", "", S.out || "None"); path.title = S.out || ""; where.append(path, pick, see);
  out.append(row("Folder", "", where));
  const cl = sec("Claude and usage"), at = make("div", "where"), ac = make("code", "", folder || "None"), ab = make("button", "", "Choose..."); ac.title = folder; ab.onclick = () => void post("pick", {}); at.append(ac, ab); cl.append(row("Works in", "", at));
  cl.append(toggle("small", "Light memory", ""), toggle("resume", "Go on after the limit resets", ""), toggle("awake", "Keep the PC awake", ""),
    row("Stop a job at", "", pickOne("guard", [[0, "Never"], [15, "15%"], [30, "30%"], [50, "50%"]])), toggle("tell", "Windows messages", ""));
  const mo = sec("Voice"), key = (S.voice_key ?? {}) as { path?: string; there?: boolean; default?: boolean }, kp = make("div", "where"), kc = make("code", "", key.path || "None"), kb = make("button", "", "Choose..."), kd = make("button", "quiet", "Usual place") as HTMLButtonElement;
  kc.title = key.path || ""; kb.onclick = async () => { const a = await post("skill", { do: "voice_key" }); if (a?.key) settings({ voice_key: a.key }); }; kd.onclick = async () => { const a = await post("skill", { do: "voice_key_default" }); if (a?.key) settings({ voice_key: a.key }); }; kd.hidden = !!key.default; kp.append(kc, kb, kd);
  mo.append(row("Voice key", "", kp));
  const as = sec("Assistant"), nm = make("input") as HTMLInputElement, was = String(S.phone_door?.lead ?? "Lead"); nm.value = was; nm.maxLength = 24; nm.id = "leadset"; nm.setAttribute("aria-label", "Name of the assistant"); nm.onkeydown = e => { if (e.key === "Enter") nm.blur(); };
  nm.onchange = async () => { const a = await post("phone", { do: "lead", name: nm.value.trim() }); if (a?.phone) settings({ phone_door: a.phone }); else nm.value = was; }; const md = make("div", "levels"); for (const [k, t] of [["sonnet", "Sonnet 5.6"], ["opus", "Opus 5.6"]]) { const b = make("button", (S.lead_model || "sonnet") === k ? "on" : "", t); b.setAttribute("aria-pressed", String((S.lead_model || "sonnet") === k)); b.onclick = () => void change("lead_model", k); md.append(b); }
  as.append(row("Name", "", nm), row("Model", "", md)); phone(sec("Phone"));
  const hist = sec("History"), open = make("button", "", "Show"), logs = make("button", "", "Logs"), hw = make("div", "where"); open.onclick = () => { location.hash = "history"; }; logs.onclick = () => void post("logs", {}); hw.append(open, logs);
  hist.append(row("History", "", hw));
  const had = (document.activeElement as HTMLElement | null)?.getAttribute("aria-label") ?? (document.activeElement as HTMLElement | null)?.textContent;
  $("#prefs").replaceChildren(page);
  if (had) [...page.querySelectorAll<HTMLElement>("button")].find(b => (b.getAttribute("aria-label") ?? b.textContent) === had)?.focus();
}
