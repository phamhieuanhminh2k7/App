# How Claude does it on the phone

Read 23 December 2026, from web pages only. I did not try any app. **NC** = not confirmed. Bug reports are single users and may be fixed.

## 1. Notifications

**When (Claude Code, computer linked to phone):** a long task finishes, or Claude needs a decision. You can also ask: "notify me when the tests finish". [Docs](https://code.claude.com/docs/en/remote-control#mobile-push-notifications)

**Settings:** two on/off switches, set on the computer: "Claude decides" and "actions required" (permissions and questions). Nothing finer. No phone alert while you are typing at the computer.

**What it says** (from bug reports):
- "Claude needs your permission: Bash" (Bash = the tool it wants). [Report](https://github.com/anthropics/claude-code/issues/106486)
- "Session needs your input", without the question or its choices. [Request](https://github.com/anthropics/claude-code/issues/95391)

**Buttons:** long-press a permission alert on iPhone and you should see Approve, Deny, Deny with comment. One report says Approve went missing. [Report](https://github.com/anthropics/claude-code/issues/106486) Question choices cannot be answered from the alert.

**Tapping:** opens the app. Whether it lands on the exact card: NC.

**Grouping:** NC. Old alerts stay after you answered on the computer. [Report](https://github.com/anthropics/claude-code/issues/76900) Some alerts never arrive, or arrive silent. [Report](https://github.com/anthropics/claude-code/issues/30592), [report](https://github.com/anthropics/claude-code/issues/99792)

**Ordinary chat and research:** third-party guides say you can be told when a reply or research is ready. [Guide](https://www.aidonenow.com/blog/notified-when-claude-responds) Exact wording: NC.

**Lock screen:** users see a "Claude is thinking" status in the iPhone's top island, with a progress bar and stop button, for chat replies, not Claude Code. [Report](https://github.com/anthropics/claude-code/issues/101173) There are also home and lock screen widgets the user asks Claude to make (beta). [Changelog](https://claude.com/changelog/home-screen-widgets-from-claude)

## 2. The moving parts

| Part | What is known |
|---|---|
| Thinking | The word "Thinking" with a timer. Above the answer, a section you tap open to read a summary. [Help](https://support.claude.com/en/articles/10574485-using-extended-thinking) |
| Question with choices | Tappable options at the bottom of the chat: one choice, several, or ranking. You can always type instead. [Help](https://support.claude.com/en/articles/13641943-visual-and-interactive-content) |
| Question in Claude Code | Tapping a choice jumps straight to the next question. The text is very large and the explanations of choices are hidden. [Report](https://github.com/anthropics/claude-code/issues/111553) |
| Permission card | Stacked buttons: Allow once, Allow for session, Deny. Too small and close; no undo. [Report](https://github.com/anthropics/claude-code/issues/28569) Another: the card popped up under a typing thumb and was denied by accident. [Report](https://claudeissues.com/issue/67644-mobile-permission-prompt-appears-under-finger-while-typing-accidental-deny-taps) |
| Haptics (small buzz) | A haptic setting arrived in 2024, mainly for moving between screens. Screens slide left and right. [Article](https://www.testingcatalog.com/claude-ai-mobile-update-brings-smoother-navigation-haptic-feedback-and-more/) |
| New look | Rolling out on iPhone since 20 November 2026: new message box, icon tab bar. [Changelog](https://claude.com/changelog/claude-for-ios-design-refresh) |

**NC:** the states and timing of the spark, how streamed text fades in, how tool lines collapse, how an answered card looks, how sheets move. No source describes them. To copy the feel exactly, someone must screen-record the real app.

## 3. Claude Code on the phone

- **Sessions:** a "Code" tab with a list, picked by name. [Docs](https://code.claude.com/docs/en/mobile)
- **Where work runs:** on your computer. It must stay on. The phone is "a window into that local session". [Docs](https://code.claude.com/docs/en/remote-control)
- **In step:** you can type from the computer, browser or phone; all show the same talk.
- **Answering:** permission prompts and questions wait until answered.
- **Sending:** photos and files, with or without words. Claude sees photos directly. If one fails, the message still goes, with a note like "1 of 3 attachments did not arrive".
- **Voice:** a microphone in the message box; a voice call button if you have it.
- **Cannot:** some typed commands; switching off all permission checks. No alerts or limits you set per event.

## 4. Others, briefly

**ChatGPT**
- Alerts: tasks notify by push, email, or both. [Help](https://help.openai.com/en/articles/10291617-scheduled-tasks-in-chatgpt)
- Approvals: a task pauses until you approve or decline on screen. Voice "yes" is not accepted. [Help](https://help.openai.com/en/articles/20001275-agentic-tools-in-chatgpt)
- Agent mode: gone. Long jobs are now "Work", and it can be steered by talking. Same page.
- Moving parts and alert wording: NC. Users report alerts not arriving. [Forum](https://community.openai.com/t/chatgpt-scheduled-task-notifications-not-working-for-weeks-no-resolution-from-openai-support/1419023)

**Gemini** (running apps on the phone)
- A live notification follows the job, with "View progress" and "Stop task". [Help](https://support.google.com/pixelphone/answer/16940971)
- It asks you to confirm before things like sending a message.

## What to copy into our app

| Our screen | Copy |
|---|---|
| The talk | One thread, same as the PC. A small "working" mark with a few words and a timer. Details closed until tapped. Typing always stays possible. |
| Decision card | Big choices, one tap, "or write your own" below. Mark the guess. After answering, shrink it to one quiet line with the choice. |
| Approval | Yes and Not yet, with "not yet" opening a place for a note. Say what a yes costs. |
| Sending a file | Attach from the talk, with or without words. Progress per file. Say plainly which one did not arrive, and offer retry. |
| Finished video | One message with the 9:16 preview in it. One alert only. |
| Lock screen | Put the question itself in the alert ("Which opening? A or B"). Yes / Not yet on long-press. Tapping opens that exact card. Remove it once answered anywhere. One live line for a video being made, not many alerts. |
| Settings | Two switches: "needs you" and "video ready". On the phone, not the PC. |

The lock screen row also answers the complaints above; only the long-press buttons are Claude's own.

## What not to copy

- A vague alert ("Session needs your input").
- A card that jumps on when you tap a choice, before you read it.
- Huge question text.
- Small stacked buttons with Deny touching Allow, and no undo.
- A card appearing under the thumb while typing. Wait a moment before it accepts taps.
- A permission card for every small step.
- A permanent "thinking" banner you cannot switch off.
- Trusting the alert to arrive. The talk must show everything waiting even with no alert.
