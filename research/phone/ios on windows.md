# Can we run iOS on this Windows PC to test our phone app?

Looked up 23 December 2026. Reading only: nothing was installed or run. "?" means I could not confirm it. "(own knowledge)" means I did not check it online today.

Words used: an **emulator** pretends to be another machine. **Real iOS** means Apple's own system. **WebKit** is the engine inside Safari that draws web pages.

## The projects

| Name | What it really is | iOS | Windows 11 + AMD | Modern web page / app | State | Legal, one line | Cost, setup |
|---|---|---|---|---|---|---|---|
| [vphone-windows](https://github.com/atomsprout/vphone-windows) | Real iOS starting up on a pretend iPhone | 27.0.1, 27.1 | Yes; AMD is shaky (below) | Safari yes; unlocked app files yes; no App Store | Very new (6 Dec), many releases a day, 2.5k stars | Grey or worse: Apple's licence keeps iOS on Apple devices (own knowledge) | Free; hard, 150 GB disk, hours |
| [touchHLE](https://github.com/touchHLE/touchHLE) | Player for old iPhone games, no real iOS | 2.x to 4.0 | Yes | No / no | Alive (Oct 2026) | Open code; game files are your problem | Free; easy |
| [ipasim](https://github.com/ipasimulator/ipasim) | Tries to run iOS programs using Windows parts | ? | Windows yes; AMD ? | No / only very simple programs | Stopped (April 2023) | Open code | Free; hard |
| [qemu-ios](https://github.com/devos50/qemu-ios) | Pretend old iPod touch | 1G and 2G era | ? | No / no | Quiet (Jan 2025) | Needs Apple's system files | Free; hard |
| [qemu-t8030](https://github.com/TrungNguyen1909/qemu-t8030), [Inferno](https://github.com/ChefKissInc/Inferno) | Pretend iPhone 11, for researchers | ? | ? | ? | First dead (2023); Inferno moved off GitHub | Needs Apple's system files | Free; very hard |
| [iPhonEmu](https://github.com/kazin1898/iPhonEmu) | Unfinished pretend iPhone 4S | 6.1.3 | Windows yes | No: no screen yet | Early (Oct 2026) | Needs Apple's system files | Free; not usable |
| [Darling](https://github.com/darlinghq/darling) | Runs Mac programs on Linux | None | Not for iOS | No / no | Alive | Open code | Free; no use to us |
| [Corellium](https://corellium.com/products/solo) | Real iOS on company servers, for security work | Recent | In a browser | Yes / yes | Alive, owned by Cellebrite | Commercial; Apple sued it in the past (own knowledge) | Price ?; old figure from $99 a month |
| [Appetize](https://appetize.io/pricing) | Apple's Simulator on their Macs, shown in your browser | Several | In a browser | Apps: yes, simulator builds only. Safari ? | Alive | Commercial service | Free 30 min a month, 3 min a go; then $59 a month. Easy, but the build needs a Mac somewhere |
| macOS in a virtual machine ([OSX-KVM](https://github.com/kholia/OSX-KVM), [Docker-OSX](https://github.com/sickcodes/Docker-OSX), [dockur/macos](https://github.com/dockur/macos), VMware, Hyper-V) | A pretend Mac, then Apple's real Simulator | Current | Starts, with tricks. Graphics is the weak point | Yes in theory; people report black Simulator screens | Projects alive or slow | **Not allowed**: macOS may only run on Apple computers | Free; very hard, fragile |
| Rented Mac: [GitHub Actions](https://docs.github.com/en/billing/reference/actions-runner-pricing) | A Mac that runs your script, no screen | Current | From anywhere | Builds the app, takes Simulator pictures | Alive | Allowed | $0.062 a minute; medium |
| Rented Mac: MacinCloud, AWS, Scaleway | A Mac you control from afar | Current | From anywhere | Yes / yes | Alive | Allowed | About $1 an hour (25 h minimum); AWS $0.65 an hour, 24 h minimum; Scaleway €0.22 an hour, 24 h minimum. From third-party pages |
| Chrome/Edge device mode, [Responsively](https://github.com/responsively-org/responsively-app), [Polypane](https://polypane.app) | Phone-shaped window. Chrome's engine, not Safari's | None | Yes | Web yes / no | Alive | Fine | Free; Polypane about $9 a month. Easy |
| Playwright WebKit | Safari's engine built for Windows | None | Yes | Web yes / no | Alive | Fine | Free; easy |
| Epiphany (WebKitGTK) in WSL | Linux browser with Safari's engine | None | Yes (own knowledge) | Web yes / no | Alive | Fine | Free; medium |

## Three things to know

**vphone-windows really does start iOS.** The authors show the Home Screen, Safari with real pages and video, and installing unlocked app files. But they tested on an NVIDIA card. AMD RX 9000 cards crashed at first. [One person with your exact card, the RX 9060 XT](https://github.com/atomsprout/vphone-windows/issues/46), reported a crash. A helper said version 0.5.35 fixed it; the person never confirmed. It is slow to start (about 1.5 minutes on a fast PC). Whether its Safari can open the page served by your own PC is ?. The program is not signed, so Windows will warn. It is three weeks old.

**The Mac-in-a-virtual-machine road is bad here.** It breaks Apple's licence. AMD is not what macOS expects. macOS has no driver for your graphics card, and Apple's next macOS drops PC-type processors (both own knowledge). I could not read the licence file itself; the wording comes from [older Apple licences](https://images.apple.com/legal/sla/docs/Keynote.pdf) and [forum quotes](https://developer.apple.com/forums/thread/845455).

**WebKit on Windows is close to iPhone Safari, not the same.** Layout mostly matches. It differs in fonts, form controls, the keyboard, Safari's bars, finger gestures, and Apple features. Video playback can differ too (own knowledge), which matters for a video app.

## Which one do you remember?

My guess: **ipasim**. It calls itself an iOS emulator for Windows, it is on GitHub, and it is old. It only runs very simple programs and stopped in 2023. It could also be **touchHLE**, which plays old iPhone games. It is not vphone-windows: that is only weeks old.

## The plain answer

**Can iOS be run on this PC? Technically yes, since this month (vphone-windows). As a dependable way to test our app: no.** It is brand new, unsure on your graphics card, and goes against Apple's licence. Try it only as an experiment, and do not build a business habit on it.

Best three ways without a Mac:

1. **Every day: Playwright WebKit on this PC, at iPhone screen size.** Free. Cannot show: the real keyboard, Safari's bars, the notch and bottom edge, touch feel, speed on a phone, notifications, the store wrapper.
2. **Before showing people: a real iPhone.** Borrowed, or second-hand, opening our page over home Wi-Fi: free if borrowed. Or a rented real iPhone in the browser ([BrowserStack](https://browserstack.com/pricing), about $39 to $49 a month, from third-party pages). Cannot show: the finished store app (for the web page), other iPhone sizes; a rented one has lag and no real finger feel.
3. **When the app is wrapped with Capacitor: build it on a rented Mac (GitHub Actions, well under $1 for a short build), then run it in Appetize** (free for 30 minutes a month). Cannot show: real speed, real camera, real notifications, the feel in the hand.

For the store itself you will need Apple's developer account, $99 a year, and a test on a real iPhone through TestFlight (own knowledge).
