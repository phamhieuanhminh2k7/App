# The desktop app: the left bar and what every app needs (2026-12-23)

## The owner's words
"Tomorrow, my friend, which have an IT background, will do the backend. I don't know much about backend because it
relates a lot of insecurities in general. So, but still, I want you to maybe build something ... that surely that
every app needed, and something maybe make the UI UX of the desktop version a little bit better, maybe by the offer
them some options in the bar in the left." The app is a product for other people (a SaaS); accounts and billing come
later and are the friend's. Dark is the theme he likes; the app is "for power user": dense, exact, no explanations,
tips or notes on a page, plain words. He said go to the plan below.

## The plan he agreed to
1. **The left bar as the app's map**, the same places as the phone app (`phone/SPEC3.md`), top to bottom:
   Lead (the assistant, under its own name from the settings) · Notifications (what waits for the user across all
   videos, with a count) · Projects · Activity (what ran, what stopped and why) · Usage (credits by month, video,
   agent) · and at the bottom Settings and the profile (name, plan; the PC and the paired phone). A search field at
   the top of the bar finds projects and videos; recent videos under it.
2. **What every app needs, the front side only**: a first run for a stranger (sign in screen as a front, no project
   yet), a profile page, search and recent, errors in human words (one sentence on what happened, one button for what
   to do), trash and undo for a deleted video or project, the settings in order (General, Models, Voice, Phone,
   Look), "Report a problem" (gathers the logs into one file), export and import of a project.
3. **A handover page for the friend** (`BACKEND HANDOVER.md`).
4. `build-2` merged into `main` at the end.
NOT to be built here: passwords, real accounts, payment, hosting, keys, anything that stores a stranger's data.

## Who writes where (several helpers work at once)
- The frame: `preview/app.ts`, `preview/style.css`, `preview/index.html`, `preview/menu.ts`, and one new file per
  place: `preview/place_lead.ts` (may wrap the existing `lead.ts`), `place_notifications.ts`, `place_activity.ts`,
  `place_usage.ts`, `place_profile.ts`, `place_search.ts`, `place_start.ts` (the first run). Projects stays `list.ts`.
- The data: a new `engine/desk.py` with the routes `/desk/...` (joined into `engine/app.py` with as few lines as
  possible) and its check `tools/test_desk.py`.
- `preview/settings.ts` and `engine/phone_app.py` are being changed by another helper until it reports: leave them.

## Filling the places (second step; several helpers at once, each in its own files)
The frame is done: the bar, the places, their checks (`node tools/test_flowpages.mjs`). How a place is filled:
each `preview/place_*.ts` exports `title()` and `open({ box, tools, get, post, note })` and optionally `news(o)`;
the types are in `preview/place.ts`; the routes and their fields are in `engine/DESK ROUTES.md` (built by another
helper in `engine/desk.py`, check `tools/test_desk.py`; if a route is not there yet when you need it, read `desk.py`
and build against what it gives; do not edit it, say what is missing).
Rules for every filler:
- Touch ONLY the files named for you. Shared files (`app.ts`, `style.css`, `index.html`, `place.ts`, `desk.py`,
  `app.py`) are not yours: if you truly need one line in them, put it in your final message instead.
- Your styles go in your own file as ONE injected `<style id="...">` element, built on the app's existing CSS
  variables and classes (read `preview/style.css`, `flow.css`). No new colours, no decoration, dark.
- The look: the desktop app's own (dense, exact, small type, thin lines, a dot and a word for a state), and the same
  product as the phone app the owner approved (`phone/h/sheet1.png`, `sheet2.png`): the same words for the same
  things, the same order of a block (who, which video, the short title, what a wrong yes costs, the choices).
- No explanations, tips, onboarding texts or praise on a page. An empty place shows one plain line.
- Prove it: add your cases to `tools/test_flowpages.mjs` ONLY as a new file of your own that it can run, or, if its
  structure does not allow that, as your own small check `tools/test_place_<name>.mjs` built the same way (a test
  copy on its own port, stand-in agents, headless Chrome). Take pictures into `design/desktop round/<name>/`, LOOK at
  them, repair at least twice. Run checks one at a time; other helpers are running theirs.
- Stop every program you started. Do not commit. Nothing that is heard.
