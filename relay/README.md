# The relay: the phone reaches the PC from anywhere (2026-12-23)

A router at home lets the PC call out, but lets no phone call in. So a small server stands in the middle, always on. The PC
calls it and keeps a few lines open; the phone sends its requests to it; it passes them on and passes the answers back.
It knows nothing about videos, stores no request and no file, and nothing is opened at home.

- `relay.py`: the server (Python only, nothing to install). `push.py`: notifications (needs the package `cryptography`).
- `engine/phone_link.py`: the PC's side. Off until a relay address is set. A cut line comes back by itself.
- `phone/h/away.js`, `sw.js`, `manifest.json`, `icon.png` (a stand-in picture): the phone's side.

## Try it on this PC
1. `python relay/relay.py` (stops with Ctrl+C). It listens on this PC only, at port 8870.
2. In the app's settings page the relay's address is `http://127.0.0.1:8870` (needs the lines that wire it in, and a field there).
3. Open the address the link gives (`view()["open"]`) in Chrome on this PC. A real phone cannot reach this test.
- The check, free, about a minute: `python tools/test_relay.py`.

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
The PC looks every 8 seconds for something new, while a phone wants to be told. The title is the real question ("How big should
the button look?", "Approve the script?", "The video is ready"), the body the video's name. A touch opens it.
- iPhone: open the address in Safari, Share, Add to Home Screen, open it from there, and only then pair. The home screen page
  may not share Safari's memory, so it may ask for the key: type it.
- The PC must be awake. Nobody tells the phone that the PC went to sleep.
- Old ones stay on the phone after an answer was given on the PC.

## Not tried
A real phone, a real host, Caddy, HTTPS, and the real sending of a notification (`push.py` never ran; its check runs by itself in
`test_relay.py` once `cryptography` is installed).

## Not built
Accounts, billing, limits on use, several relays side by side, a direct path without the relay, uploads while the PC is off.
