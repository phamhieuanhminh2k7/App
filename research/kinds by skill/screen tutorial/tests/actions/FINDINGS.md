# Actions: what the tool can do (own pages `board.html`, `tint.html`; 23 December 2026)

Clip: `actions-final.mp4`, 32.6 s, silent, estimated word times; keys, type, choose, click, drag, right, scroll. Sheet `actions-final.png`. Measured: longest still 1.5 s, fastest pointer 3.7% of width per picture. Nobody watched it. Orders: `actions-a`..`e.json`, `actions-second.json`, mistakes `actions-bad-*.json`.

## Works (looked at)
- `{"do":"click","at":"#new","see":"#dlg"}` own dialogs, menus, side panel sliding in; `"see":{"gone":"#menu"}`.
- `{"do":"double","at":"text=Print menus","see":{"js":"..."}}`; `{"do":"right","at":"text=Book the hall","see":"#ctx"}`; `{"do":"hover","at":"#share","see":"#tip"}` (tip after 0.4 s).
- `{"do":"type","at":"#title","words":"Buy candles"}`, with or without `"enter":true`, on real inputs.
- `{"do":"keys","keys":"Shift+N"}`, `Escape`, `Ctrl+Z`, `Ctrl+K`: key caps drawn.
- `{"do":"scroll","at":"#ldone","by":[0,400]}` and `"to":"text=Save the date"`.
- `{"do":"drag","at":"text=Order flowers","to":"#ldoing"}`: the lifted card is filmed on its way. Slider: `"at":"#bright","point":[0.5,0.5],"by":[90,0]`. HTML5 `draggable` reorder works, but no dragged ghost seen in the sheet (mid-drag pictures not examined).
- `choose` (browser drop-down), `goto` a second page, `look` + `mark` + `label`, `text=done #2`.
- A 2 s spinner and a CSS panel animation are filmed.

## Traps
1. **`type` into editable text (contenteditable) appends.** "Print menus" became "Print menusPrint the menus"; every check said ok. From the code: `select()` exists only on inputs. Untested fix: `if(a.isContentEditable)getSelection().selectAllChildren(a)`.
2. **A tooltip blocks the next step:** `"#details" is covered by div#tip`. It is checked before the pointer leaves. Way round: first `{"do":"hover","at":"#help"}`.
3. **Waits are cut.** Only about 0.7-0.8 s of a wait is filmed, then it jumps: a progress bar went from about a third to full.
4. **`make` can fail after `try` passed:** `"see" ... did not come in 12 s` on the export, once; the same order passed on the next run. Cause unknown (other load is a guess).
5. **`type` on a button passes:** the menu opens, the words go nowhere, no message.
6. **A name that fits several things takes the first, silently** (`text=done`, nine of them).
7. Browser `alert`/`prompt` cannot be filmed; the tool says so.

## Wrong orders: is the message enough for a cheap agent?
| Mistake | Message | Verdict |
|---|---|---|
| unknown field / wrong `do` | lists what is known | good |
| no `see` | "say what must be there afterwards" | good |
| `see` already true | "proves nothing. Choose something..." | good |
| wrong name | lists what can be clicked | good |
| outside page | gives the scroll step to add | very good |
| native drop-down clicked | says to use `choose` | very good |
| mark outside | says to name the cells | good |
| key "Esc" | lists known keys | good, but no step number |
| covered | names the cover | fair: no advice (close it, or move the pointer) |
| nothing scrolls | two causes | fair: does not say which part does scroll |
| choose wrong line | "no line Later" | fair: should list the lines |
| `look` missing | "not on the page" | fair: no name list |
| `see` never comes | "The page then: p00002.jpg" | poor: bare file name, no folder |
| alert/prompt | "cannot be filmed" | fair: no way out offered |
| broken JS in `see` | "FAILED: TypeError ... null" | poor: no step, no field |

## Not tried
Real voice; Tab/arrow keys; `clear:false`; drag beyond the view; waits over 3 s; `confirm`; a fix in a tool copy.

## What the tool lacks
- Filming a whole wait, or a speed-up: progress is sometimes the point.
- A warning when a name fits more than one thing: wrong target passes.
- A check that typed text is what the field then holds: trap 1.
- Moving the pointer off by itself when a hover layer covers the next target.
- Step number and picture path in every error.
- Allowance for drag and type in "too long without words": it fires on most with short lines.

## My own wrong turns
- Gave Read, ffmpeg and then Write the full accented path: two failed, Write put this file into the twin folder (moved). Noticed: the word count found no file. About 2 minutes. Type: a written rule not applied to each new program. Prevent: relative paths only; check where a file landed.
- My first "clicked a drop-down" test had a `see` that was already true, so another message came. Noticed in the output; one rerun. Type: a test stopped by its own setup proves nothing. Prevent: one fault per test, the rest proven right first.
