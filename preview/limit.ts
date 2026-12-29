// How much the materials of a project may take (engine/project_files.py, limit): the amounts to choose from, and one of his own. Used by the page Files and by Settings.
import { choice, menu, question } from "./menu.js";
export const LIMITS = [0, 100, 200, 500, 1000, 5000];
export const sayLimit = (mb: number) => !mb ? "No limit" : mb >= 1000 ? `${Number((mb / 1000).toFixed(2))} GB` : `${Math.round(mb)} MB`;
/** the amounts, with the one that holds among them */
export const amounts = (now: number) => LIMITS.includes(now) ? LIMITS : [...LIMITS, now].sort((a, b) => a - b);
export function amount(t: string) { const m = t.replace(",", ".").match(/^\s*(\d+(?:\.\d+)?)\s*(mb|gb|)\s*$/i), n = m ? Number(m[1]) * (/gb/i.test(m[2]) ? 1000 : 1) : 0; return n >= 1 && n <= 1e6 ? n : 0; }
export async function askAmount(note: (t: string) => void) { const t = await question("How much may the materials take?", "", "Set", "300 MB or 2 GB"); if (!t) return 0; const n = amount(t); if (!n) note("Say how much, for example 300 MB or 2 GB."); return n; }
/** the menu of the amounts, under the button that shows the one that holds */
export const limitMenu = (b: HTMLElement, now: number, set: (mb: number) => void, note: (t: string) => void, more: HTMLElement[] = []) => void menu(b, 270, box => box.append(...amounts(now).map(n => choice({ label: sayLimit(n), on: n === now, run: () => set(n) })), choice({ label: "Other amount...", run: () => void askAmount(note).then(n => { if (n) set(n); }) }), ...more));
