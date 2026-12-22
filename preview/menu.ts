// Menus and small questions inside the window: one look for all of them, for mouse and keyboard.
export const make = (tag: string, cls = "", text = "") => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
export type Choice = { label: string; about?: string; on?: boolean; tag?: string; hint?: string; run: () => void };
let open: { box: HTMLElement; from: HTMLElement } | null = null;

export function close() { if (!open) return; const { box, from } = open; open = null; const inside = box.contains(document.activeElement); box.remove(); from.setAttribute("aria-expanded", "false"); if (inside) from.focus(); }
/** opens at a button, above or below it, wherever there is room. What it gives back fills the menu again, to show something new */
export function menu(from: HTMLElement, wide: number, fill: (box: HTMLElement) => void): (() => void) | null {
  if (open?.from === from) { close(); return null; } close();
  const box = make("div", "menu"); box.tabIndex = -1; document.body.append(box); open = { box, from }; from.setAttribute("aria-expanded", "true");
  const place = () => {
    const z = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--z")) || 1, r = from.getBoundingClientRect(), up = innerHeight - r.bottom < r.top, w = Math.min(wide * z, innerWidth - 16); box.style.zoom = String(z); box.style.width = `${w / z}px`; box.style.left = `${Math.max(8, Math.min(r.left, innerWidth - w - 8)) / z}px`;
    box.style.maxHeight = `${((up ? r.top : innerHeight - r.bottom) - 16) / z}px`; box.style.top = up ? "auto" : `${(r.bottom + 6) / z}px`; box.style.bottom = up ? `${(innerHeight - r.top + 6) / z}px` : "auto";
  };
  const again = () => { if (open?.box !== box) return; const at = box.scrollTop, had = [...box.querySelectorAll<HTMLElement>("button")].indexOf(document.activeElement as HTMLElement); box.replaceChildren(); fill(box); place(); box.scrollTop = at; if (had >= 0) (box.querySelectorAll<HTMLElement>("button")[had] ?? box).focus(); };
  again(); (box.querySelector<HTMLElement>(".choice.on") ?? box.querySelector<HTMLElement>(".choice") ?? box).focus(); return again;
}
/** one line of a menu. stay: the menu remains open */
export function choice(c: Choice, stay = false) {
  const b = make("button", `choice${c.on ? " on" : ""}`), t = make("span", "words"), head = make("span", "head", c.label);
  if (c.tag) head.append(make("small", "tag", c.tag)); t.append(head); if (c.about) t.append(make("small", "", c.about)); b.append(t); if (c.hint) b.append(make("small", "hint", c.hint)); else if (c.on) b.append(make("span", "check", "✓"));
  b.onclick = () => { if (!stay) close(); c.run(); }; return b;
}
addEventListener("pointerdown", e => { const t = e.target as Node; if (open && !open.box.contains(t) && !open.from.contains(t)) close(); }, true);
addEventListener("resize", close);
addEventListener("keydown", e => {
  if (!open) return; if (e.key === "Escape") { e.stopPropagation(); e.preventDefault(); close(); return; } if (e.key === "Tab") { close(); return; } if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
  e.stopPropagation(); e.preventDefault(); const L = [...open.box.querySelectorAll<HTMLElement>(".choice")], n = L.indexOf(document.activeElement as HTMLElement); L[(n + (e.key === "ArrowDown" ? 1 : -1) + L.length) % L.length]?.focus();
}, true);

/** a question in the middle of the window. With a field: the text that was written, else "yes"; null if the owner changed their mind */
export function question(title: string, about: string, yes: string, field?: string, value = ""): Promise<string | null> {
  return new Promise(done => {
    const d = document.createElement("dialog"), f = document.createElement("form"), input = document.createElement("input"), row = make("div", "row"), no = make("button", "", "Cancel") as HTMLButtonElement, ok = make("button", "main", yes) as HTMLButtonElement; let answer: string | null = null;
    no.type = "button"; f.append(make("h2", "", title)); if (about) f.append(make("p", "", about)); if (field !== undefined) { input.placeholder = field; input.maxLength = 80; input.value = value; f.append(input); } row.append(no, ok); f.append(row); d.append(f); document.body.append(d);
    f.onsubmit = e => { e.preventDefault(); answer = field === undefined ? "yes" : input.value.trim() || null; if (answer) end(); }; const end = () => { d.close(); d.remove(); done(answer); }; no.onclick = () => end(); d.oncancel = e => { e.preventDefault(); end(); }; d.showModal(); (field !== undefined ? input : ok).focus(); if (value) input.select();
  });
}
