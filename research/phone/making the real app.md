# Making the phone web page into a real app

All pages read on 23 December 2026. "?" means I could not confirm it. Nothing was built or tested.

## 1. Five ways to get into the stores

| Way | Keep our HTML/CSS/JS? | Big uploads with the app closed | Notifications | Feel |
|---|---|---|---|---|
| Installed web page (PWA) | All | No on iPhone ([Background Fetch](https://developer.mozilla.org/en-US/docs/Web/API/Background_Fetch_API) is not in every browser) | Yes, iOS 16.4+, only after "Add to Home Screen" ([WebKit](https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/)) | A web page. **Not a store app** |
| [Capacitor](https://capacitorjs.com) (a native shell around our page) | Nearly all | Needs an add-on: [capacitor-uploader](https://github.com/Cap-go/capacitor-uploader) says yes on both. Resume after a break: ? | Yes, add-on | Good if careful. Not fully native |
| React Native with Expo | Logic partly; screens rewritten | iPhone yes. Android: not stated in [the docs (SDK 58)](https://docs.expo.dev/versions/latest/sdk/filesystem/) | Yes | Very close to native |
| Flutter | No, all rewritten | Add-ons (?) | Yes | Smooth, its own look |
| Native (Swift and Kotlin) | No, written twice | Best ([iPhone background transfer](https://developer.apple.com/documentation/foundation/downloading-files-in-the-background)) | Yes | Best |

My judgement, not from documents:

| Weak spot | In Capacitor or a web page | In Expo, Flutter, native |
|---|---|---|
| Video preview | Fine for short 9:16 clips | Better with long or large files |
| Keyboard | Can cover the text box; needs care | Easier |
| Notch and home bar (safe areas) | Handled in CSS; our brief already asks | Built-in tools |

Even native uploads can stop. iPhone does not restart the app after the user swipes it away. So the PC must accept a file **in pieces** and continue where it stopped.

## 2. Building without a Mac

[Flutter's iPhone setup](https://docs.flutter.dev/platform-integration/ios/setup) assumes a Mac. Cloud services rent you one.

| Tool | What it does | Cost |
|---|---|---|
| [Expo EAS](https://expo.dev/pricing) | Builds and sends to stores, from Windows ([docs](https://docs.expo.dev/submit/ios/)) | Free: 15 iPhone + 15 Android builds a month. Then $19/month; $2-4 per iPhone build |
| [Codemagic](https://codemagic.io/pricing/) | Cloud Mac for Capacitor; [makes Apple signing files](https://docs.codemagic.io/yaml-code-signing/signing-ios/) | 250 free minutes a month, then about $0.095 a minute |
| [GitHub Actions](https://docs.github.com/en/billing/reference/actions-runner-pricing) | Cloud Mac, more setup | $0.062 a minute; free allowance ? |
| Ionic Appflow | **Do not start.** [Closed to new customers](https://ionic.io/blog/?p=6282) since 2025 | - |
| [Android emulator](https://developer.android.com/studio/run/emulator) | Android phone on the PC (16 GB memory advised) | Free |
| [TestFlight](https://docs.expo.dev/submit/ios/) | Test on a real iPhone, installed over the internet | In Apple's $99 |
| Expo Go | Quick try for Expo apps. Often [behind in Apple's store](https://expo.dev/changelog/expo-go-and-app-store-may-2026) | Free |
| [Appetize](https://appetize.io/pricing) | iPhone simulator in a browser | 30 free minutes a month, 3 per session; then $59/month |

- A simulator cannot prove background uploads or notifications. A real iPhone is needed before release.
- Codemagic and GitHub need the code in an online repository. Our rule today is "never push". The owner must decide.

## 3. What the stores ask

| | Apple | Google |
|---|---|---|
| Fee | [$99 a year](https://developer.apple.com/programs/whats-included/) | $25 once |
| Review time | [90% under 48 hours](https://developer.apple.com/distribute/app-review/) | No official figure (?) |
| Before first release | Give the reviewer a working demo login | New personal account: [12 testers for 14 days](https://support.google.com/googleplay/android-developer/answer/14151465) |

**Remote control of your own PC** ([Apple rules](https://developer.apple.com/app-store/review/guidelines/))
- Rule 4.2.7 covers apps that mirror the PC's screen. They must stay on the home network. **So never show the PC's screen.** Our app has its own screens and sends data. Then 4.2.7 should not apply (my reading).
- Rule 4.2: a website in a wrapper can be rejected. Uploads, notifications and approvals make it a real app.
- Rule 5.1.2(i): if user data goes to an outside AI, say so and ask permission first.
- The reviewer has no PC of ours. Keep the demo mode.

**Selling credits**
- Apple 3.1.1: credits sold inside the app must use Apple's payment. They may not expire.
- Rule 3.1.3(b): users may spend credits bought on your website, if the app also sells them.
- **US App Store:** buttons and links to web payment are allowed (same rules page). Law-firm and news pages say Apple takes nothing on them now. It has [asked a court for up to 15%](https://techcrunch.com/2026/08/14/apple-proposes-to-take-a-15-cut-of-purchases-made-outside-the-app-store/). The Supreme Court case is still open ([summary](https://technologylaw.fkks.com/post/102mp7y/update-your-app-external-purchase-developments-for-apple-google)). This can change.
- Other countries: mostly no links without a special permission.
- Selling only on the web, with no buy button in the app, is the simplest to build. But Apple's "free companion" rule 3.1.3(f) does not name AI tools. Risk of rejection (?).
- Apple takes [15% under $1M a year](https://developer.apple.com/app-store/small-business-program/) if you enrol.
- **Google** ([June 2026 change](https://android-developers.googleblog.com/2026/06/play-expanded-billing.html); US, UK, Europe): 10% service fee on the first $1M, plus 5% if Google handles the payment. Links to your website are allowed but the 10% still applies. Other countries follow later.

**Accounts**
- Account deletion inside the app is required by [Apple](https://developer.apple.com/app-store/review/guidelines/) (5.1.1(v)). [Google](https://support.google.com/googleplay/android-developer/answer/13327111) also wants a web page for it.
- Sign in with Apple: needed only in practice if you offer Google or other social login (rule 4.8). **Email only: not needed.**

## 4. Accounts and billing

Login services, per month. "Users" means people active that month.

| Service | 100 users | 10,000 users | Note |
|---|---|---|---|
| [Supabase Auth](https://supabase.com/pricing) | $0 | $0 (free to 50,000) | Also gives a database. Paid plan from $25 |
| [Clerk](https://clerk.com/pricing) | $0 | $0 (free to 50,000) | Ready-made screens. Paid $25 |
| [Firebase Auth](https://firebase.google.com/pricing) | $0 | $0 (free to 50,000) | Phone text codes cost extra |
| [Auth0](https://auth0.com/pricing) | $0 | $0 free plan; paid from $700 | Dearest when you outgrow free |

Money taking. **Assumed:** 1 user in 10 pays $20 a month.

| Service | 100 users ($200 sales) | 10,000 users ($20,000 sales) |
|---|---|---|
| [Stripe](https://stripe.com/pricing) web, US cards (2.9% + 30c, +0.7% subscriptions) | about $10 | about $1,020 |
| Apple or Google in-app (about 15%) | about $30 | about $3,000 |
| [RevenueCat](https://www.revenuecat.com/pricing/) (tracks store purchases; extra to the above) | $0 | about $200 (free under $2,500, then 1%) |

Taxes are not in these figures.

## One problem outside the question, but large

Anthropic [does not allow](https://code.claude.com/docs/en/agent-sdk/overview) other developers to offer Claude.ai login or plan limits in their products without approval. The owner's subscription is for his own testing. Customers will need API keys (theirs or ours, paid per use).

## The road I would take

**Capacitor.** It keeps the page we have. Move to Expo only if step 2 fails.

Times are my rough guesses of AI working time. They do not include waiting for the owner or the stores.

| Step | What | Time | Money |
|---|---|---|---|
| 1 | Pick the design. Page talks to the real PC on home Wi-Fi | 3-6 hours | $0 |
| 2 | **The hard test:** wrap in Capacitor, run on Android emulator and a real Android phone, send a 2 GB file with the screen off; PC takes pieces | 3-8 hours | $0 (phone borrowed or owned) |
| 3 | iPhone build on Codemagic, same test through TestFlight | 3-6 hours | $99 a year; an iPhone |
| 4 | Work from home: a small relay server between phone and PC, pairing, safety. Free Cloudflare tunnels cap one request at [100 MB](https://developers.cloudflare.com/workers/platform/limits/), so pieces again | 1-3 days | about $5-25 a month, plus a web address (?) |
| 5 | Notifications through Apple and Google | 3-6 hours | $0 |
| 6 | Accounts (Supabase), account deletion | 1 day | $0 to start |
| 7 | Payment: web first with a US link; store purchase after | 1-3 days | Stripe fees |
| 8 | Release: testers, store pages, privacy policy | 1 day, then 2-4 weeks of waiting | $25 |

Start the Google account and find the 12 testers early. That wait cannot be shortened.

Before selling, have a lawyer read the privacy policy and terms.
