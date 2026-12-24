# The relay: the phone reaches the PC from anywhere (2026-12-23)

A router at home lets the PC call out, but lets no phone call in. So a small server stands in the middle, always on. The PC
calls it and keeps a few lines open; the phone sends its requests to it; it passes them on and passes the answers back.
It knows nothing about videos, stores no request and no file, and nothing is opened at home.

- `relay.py`: the server (Python only, nothing to install). `push.py`: notifications (needs the package `cryptography`).
- `engine/phone_link.py`: the PC's side. Off until a relay address is set. A cut line comes back by itself.
- `phone/h/away.js`, `sw.js`, `manifest.json`, `icon.png` (a stand-in picture): the phone's side.

## Try it on this PC
1. `python relay/relay.py` (stops with Ctrl+C). It listens on this PC only, at port 8870.
2. In the app: Settings, Phone, switch on, then the field Relay: `127.0.0.1:8870`. Under it the page then shows whether the PC is connected and
   since when, the address to open on the phone (with the key) and the key alone. An empty field turns all of it off.
3. Open that address in Chrome on this PC. A real phone cannot reach this test.
- The checks, free: `python tools/test_relay.py` (two minutes) and `node tools/test_away_page.mjs` (the settings page and design H through the relay in a
  headless Chrome, three minutes, pictures in `phone/h/shots-away/`).
- Only design H works through a relay: the older designs do not load `away.js`, so the PC refuses them.

## On a real host (nothing of this was done)
- A small rented server, about $5 a month (an estimate; watch the traffic it includes: every upload and preview passes twice).
- A domain, about $1 a month (an estimate). Each PC gets its own name under it, so the DNS needs `*.relay.example`.
- HTTPS, which phones demand. A web server such as Caddy stands before the relay with one certificate for `*.relay.example`
  (free, but it needs access to the DNS). One certificate per PC would print every PC's name in public lists: do not.
- `python relay.py --port 8870 --domain relay.example --home /var/lib/relay --contact mailto:you@example.com`, started by the
  system. `pip install cryptography` for notifications. Keep `vapid.pem` in the home folder: with a new one every phone
  has to allow notifications again. `allowed.txt` there (ids, one per line) lets only those PCs in.

## What the relay can read
Everything that passes: scripts, questions, answers, notes, uploads, previews, the names of videos, the pairing code and the
phone's token, and the titles of notifications. Apple and Google cannot read those titles: they are locked for the phone.
Whoever runs the relay, or breaks into it, could read along. It writes none of it down.

## What it cannot do
- **Act as the phone with what it sees.** Every request from outside is signed with a key made on the PC. The phone gets it in
  the part of the address after `#`, which no browser sends, or it is typed. The PC refuses what is unsigned, changed, older
  than five minutes, or sent twice. The token alone opens nothing.
- **Take another PC's place.** A PC's id is computed from its secret.
- One hole stays: the page itself comes through the relay. A relay that was taken over could send a changed page that steals
  the key. Only an app from a store, or a page from another place, closes that.
- A film's address works for ten minutes without the key: the relay could watch that film, which it can see anyway.

## Notifications
The phone switches them on and off in its Profile. The PC looks into its inbox every 8 seconds for something new, while a phone wants to be told. The title is
the real question ("How big should the button look?", "Approve the script?", "The video is ready"), the body the video's name. A touch opens that notification.
- Each thing once: the PC writes down what it told, and the relay remembers (a hash, in memory) what it sent, so a lost answer rings no second time.
- No news to him, so not told: what waited before he switched them on, and "ready" or "cannot go on" that comes at once from his own touch on the phone.
- iPhone: open the address in Safari, Share, Add to Home Screen, open it from there, and only then pair. The home screen page
  may not share Safari's memory, so it may ask for the key: type it.
- The PC must be awake. Nobody tells the phone that the PC went to sleep.
- Old ones stay on the phone after an answer was given on the PC.

## Not tried
A real phone, a real host, Caddy, HTTPS, and the real sending of a notification (`push.py` never locked, signed or sent one; its check runs by itself in
`test_relay.py` once `cryptography` is installed). In the checks the push service and the phone's subscription are stand-ins; the service worker,
the notification it shows and the touch on it are real, in Chrome on this PC.

## Not built
Accounts, billing, limits on use, several relays side by side, a direct path without the relay, uploads while the PC is off.
