# The phone door: the PC side of the phone app (`engine/phone_app.py`, 2026-12-23)

A second small server inside the app. It is off until it is turned on, and the app's own server stays as it was: reachable
from this PC only, with its key. The door listens on the home network, on the app's port + 1 or the next free one.

## Turn it on
Settings, Phone, the switch. The page shows the address to open on the phone, a pairing code (six digits, 10 minutes, one
use), the design that is served (H unless another is chosen; every folder `phone/a` to `phone/h` with a page) and the paired phones, each with Remove.
- The phone must be on the same network. Windows may ask once whether Python may be reached from the network: it must be
  allowed there (private networks). The app changes nothing in the firewall by itself.
- While the door is on, the app does not close itself after its window is closed. A PC that sleeps does not answer.
- After five wrong codes there is another code, but no more time; every wrong try is answered more slowly.
- What is kept: `cache/phone.json` (on or off, the design, the phones with the hash of their token), `cache/phone/`
  (uploads that are not finished, the last 300 answers given on the phone, `aside.json`: what he answered with "Not yet").

## How a page is told where it is
`/` is the chosen `index.html`; the door puts `/boot.js` right after `api.js` in it. That calls
`PhoneAPI.connect(location.origin)` and, until the phone is paired, answers "not signed in, not paired" by itself, because
the PC answers 401 to everything but the pairing. A page opened from somewhere else has no `boot.js`: there a 401 means "pair".
`?demo...` in the address leaves the page on the made-up data.

## From outside, through a relay (`engine/phone_link.py`, `relay/README.md`)
Off until Settings, Phone, Relay holds an address (`POST /phone {do: "relay", relay}` on the app's own server; "" turns it off). `Phone.link` starts and
stops with the door. `view()["link"]` is what the settings page shows: `connected`, `since`, `problem`, `open` (the address for the phone, with the key), `key`.
- Design H loads `away.js` before `api.js`: behind a relay it signs every request, at home it does nothing. `api.js` calls `PhoneAway.fetch` when it is there.
- `POST /phone/do/push {subscription}` or `{off: true}` exists only there: the link answers it, not the door.
- Notifications: the link reads `state()["inbox"]` and asks the relay for each new thing once. `Phone.his()` marks what his own touch on the phone caused.
- A touch opens `#notifications/<id>`; one that the page does not know yet is waited for.
- `single.html` leaves out `away.js`, the manifest and the icon (`tools/phone_single.py`).

## The routes (header `X-Phone: <token>`; refusals are one plain sentence)
- `POST /phone/do/pair {code}`: `{ok, token}`. The only one without a token.
- `GET /phone/state`: everything, built anew from the engine's runs at each question. How a video stands is `engine/standing.py`'s one rule for every
  place: `state` (new, working, waiting, done, stopped, failed, parked), `at_work`, `can_stop` (Stop is offered whenever this is true), and `counts` on each inbox item (it waits for him).
- `POST /phone/do/approve {id}`: his yes. An id belongs to one version: an old one cannot approve a newer text.
- `POST /phone/do/answer {id, choice, text}`: a question, go on or not now, the ceiling, "Seen", words for a missing text.
- `POST /phone/do/not_yet {id}`: puts a request aside. The engine has no such thing for ONE approval: its "not now" (`park`) lets the
  whole video rest, also the agents that work on beside it. So for an approval, a question, a missing thing or the ceiling nothing in
  the run changes: the gate stays shut, and the door remembers `aside: true` on that item (also over a new start). It can still be
  approved or answered; a new version of the text asks again. Only for an agent that broke is it the engine's own "not now".
- `POST /phone/do/tickets {videos: [...], want}`: `{tickets: {id: {ticket, seconds, ready, say}}}`. A `<video>` or `<img>` can send no
  header, so it carries a ticket: ten minutes, one video, only its poster and preview; a removed phone's tickets die with it. The
  token itself is never in an address. `api.js` asks by itself and puts whole addresses into `preview.url`, `preview.poster`, `cover`.
  `want: true` also has the small copy made; `say` tells how far it is (`PhoneAPI.watch`).
- `POST /phone/do/note {video, agent, text, reach, reason}`: `kind` becomes the engine's "videos like this" (with this
  video's title). To an agent that has made nothing yet, `kind` and `always` become a rule at once; `video` is refused.
- `POST /phone/do/run`, `stop {video}`: run also starts again what broke. It never goes past a ceiling by itself.
- `POST /phone/do/new_video {project, title}`: `{video}`; what is open on the PC stays open.
- `POST /phone/do/unpair`: this phone is out. A phone that is not used for 30 days (Settings, Phone) is out as well: 401, pair again.
- `GET /phone/resource?video=&id=`: the text of a material.
- `POST /phone/upload/start {video, name, size, need}`, `PUT /phone/upload/<id>?at=`, `GET /phone/upload/<id>`: a file in pieces, each answered
  `{have, done, used, problem?}`. A wrong place is answered 409 with the true `have`. `need` is the missing thing it is for, named from its start ("" when
  nobody said): whole, it is given to exactly that. When it named nothing, or that was given meanwhile, it stays in `state.uploads`:
  `{id, video, name, size, need, have, at, state: coming | unused | gone, why, fits: [{id, name}]}`. An unfinished one is kept 7 days, also over a new
  start of the app; then its pieces are deleted, it is `gone` and a news item says so.
- `POST /phone/do/give_file {upload, need}`: his one tap: this arrived file is that missing thing.
- `GET /phone/poster?video=&ticket=`: one JPEG frame of the video as it is now, a third of the way in. Made in the background when the
  state is asked for, from the small copy or the agent's file by ffmpeg, else drawn by the app's own drawer (`engine/phone_picture.py`,
  a second or two, no render). Kept in the video's `cache/phone`. A project's `cover` is the poster of its newest video that has one.
- `GET /phone/preview?video=&ticket=`: a small copy, with Range. It is made in the background when it is first asked for, or when a
  video finishes; until then 404 says how far it is, and `preview.url` in the state is empty. While a newer one is made, the
  last one is served.

## Stand-in
`signin` and `signout` are accepted and do nothing on the PC (the phone remembers them). There is no real account.

## Empty, because the engine does not know it
- Account: name, email, credits left, credits spent this month, renewal, bills. `plan` is the Claude plan the PC works with.
- A project's one line (`kind`). `expected` and `ceiling` are 0 when none is known.
- What a wrong yes costs in credits: only who works from it next, and the usual credits of the steps after it once a video
  of the project has been finished.
- Whether an approval closed on the PC was a yes or a note: its `answer` is empty.
- When a guess becomes final (the engine goes on at once), and a stop that goes on by itself at a set time.
- A video whose project is gone shows only its title, state, credits and length.
- The talk is the notes and words of the video's run, not the long chat beside the builder on the PC.

## The assistant
- `state.lead` and `do/say` are the assistant of the app (`engine/lead.py`), one talk for the PC and the phone. `say` {text, video?, file?}:
  its answer comes with a later `state`. A line may carry `choices` (its question): the page sends the touched one with `say`.
- Its name is `POST /phone {do: "lead", name}`, also a field on the PC's settings page.

## Not built
- A relay on a real host (it runs only in the checks, on this PC), and the real sending of notifications (needs the package `cryptography` there).
- An encrypted connection at home: today it is plain http, so somebody on the same network can read along.
- Real accounts and billing: a sign-in service, a payment service, and credits counted on a server instead of on the PC.

## The checks (free, stand-in agents, 127.0.0.1)
- `python tools/test_phone.py`: the door.
- `node tools/test_phone_page.mjs`: design H on real data in a headless Chrome, about three minutes; it starts `tools/phone_copy.py` (a test
  copy of the app with its door open) and leaves a picture of every step in `phone/h/shots-live/`.
- `python tools/test_relay.py` and `node tools/test_away_page.mjs`: the way through a relay (pictures in `phone/h/shots-away/`).
- After a change in `phone/h` or `phone/api.js`: `python tools/phone_single.py` builds `phone/h/single.html` again.
