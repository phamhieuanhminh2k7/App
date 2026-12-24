# How the phone reaches the PC (researched 2026-12-23)

Nothing here was tried. It is from product pages and search results. "Not confirmed" means I could not check it at the source.

## The problem in three lines
A home router lets the PC call out, but does not let the phone call in. So either the PC keeps a line open to a server in the middle, or the two find a direct path with help, or the user changes the router.

## 1. How other products do it

| Product | How it connects | What passes through the company | Cost for a small SaaS | What the user sets up |
|---|---|---|---|---|
| [Claude Code Remote Control](https://code.claude.com/docs/en/remote-control) | PC only calls out; asks Anthropic's server for work | All messages and files. The transcript is stored there | Part of a Claude subscription, not a service you can reuse | Sign in, scan a QR code |
| [Plex](https://plex.tv/plans) | Direct if the router allows it, else a slow relay | Sign-in; video only when relayed (about [1 Mbps free, 2 paid](https://forums.plex.tv/t/need-help-understanding-plex-relay/587558), forum source) | Remote watching is now a paid pass | Sometimes router settings |
| [Jellyfin](https://jellyfin.org/docs/general/post-install/networking/) | No relay at all | Nothing | Free | Router, domain or VPN. Too hard for customers |
| [Syncthing](https://docs.syncthing.net/users/relaying) | Direct, else volunteer relays | Scrambled data when relayed | Free | Pair by device ID |
| [Resilio Sync](https://www.capterra.com/p/173194/Resilio-Sync/) | Direct, else relay (not confirmed) | Not confirmed | Business use needs a licence; price not confirmed | Install, share a key |
| [Tailscale](https://tailscale.com/pricing) | Private network between your own devices | Setup data; relayed traffic stays scrambled | Free personal plan, up to 6 users | Install on both, sign in |
| [Tailscale Funnel](https://tailscale.com/docs/features/tailscale-funnel) | Public web address for the PC | Scrambled traffic it cannot read | All plans; beta; speed limit not published | Tailscale on the PC, some settings |
| [Cloudflare Tunnel](https://developers.cloudflare.com/tunnel/) | PC calls out to Cloudflare | Everything (Cloudflare can read it: not confirmed) | Free to start; see warnings below | Nothing, if your app installs it (not tried) |
| [ngrok](https://ngrok.com/docs/pricing-limits/free-plan-limits) | Same idea | Everything | 1 GB free, about [$20 a month then $0.10 per GB](https://ngrok.com/pricing). Too dear for video | A program and an account |
| [Home Assistant cloud](https://nabucasa.com/pricing) | PC calls out to their relay | Scrambled traffic; they say they cannot read it | The user pays $6.50 a month | One switch |
| [Parsec](https://support.parsec.app/hc/en-us/articles/32361410290324) | Direct "hole punching"; their servers introduce the two | Introductions only, usually | Their own product | Sign in on both |
| [LocalSend](https://github.com/localsend/protocol), AirDrop | Same place only (same Wi-Fi, or radio nearby) | Nothing | Free | App on both. No use away from home |
| [PairDrop / Snapdrop](https://github.com/schlagmichdoch/Pairdrop) | Browser to browser; mainly same network, PairDrop also across networks | Introductions, sometimes the data | Free | Open a web page |
| WebRTC with STUN/TURN | Direct if possible, else a TURN relay | Introductions; scrambled data if relayed | [Cloudflare](https://developers.cloudflare.com/realtime/pricing/): STUN free, relay 1,000 GB a month free, then $0.05/GB | Nothing |

Claude Code is the closest model. Its phone app can [attach photos and files](https://code.claude.com/docs/en/remote-control); they are downloaded to the computer. It can also send push notifications when it needs a decision.

**Warnings about Cloudflare Tunnel for a product**
- One request is capped at [100 MB](https://developers.cloudflare.com/workers/platform/limits/) on Free and Pro plans. Sending in pieces gets around this.
- On Free, Pro and Business, their [terms restrict video and large files](https://developers.cloudflare.com/cloudflare-one/faq/cloudflare-tunnels-faq/) through public tunnel addresses. This app is exactly that.
- One tunnel per customer: 1,000 are included, then [$4.50 per tunnel per month](https://developers.cloudflare.com/changelog/post/2026-10-16-tunnels-for-platforms-and-50k-routes/).

## 2. Sending big files from a phone

**The rule: send in pieces, and remember how far you got.** After a break, ask "how much do you have?" and go on from there.
- [tus](https://tus.io/protocols/resumable-upload) is an open standard for this.
- [Cloudflare R2](https://developers.cloudflare.com/r2/objects/upload-objects) (rented cloud storage) accepts a file in parts. Your server hands the phone a [temporary link](https://developers.cloudflare.com/r2/api/s3/presigned-urls/) for each.
- Our `phone/api.js` already sends in pieces and resumes. Good.

**What happens when the screen locks**

| Kind of app | What happens |
|---|---|
| Web page or installed web app, iPhone | Do not count on it. No [background upload](https://firt.dev/notes/pwa-ios/); [reports say](https://bugs.webkit.org/show_bug.cgi?id=205104) uploads die when the screen sleeps. The page can ask to keep the screen awake (test this) |
| Web page, Android | Not confirmed. Plan for it stopping |
| Real iPhone app | [Background transfer](https://developer.apple.com/forums/thread/765196): the system carries on. If the user swipes the app away, [it is cancelled](https://developer.apple.com/forums/thread/765196) (Apple engineer) |
| Real Android app | [User-started transfer job](https://developer.android.com/develop/background-work/background-tasks/uidt) (Android 14+). The older way has a [6 hours a day limit](https://developer.android.com/develop/background-work/services/fgs/timeout) on Android 15 |

**Straight to the PC, or through cloud storage?**

| | Straight to the PC | Through cloud storage |
|---|---|---|
| PC asleep or off | Fails | Works; PC fetches later |
| Speed away from home | Limited by the path found | Phone sends at full speed, PC fetches after |
| Cost to you | Near zero | Small (below) |
| Privacy | File goes only to the PC | A copy sits on a server for a while. Tell the user; delete it after |

[R2 price](https://developers.cloudflare.com/r2/pricing/): 10 GB free, then $0.015 per GB per month. Downloading is free.

## 3. Notifications
- Every phone push goes through Apple (APNs) or Google ([FCM](https://firebase.google.com/pricing)). One source says Google now limits its free use above 1,000 monthly users (not confirmed).
- [Web push on iPhone](https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/) works since iOS 16.4, **only** if the user adds the page to the Home Screen, then taps to allow it. Each push shows a visible message. No Apple developer account needed.
- [Expo push](https://docs.expo.dev/push-notifications/faq/) is a free shortcut for real apps: one call reaches both. Limit 600 a second.
- **What must be on:** whatever sends the push. That can be the PC itself while it is awake. To say "your PC went offline", you need your own always-on server.
- Real apps need [Apple: $99 a year](https://developer.apple.com/programs/whats-included/) and Google: $25 once.

## 4. Pairing a phone with a computer

| Product | Way |
|---|---|
| [WhatsApp](https://engineering.fb.com/2021/07/14/security/whatsapp-multi-device/) | Computer shows a QR code with a one-time secret; the signed-in phone scans it |
| [Signal](https://support.signal.org/hc/articles/360007320451) | QR code, scanned inside the app; a list of linked devices |
| Steam | Computer shows QR; signed-in phone app approves (not confirmed at Valve) |
| [Plex](https://support.plex.tv/articles/203395277-connect-app-to-your-plex-account/) | Short code, typed at a web page while signed in |
| [Device codes (a standard)](https://rfc-editor.org/rfc/rfc8628) | Short code; expires; the device keeps asking "approved yet?" |

Done well:
1. PC shows a QR code, with a six-digit code as backup.
2. It works once and dies after a few minutes.
3. A few wrong tries lock it.
4. The PC asks "Allow Anh's phone?" (people can be [tricked into scanning](https://attack.mitre.org/techniques/T1676)).
5. Each phone gets its own key, and can be removed.
6. Never put that key in a web address. `api.js` does this for previews (`&t=`); change it before real users.

## What I would choose for this app, and why

Costs assume each user sends 20 GB a month (my guess).

### This month: Tailscale, for you alone
- Install [Tailscale](https://tailscale.com/pricing) on the PC and the phone. The phone opens the PC's private address. Upload goes straight to the PC.
- Why: no server, no router settings, nothing open to strangers, a day's work at most (my estimate).
- Limits: the PC must be awake. Keep the screen on during uploads. No push yet; the inbox is enough.
- **Cost: $0.** It is not for customers: they would have to install a second product.

### First paying users: your own meeting point, plus R2 for files
- A small always-on server. The PC calls out to it and stays connected, as Claude Code does. Messages, approvals and questions pass through it.
- Big files go phone to R2 to PC, then are deleted. The PC puts small previews there too.
- Build a real phone app (for example with Expo) for background upload and push. Whether Expo's own upload tool is enough is not confirmed.
- Why: the user installs one thing and scans one code. It works with the PC asleep. It does not depend on home routers.
- **Cost for 100 users:** server $5 to $25 (estimate), R2 about $1 to $5 (files kept about a day), Apple about $8, domain about $1 (estimate). **About $15 to $40 a month.**

### At scale: direct first, cloud as the fallback
- Keep the server for messages and sign-in. Try a direct path (same Wi-Fi, then WebRTC). Use R2 when that fails or the PC is off.
- Why: less storage and waiting, and the file often never leaves the user's devices.
- **Cost for 1,000 users:** R2 about $15, relay $0 to $150 (if a fifth of traffic is relayed), servers $50 to $200 (estimate). **About $75 to $400 a month**, plus support and people, not counted.

Avoid building the product on Cloudflare Tunnel (video terms, per-tunnel price) or ngrok (price per GB).
