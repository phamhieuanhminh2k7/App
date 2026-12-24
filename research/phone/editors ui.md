# How video editors design desktop and phone (2026-12-23)

For the phone app in `phone/SPEC.md`. All from web pages, read today. No app was installed or tried.
"(?)" means not confirmed. No source states panel proportions, type sizes or colour codes for any product here. All are dark as far as is commonly known (?).

## The products side by side

| Product | Desktop layout | Phone or tablet | Keeps / drops | Phone to desktop |
|---|---|---|---|---|
| CapCut | Media top left, player top middle, inspector top right, timeline full width at bottom. Top bar: name, Export ([tutorial](https://www.capcut.com/resource/capcut-desktop-tutorial)) | Simpler timeline at the bottom, tools under it (?) | Some audio, text, mask and export tools differ ([CapCut](https://www.capcut.com/create/mobile-vs-desktop-video-editing)) | Same account, cloud "Space"; log in by scanning a QR code on the PC ([help](https://www.capcut.com/help/link-capcut-mobile-and-pc-account)) |
| DaVinci Resolve | One screen per job, chosen in a bottom bar: Media, Cut, Edit, Color, Deliver and more ([overview](https://www.tourboxtech.com/en/news/davinci-resolve-pages-explained.html)) | iPad only. Fewer pages, mainly Cut and Color ([App Store](https://apps.apple.com/us/app/davinci-resolve-for-ipad/id1581363826)) | Same project files; some menus and tools missing ([review](https://www.provideocoalition.com/kicking-the-tires-resolve-for-ipad/)) | Blackmagic Cloud or project file |
| Premiere | Top bar Import / Edit / Export, then panels ([Adobe](https://blog.adobe.com/en/publish/2021/06/22/premiere-pro-gets-a-cutting-edge-refresh-for-todays-creator)) | iPhone: portrait, multi-track timeline, tap a clip to get its tools ([review](https://www.videomaker.com/?p=73144237), [TechRadar](https://www.techradar.com/pro/software-services/adobe-premiere-iphone-video-editing-app-review)) | Drops full colour panel; users miss keyframes and precision | "Send a copy to desktop" through Adobe cloud; shows file count and size first; one way, no later sync ([Adobe](https://helpx.adobe.com/premiere/mobile/export-files/send-projects-to-premiere-on-desktop.html)). One user got media but no timeline ([thread](https://community.adobe.com/questions-489/has-mobile-to-premiere-pro-timeline-sync-been-removed-only-media-files-are-syncing-missing-otio-1557526)) |
| Final Cut | Mac: browser, viewer, inspector, timeline | iPad: viewer on top, timeline at bottom, browser that can hide, inspector on the left on demand, a jog wheel for fine moves ([Apple](https://support.apple.com/guide/final-cut-pro-ipad/edit-screen-dev3de99654f/ipados), [jog wheel](https://support.apple.com/en-al/guide/final-cut-pro-ipad/dev06c7d60ae/ipados)) | Mac has extra mask and colour tools | AirDrop or Files; Mac imports the project ([Apple](https://support.apple.com/guide/final-cut-pro-ipad/export-or-share-dev8ce20673a/ipados)) |
| Descript | Script (text), canvas (picture), timeline, side panel with files, properties and an AI helper; panels can be moved ([help](https://help.descript.com/descript-tour/the-editor-interface.md)) | No full phone editor found (?) | - | A QR code to send files from the phone into the project (a test feature, [help index](https://help.descript.com/llms.txt)) (?) |
| LumaFusion | No desktop version | iPad and iPhone; panels can be resized ([App Store](https://apps.apple.com/us/app/lumafusion/id1062022008)) | 6 or more tracks | Sends a Final Cut file plus media to a Mac ([TechRadar](https://www.techradar.com/pro/software-services/lumafusion-review)) |
| Frame.io | Web: files, player, comments | Home with projects; player with comments in a sheet below ([Frame.io](https://blog.frame.io/2024/05/07/frame-io-v4-beta-feature-focus-mobile-app/)) | Keeps review; no editing; on iOS no range comments ([help](https://help.frame.io/en/articles/9105536-commenting-and-the-player-page-on-the-ios-app)) | Uploads into the shared cloud project |
| OpusClip (AI) | Web: results list of clips | Make a project, watch clips, edit captions and transcript ([page](https://www.opus.pro/mobile-app)) | Light editing only | Cloud account |
| Captions (AI) | Desktop editor added to a phone-first app ([site](https://mirage.app/captions/download)) | The main product | - | Cloud account |
| Runway (AI) | Web | iOS app ([App Store](https://apps.apple.com/us/app/runwayml/id1665024375)). Layout and alerts not confirmed (?) | - | Cloud account |

## Beginner mode and pro mode

| Product | How |
|---|---|
| Resolve | No switch. The fast page (Cut) sits beside the full page (Edit), same timeline. |
| Premiere | No switch. Named workspaces rearrange the panels. Old users disliked the simpler top bar ([forum](https://community.adobe.com/t5/premiere-pro-discussions/discuss-the-premiere-pro-22-3-ui-changes-import-export-and-header-bar/td-p/12876328/page/21)). |
| CapCut | No switch. Settings for a clip appear only after you pick it. |
| Descript | Start in the text; drop to the timeline for precision. |

So: none seen uses a "beginner mode". Depth is one tap away, not hidden in another app.

## Review and approval on a phone (Frame.io)

- A thumbnail opens the player. Play is bottom left; a scrub line under the picture ([help](https://help.frame.io/en/articles/9105536-commenting-and-the-player-page-on-the-ios-app)).
- Typing a comment pauses the video and pins it to that frame. Tapping a comment jumps to the frame.
- You can draw on the frame. The original file is not changed.
- Comments sort by time, age, person or completed.
- Approval is a **Status** field changed right in the player ([Frame.io](https://blog.frame.io/2024/05/07/frame-io-v4-beta-feature-focus-mobile-app/)).
- Notices: an unread count; many comments on one video fold into one line, with a thumbnail ([help](https://help.frame.io/en/articles/9105374-in-app-notifications)). Push and email are set separately, and each project can be muted ([help](https://help.frame.io/en/articles/9958555-push-notifications-on-the-ios-app)).

## Long jobs: progress and notice

| Product | What it does |
|---|---|
| Final Cut iPad | Export goes on while you use other apps (only M3 iPads or newer, iPadOS 26). The store page says progress shows on the lock screen as a "Live Activity" ([App Store](https://apps.apple.com/us/app/-/id1631624924)) (?) |
| Resolve iPad | Background render on M4 iPads or newer ([App Store](https://apps.apple.com/us/app/davinci-resolve-for-ipad/id1581363826)). Desktop: no phone alert found (?) |
| Premiere | Export-finished push to a phone is still a user request ([request](https://community.adobe.com/feature-requests-507/mobile-push-notification-when-a-render-export-finishes-1628866)) |
| OpusClip | Progress ring, state on the project card, notice when done ([showcase](https://screensdesign.com/showcase/opusclip-ai-video-clipping)). A user reported a job stuck at 45% ([reviews](https://au.trustpilot.com/review/opus.pro?page=5)) |
| Claude Code Remote Control | The PC does the work; the phone chats, sends files and photos, and gets a push when a task ends or a decision is needed. It reconnects after the PC sleeps ([docs](https://code.claude.com/docs/en/remote-control.md)). This is the closest thing to our app. |

Apple's lock-screen progress (Live Activities) is for jobs with a clear start and end, up to 8 hours, and has been described by Apple as display-first ([guide](https://developer.apple.com/design/human-interface-guidelines/live-activities)). Whether buttons work there today I did not confirm (?). Uploads from an iPhone can stop when an app is left, unless it is built for background upload ([user report](https://forum.blackmagicdesign.com/viewtopic.php?p=1137826)).

## Patterns that mark a tool as professional

(My reading of the sources, not a claim any of them makes.)

| Pattern | From |
|---|---|
| A fixed layout: each thing always in the same place | CapCut desktop, Final Cut |
| One screen per stage of work, with a bar to move between stages | Resolve, Premiere |
| The whole video and a close-up visible together | Resolve's two timelines |
| Details appear for the thing you picked | CapCut, Final Cut, Premiere iPhone |
| Every remark is tied to an exact frame | Frame.io |
| State is a field you can read, sort and change | Frame.io Status |
| You control the workspace and the alerts | Descript panels, Frame.io mutes |
| Exact numbers: timecode, file count, size before sending | Premiere send screen, Frame.io |
| Long work runs without you and reports back | Final Cut iPad, Claude Code |
| Your work can leave the app in a standard file | LumaFusion, Final Cut |

Consumer tools lack most of these. They lead with templates, one big button and a score.

## What this app could take

| Screen | Phone | Desktop | From |
|---|---|---|---|
| Home | A dense list of videos, one row each: small 9:16 thumbnail, name, stage, dot and word for state, credits. Waiting items on top with a count. Filter by project. | The same states and words, so both read as one app. | Frame.io, OpusClip cards |
| A video | Preview on top, then a thin strip of all agents (the whole run) and the working agent opened below (close-up). Tap an agent for its detail. Run/stop low. | Keep preview, timeline and workflow as fixed zones. | Resolve, CapCut |
| A video: notes | Pause, type, and the time is added to the note text ("at 0:07"). Tap it to jump. The data has no time field, so it goes in the words. | Markers on the timeline at those times (later). | Frame.io |
| Inbox | One list, newest waiting first, grouped by video. Approve opens the text or preview first; never approve blind from the row. Keep the cost of a wrong yes beside the button. Answered items stay. | The same list in a side panel. | Frame.io grouping and Status |
| One agent | Chat, with the agent's state, model and credits fixed on top. Reach (this video / kind / always) as a three-part switch by the send button. Attach a photo or frame later. | Same chat, same switch. | Claude Code |
| Upload | Before sending: file count, total size, which video and need. Per-file bar, speed, retry. Say plainly when the PC is asleep and hold the files. | A "from phone" mark on arrived files; a drop notice. | Premiere send, Descript QR |
| Account | PC state, last seen, limits. Pair by code; add a QR scan later. Alert switches by kind, and mute per project. Credits in tabular figures. | Show the pairing code and QR, and which phones are paired. | CapCut, Frame.io |
| Notices (later) | Push only for: needs you, failed, finished. One running-job line on the lock screen. | - | Claude Code, Final Cut |

## What to avoid

| Mistake | Seen in |
|---|---|
| Phone work that looks synced but is a one-time copy, or arrives incomplete. Say what was sent and confirm what arrived. | Premiere send |
| Files that exist on one device only, so the other shows broken media | CapCut |
| A progress ring stuck at a number with no last-moved time, no stop and no retry | OpusClip report |
| A beloved layout swapped for a simpler one with no way back | Premiere header bar |
| Upload that dies when the screen locks | reported for Blackmagic Camera |
| Comments that vanish or a login that drops | Frame.io store reviews (single users) |
| A "virality score" or other praise-like number; it is the consumer mark | OpusClip |
| Squeezing a desktop timeline onto the phone. The brief already rules it out. | - |

## Not confirmed

Panel sizes, type sizes and colours of every product. CapCut's phone toolbar. Runway's phone app. Premiere's phone workspace page (site refused). Frame.io version compare on the phone (not looked up).
