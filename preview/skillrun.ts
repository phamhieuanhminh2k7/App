// "Make a video with this skill": a small form made from what the skill says it needs, the cost, then the start.
import { make, question } from "./menu.js";
import { cr } from "./credits.js";
type Post = (what: string, body: object) => Promise<any | null>;
type Input = { id: string; what: string; kind: string; required: boolean; many: boolean; pattern?: string };
const usd = (n: number) => cr(n);
/** the skill files say "the owner": the owner reads "you" */
const yours = (t: string) => t.replace(/\bthe owner's\b/gi, "your").replace(/\bhis\b/g, "your");
const range = (lo: number, hi: number) => hi <= 0 ? "nothing" : lo < 0.005 ? `up to ${usd(hi)}` : lo >= hi ? `about ${usd(hi)}` : `${usd(lo)} to ${usd(hi)}`;
const cap = (t: string) => t.charAt(0).toUpperCase() + t.slice(1);
const base = (p: string) => p.split(/[\\/]/).filter(Boolean).pop() ?? p;

export async function open(post: Post, note: (t: string) => void, name: string, title: string) {
  const a = await post("skill", { do: "inputs", name }); if (!a) return; const L: Input[] = a.inputs ?? [];
  const d = document.createElement("dialog"), f = document.createElement("form"), row = make("div", "row"), no = make("button", "", "Cancel") as HTMLButtonElement, go = make("button", "main", "Show the cost") as HTMLButtonElement;
  d.className = "make skrun"; no.type = "button"; go.type = "submit"; f.append(make("h2", "", `Make a video with ${title}`));
  const files: Record<string, string[]> = {}, texts: Record<string, HTMLInputElement | HTMLTextAreaElement> = {}; let cost: HTMLElement | null = null, confirmed = false, busy = false;
  const key = `skillrun.${name}`, saved = (() => { try { return JSON.parse(localStorage.getItem(key) ?? "null") ?? {}; } catch { return {}; } })();
  const keep = () => { try { const t = Object.fromEntries(Object.entries(texts).map(([k, v]) => [k, v.value]).filter(([, v]) => v)); localStorage.setItem(key, JSON.stringify({ t, f: files })); } catch { /* nothing is kept */ } };
  const typed = () => Object.values(texts).some(t => t.value.trim()) || Object.values(files).some(l => l.length);
  if (!L.length) f.append(make("p", "fhint", "This skill asks for nothing: just start."));
  for (const x of L) {
    const box = make("div", "skrun-in"); box.append(make("div", "caption", `${cap(yours(x.what))}${x.required ? "" : " (if you like)"}`));
    if (["text", "seconds", "number"].includes(x.kind)) { const t = x.kind === "text" ? document.createElement("textarea") : document.createElement("input"); if (x.kind === "text") (t as HTMLTextAreaElement).rows = 2; t.setAttribute("aria-label", x.what); t.value = saved.t?.[x.id] ?? ""; t.oninput = () => { confirmed = false; cost?.remove(); cost = null; go.textContent = "Show the cost"; keep(); }; texts[x.id] = t; box.append(t); }
    else {
      files[x.id] = Array.isArray(saved.f?.[x.id]) ? saved.f[x.id] : [];
      const list = make("small", "fhint", "Nothing chosen"), pick = make("button", "", x.many ? "Choose files..." : "Choose...") as HTMLButtonElement; pick.type = "button";
      const shown = () => { const n = files[x.id]?.length ?? 0; keep(); cost?.remove(); cost = null; list.textContent = n ? (n > 4 ? `${n} files: ${files[x.id].slice(0, 3).map(base).join(", ")} and more` : files[x.id].map(base).join(", ")) : "Nothing chosen"; confirmed = false; go.textContent = "Show the cost"; };
      pick.onclick = async () => { const r = await post("skill", { do: "pick_files" }); const got: string[] = r?.files ?? []; if (!got.length) return; files[x.id] = x.many ? [...new Set([...(files[x.id] ?? []), ...got])] : got.slice(0, 1); shown(); }; box.append(pick);
      if (x.many) { const dir = make("button", "main", "Choose a folder...") as HTMLButtonElement; dir.type = "button"; dir.onclick = async () => { const r = await post("skill", { do: "pick_folder", kind: x.kind, pattern: x.pattern }); if (!r?.folder) return; const got: string[] = r.files ?? []; if (!got.length) { note(`There is nothing in that folder this skill can use${x.pattern ? ` (it looks for ${x.pattern})` : ""}.`); return; } files[x.id] = got; shown(); }; box.insertBefore(dir, pick); }
      box.append(list); if (files[x.id].length) { const n = files[x.id].length; list.textContent = n > 4 ? `${n} files: ${files[x.id].slice(0, 3).map(base).join(", ")} and more` : files[x.id].map(base).join(", "); }
    }
    f.append(box);
  }
  const input = () => ({ files: Object.values(files).flat(), text: L.filter(x => texts[x.id]?.value.trim()).map(x => `${x.what}: ${texts[x.id].value.trim()}`).join("\n"), title });
  f.onsubmit = async e => {
    e.preventDefault(); const missing = L.find(x => x.required && (texts[x.id] ? !texts[x.id].value.trim() : !files[x.id]?.length)); if (missing) { note(`Still needed: ${missing.what}`); return; }
    if (busy) return; busy = true; go.disabled = true;
    if (!confirmed) { const p = await post("skill", { do: "run_plan", name, input: input() }); busy = false; go.disabled = false; if (!p) return; cost?.remove(); const e2 = p.estimate ?? { low: 0, high: 0, why: "" }; cost = make("p", "fsaid", `${p.note ? p.note + " " : ""}It costs ${range(e2.low, e2.high)}. ${e2.why ? cap(e2.why) + "." : ""}`.replace("..", ".")); if (p.lines?.length) { const ul = make("ul", "smk-lines"); for (const x of p.lines) { const li = make("li"); li.append(make("b", "", `${x.what}: `), x.words); ul.append(li); } cost.append(ul); } f.insertBefore(cost, row); confirmed = true; go.textContent = e2.high <= 0 ? "Make it (free)" : `Make it (${range(e2.low, e2.high)})`; return; }
    const r = await post("skill", { do: "run_go", name, input: input() }); busy = false; go.disabled = false; if (!r) return; try { localStorage.removeItem(key); } catch { /* nothing to remove */ } d.close(); d.remove(); note(`Making a video with ${title}. You can follow it in the chat and on the Skills page.`);
  };
  const leave = async () => { if (typed() && !await question("Close without making the video?", "What you typed is kept: it is here again when you open this form.", "Close it")) return; d.close(); d.remove(); };
  no.onclick = () => void leave(); d.oncancel = e => { e.preventDefault(); void leave(); }; d.onclose = () => d.remove(); row.append(no, go); f.append(row); d.append(f); document.body.append(d); d.showModal();
}
