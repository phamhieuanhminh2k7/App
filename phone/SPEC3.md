# The phone app, third round: the owner's own layout (2026-12-23)

Read `SPEC.md` (what the app is, the data, the colours) and `SPEC2.md` (the feeling: easy, few words, large calm
type, short movement; that part STAYS). This page replaces the structure. Designs D and E (one agent talking, folders
`d` and `e`, sheets `d_sheet1.png`, `e_sheet1.png`) were refused: "I think we should go with none ... I don't want the
app to be like one simple agent talking to you. Like, there will be no point of that, right?" Their look and their
pieces (cards, sheets, lock screen, preview, upload) may be reused freely.

## His layout, in his words
"There will be four main buttons at the end, at the bottom of the app. The first one will be profile ... The second
one will be the name of the agent that responsible for manage all the workflow ... it will play roles as an
assistant, and of course this agent will live in the desktop versions too. The third one is the notification. Agents
will send notification to the user phone, and for some decisions the user can go there and choose between two options
to approve or not approve, and or maybe they can choose a different type of options there. The last one will be the
list of project itself ... there will be folder, and there will be the skill itself. Then there will be a folder
which are skill, and there will be projects inside the skill."

## The four places, in this order in the bottom bar
1. **Profile**: the account (name, plan, credits left), the paired PC and whether it is on, theme, sign out. Short.
2. **The assistant, under its own name** (`state.lead.name`, "Lead" in the made-up data; the tab's label IS that
   name). The agent that manages all the workflows. The talk with it (`state.lead.lines`, `do("say")`), sending files
   to the PC from here, its state as a small quiet animation with a few words. A line may point to a video or to a
   notification; it shows as one small tappable row that goes there, NOT as a full decision card: deciding lives in
   Notifications.
3. **Notifications**, with a count on the tab of what still waits: everything agents sent (`state.inbox`), newest
   first, what still waits above what is settled. Each row: which agent, which video, a short title, the time. A
   decision is answered right there: Approve / Not yet for an approval (the text readable on demand), the choices for
   a question (the guess marked), or its own kind of choices (credits, permission). News has nothing to press. An
   answered one stays, quiet, showing what was chosen. This is also what the phone's lock screen shows (`#lock`).
4. **Projects**: folders. Each folder is a skill (`state.projects`: its name, its kind in a few words, how many
   videos). Opening a folder shows the videos made with that skill (`state.videos` of that project) as large 9:16
   tiles with a title and one state word, and a way to start a new video there (name it, send files). Opening a video
   shows: the preview large, ONE progress line while it is being made, what waits for the user in it (rows that go to
   Notifications), and its agents as a plain short list (name, one state word); touching an agent opens a small sheet
   to write it a note with its reach (this video / this kind / always). Nothing more: no credits tables, no materials
   list, no workflow drawing.
Before these: sign in, then pair with the PC (six digits). The app opens on Notifications when something waits,
otherwise on the assistant.

## What you leave
As `SPEC2.md` says (`index.html`, `single.html` self-contained, `NOTES.md`), in your own folder. Hash names: never
`settings`, `sidebar`, `customize`, `upgrade`, `downloads`. `single.html` must work without any query string: it
starts at sign in. Pictures in `shots/` at 390 x 844: lock, signin, pair, notifications, notification-approve,
approve-text-open, notification-question, notification-answered, assistant, assistant-sending-a-file, projects,
folder, new-video, video, video-working, agent-note, profile, plus notifications and folder in the light theme.
Look at each, count the words (about 60 a screen at most), repair at least twice.
