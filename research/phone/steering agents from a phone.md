# Steering agents from a phone

Read 2026-12-23. From web pages; no app was tried. "NC" = not confirmed (I did not find it, or only a weak source says it). Numbers like [1] point to the links at the end.

## 1. What each product does

### First screen, and telling many agents apart

| Product | First screen | Several agents at once |
|---|---|---|
| Claude app (Claude Code) | A Code tab with a session list and your computers [1][2] | By name; an automatic name if you give none [2]. Projects group work by state: review, "Waiting on you", working [3] |
| Codex in ChatGPT | Live threads from your computer [4]. Exact first screen NC | Thread list [4] |
| Cursor | An inbox of agents from phone, desktop and web [5] | Up to 8 on the iPhone lock screen [5] |
| Devin | A "Needs" section for decisions [6]. Exact first screen NC | Each "Bot" has its own chat; on the web, all sessions in list or gallery [7] |
| GitHub Mobile | A notification inbox, and a Copilot tab [8][9] | Same session list and pins as web [9] |
| Linear | Inbox, with a Priority tab [10]; agent sessions under My Issues [11] | Each issue shows its session status [11] |
| Replit | A prompt box and recent projects [12] | Swipe between Agent, Tools and Tasks [12] |
| Manus | NC | NC |
| Frame.io (video review) | Projects and notifications [13][14] | Not an agent tool |
| Superhuman | Inbox split into sections [15] | Not an agent tool |
| Notion | Tabs: Home, AI chats, meetings, inbox (NC, one blog) [16] | NC |
| Slack approvals | A message with buttons in a channel [17] | By channel or thread |
| Vercel, Netlify | I found no official deploy app. Outside apps offer redeploy, promote, roll back [18][19] | Not an agent tool |

### Requests, answers and context

| Product | How a request appears and is answered | Context shown |
|---|---|---|
| Claude app | Permission prompts and questions wait inside the session until answered [20]. Buttons on the notification itself: NC | The conversation, and a view of changed code [20] |
| Codex | Approve commands, answer questions [4] | Screenshots, terminal output, test results, code changes [4] |
| Cursor | "Needs input" push [21]. One user report: a question popup did not show on iOS [22] | Changed files and pull request checks [5] |
| Devin | Cards by type: Decision (options, one marked recommended), Permission (approve or reject), Review, Report. You may also reply in words, snooze or dismiss [7] | A new-access card states what approving will share [7] |
| GitHub | Asks before tool calls that need it [9]. How the card looks: NC | Session log view [23] |
| Linear | Review changes and tap a line to comment on it [11] | The changed lines, sometimes grouped with explanations [11] |
| Replit | "Plan ready for review" with a Review button (web docs; phone NC) [24] | The task plan [24] |
| Frame.io | Set Status or Rating in the player [13]; comment on an exact frame [25] | The video itself, with drawn notes [13] |
| Slack | Approve and Deny buttons; the app must update the message itself afterwards [17] | Whatever the sender puts in |

### Feedback, standing rules, alerts, limits

| Product | Feedback and standing rules | What buzzes the phone | Deliberately not on the phone |
|---|---|---|---|
| Claude app | Chat in the session. Projects have written instructions (edited on web or desktop, or by asking Claude) and memory files [3] | Task done or decision needed; two on/off switches, nothing finer. Silent while you type at the computer [20] | Skipping all permissions [2] |
| Codex | Chat; change model [4] | NC in the official post | No agent runs on the phone itself [4] |
| Cursor | Follow-up messages [21] | Every finished turn [5]; needs input, ready to review [21] | Editor, terminal, files, rules, skills, billing, setup [5] |
| Devin | Proposes knowledge from your chat; you edit, save or dismiss it. Each has a "when to use this" line [26] | When it needs input [6] | NC |
| GitHub | Follow-ups, voice, attach image [9] | Mentions, reviews, deploy approvals; working hours [27]. Live status: working, waiting for you, idle, finished [23] | NC |
| Linear | Line comments go to the agent [11] | Priority tab separates what needs you [10] | NC |
| Replit | Chat | Needs input, finished, billing; lock screen progress [12] | Building native phone apps [12] |
| Manus | Offers "knowledge suggestions" to accept (old third-party guide) [28] | Task complete [29] | NC |
| Frame.io | Frame comments | Chosen per project; push or email digest [14] | Ranged comments on iPhone [25] |
| Superhuman | No agents | You pick which inbox sections notify [15] | NC |

### What users complain about

Single user reports. Some may be fixed.

| Product | Complaint |
|---|---|
| Claude app | Alerts never arrive [30]. Old alerts stay after you answered on the computer [31]. You cannot type while a permission prompt is open; "deny" just brings the next one. One user got about 40 in a row [32]. Some sub-agent prompts never reach the phone [33] |
| Codex | Push alerts not delivered on iOS [34]; phone and computer lose each other [35] |
| Cursor | Some agents missing from the phone inbox [36] |
| Frame.io | Slow, failing phone uploads (an old review, 2020) [13] |
| Replit | Cost, especially when the agent loops (blogs) [37] |

## 2. Patterns worth taking

| Pattern | Source | Screen |
|---|---|---|
| "Waiting on you" comes first, above working and done | [3][6] | home |
| One inbox with fixed card types: approve, question, permission, warning, missing material, news | Devin [7] | inbox |
| Show the guess as a marked choice, and always allow an answer in your own words | [7] | inbox |
| The card says what a yes will do or share. Our `cost` field does this | [7] | inbox |
| Snooze ("not now") and dismiss, apart from yes and no | [7][10] | inbox |
| Split "needs me" from news; only the first buzzes | [10][15] | inbox, account |
| One live status per video: working, waiting for you, finished, updated in place instead of many alerts | [23][21] | home, lock screen later |
| Remove the alert once answered anywhere | from complaint [31] | inbox |
| Type and Stop stay available while a card is open; "reject all and stop" | [32] | inbox, one agent |
| The video is the context: watch it on the card, pin a note to a moment | Frame.io [13][25] | a video (our data has no moments yet) |
| A note becomes a rule only when you say so; show its text and "when it applies"; editable | [26] | one agent |
| One place to read and delete everything an agent remembers | [3][7] | one agent |
| Say whether the PC is on, asleep or off. A lost link does not mean the work stopped | [38] | account, home |
| Uploads show progress per file and can be retried | from [13] | upload |
| Keep setup and building on the computer | [5] | account |
| Quiet hours | [27] | account |

## 3. Mistakes to avoid

| Mistake | Why | Source |
|---|---|---|
| Asking for a yes too often | Users approve 93% of Claude Code prompts; Anthropic says people stop paying attention | [39] |
| One small prompt after another | Forces the user to give up the task | [32] |
| Trusting the push to arrive | The inbox must be complete even with no alert | [30][34] |
| Buzzing at every finished step | Cursor's docs say it pushes after each turn. An outside page says August release notes removed it (NC; test it) | [5][40] |
| An "always allow" that behaves differently on the phone | A report of errors after tapping it | [41] |
| A card that fails to draw | The session looks frozen while the computer waits | [42] |
| Phone list not matching the computer list | Users think work is lost | [36] |
| Telling the user nothing when the PC sleeps | The work runs on the PC, so the phone goes blind | [20] |

## 4. Open questions these products have not solved

1. **Too many notifications.** Most offer on/off switches or categories. None I read decides from how urgent the wait is.
2. **Approving without enough context.** A small screen invites a quick yes. For video, a user can approve a script or clip without watching it all. Should the button wait until it was opened?
3. **A note taken as a rule for everything.** Devin suggests rules and you confirm; Claude Projects saves some preferences on its own [3]. Neither shows clearly what a rule will change before you save it. Our "this video / this kind / always" choice is more direct. What should the default be? (My view: this video.)
4. **Undoing a rule.** How does the user learn that an old rule caused today's bad result? NC anywhere.
5. **Two places answering at once.** Phone and PC may both answer one card. We need "already answered" and the answer given.
6. **Cost of a yes.** I found no product that shows the price of an approval on the card. We can.
7. **Offline answers.** If the PC is asleep, is an answer kept and sent later, or refused? NC anywhere.

## Sources
1. https://code.claude.com/docs/en/remote-control#start-a-new-session-from-your-phone-or-browser
2. https://code.claude.com/docs/en/mobile
3. https://code.claude.com/docs/en/claude-projects
4. https://openai.com/index/work-with-codex-from-anywhere/ (May preview: Mac host; Windows "coming soon")
5. https://docs.grok.com/build/agents-window/cloud-agent/mobile.md (Cursor's docs now redirect here)
6. https://techcrunch.com/2026/12/22/cognition-brings-its-ai-coding-agent-devin-to-iphone-and-ipad/
7. https://docs.devin.ai/work-with-devin/bots
8. https://docs.github.com/en/get-started/using-github/github-mobile
9. https://blog.github.com/changelog/2026-10-28-work-from-anywhere-with-a-new-connected-copilot-cloud-experience/
10. https://linear.app/docs/inbox
11. https://linear.app/changelog/2026-07-30-coding-sessions-on-mobile
12. https://docs.replit.com/platforms/mobile-app
13. https://apps.apple.com/us/app/frame-io/id1056295002
14. https://help.frame.io/en/articles/9958555-push-notifications-on-the-ios-app
15. https://help.superhuman.com/hc/en-us/articles/44790851872019-Email-Notifications
16. https://matthiasfrank.de/en/notion-updates/
17. https://docs.slack.dev/messaging/creating-interactive-messages/
18. https://apps.apple.com/us/app/rev-for-vercel/id6740740427
19. https://netli.fyi/netlify-mobile-app
20. https://code.claude.com/docs/en/remote-control
21. https://cursor.com/blog/ios-mobile-app
22. https://forum.cursor.com/t/ios-ask-question-doesn-t-work/170755
23. https://blog.github.com/changelog/2026-07-08-github-mobile-live-notifications-for-copilot-cli-sessions/
24. https://docs.replit.com/core-concepts/agent
25. https://help.frame.io/en/articles/9105536-commenting-and-the-player-page-on-the-ios-app
26. https://docs.devin.ai/product-guides/knowledge (the page says Knowledge is moving to "Skills")
27. https://docs.github.com/en/subscriptions-and-notifications/get-started/configuring-notifications
28. https://note.com/ojigineko/n/na9d8162541ad?hl=en
29. https://apps.apple.com/us/app/manus-ai-agent-automation/id6740909540
30. https://github.com/anthropics/claude-code/issues/96568
31. https://github.com/anthropics/claude-code/issues/76900
32. https://github.com/anthropics/claude-code/issues/89182
33. https://github.com/anthropics/claude-code/issues/84905
34. https://github.com/openai/codex/issues/32908
35. https://github.com/openai/codex/issues/39974
36. https://forum.cursor.com/t/cloud-agents-triggered-by-automations-are-not-visible-in-the-ios-app/168607
37. https://www.eqlo.app/blog/replit-agent-review
38. https://code.claude.com/docs/en/remote-control#troubleshooting
39. https://www.anthropic.com/engineering/claude-code-auto-mode
40. https://pushary.com/cursor-notifications
41. https://github.com/anthropics/claude-code/issues/45942
42. https://github.com/anthropics/claude-code/issues/35637
