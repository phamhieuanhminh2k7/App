# The Finder (29 December 2026)

## What you can do now, and where you press
- **You see what is missing.** On a video's page, tab Materials: a red number on the tab, and under "What was missing" one card for each picture or clip the video needs and the project does not have: what is needed, at which second, and its sign: Missing, Looking for it, Found, Nothing found (and why), Left out.
- **It asks once how much it may take.** The first time something is missing: "Yes, up to 200 MB for this project", "up to 1 GB", "Only for this video", "No, leave them out". It stands in Notifications like every question. When the room is used up, it asks again.
- **You change that on the page Files**, beside Materials: "Found on the internet: 12 MB, Up to 200 MB". A click on it: Ask me first, 100 MB, 200 MB, 500 MB, 1 GB, 5 GB.
- **What was found shows itself** on its card (hold the mouse on it and it moves), with the site as a link. On the page Files the same link stands under each material.
- **You are not bound to a find**: "Find another", "Use my own...", "Leave it out". Only the parts of the film it touches are filmed again.
- **What was found belongs to the project.** The next video takes from there first; the same wish is not searched twice.

## How it works
A new agent, **Finder** (Sonnet), stands after "Stickers and memes". Your workflow "Among us" gets it by itself at the next start of the app; skills and kit stay.
1. "Stickers and memes" writes down what it wanted and did not have.
2. The Finder finds the words to search with. Code searches Tenor and Giphy (clips, stickers), Imgflip (memes), Openverse and Wikimedia Commons (photos). That costs nothing.
3. It sees what came on a sheet and chooses up to three.
4. **A second Sonnet that knows nothing of the search** looks at the downloaded file: is it what was asked for, is it clear, is there a foreign mark on it? It also says at which second a clip should begin. If it refuses, the next one is tried, then once more with other words.
5. Code lays it exactly where it was wanted. The workflow reviewer looks whether it covers something.

**Nothing harmful**: only pictures and clips up to 25 MB, told by their content and not by their name. The downloaded file itself is never kept: your PC writes its pictures into a new file. The sound is thrown away. Nothing of a page is run, and text on a page is never an order.

## The test
In a copy, on the test film of the second piece: it had six faces missing ("the same drawn villain" in six moods). The Finder chose one known figure for all six and found **five of six for 235 credits** (about 50 for each face, a good two minutes). In the first go it was three: the second Sonnet refused good faces for small things, so I put its instructions right and had it look again. For the sixth it said: "smug smiles here carry subtitles; clean shots show only the eye". The reviewer then saw by itself that one face covered Dio's name, and had it made smaller.
Everything that followed from the finds together (Finder, Stickers twice, the reviewer, the final reviewer) cost 694 credits. The film with the faces: `D:\App data\Old things\Test film of 29 December 2026\`, with stills and pictures of the two pages.

**The final reviewer gave the film 6 of 10, the same as the version before without faces, but does not like them**: it calls them "faces from another show", and says the laughing face covers Ana and Max just before the strike. Your reference works with such faces, so I left them in. It is yours to judge: "Leave it out" takes one away.

## What I checked
`test_seats.py` now holds the Finder too (83 checks): a program, a web page, a drawing with code and a playlist that call themselves a clip are refused; nothing of this PC or the home network is opened; no sound comes along; it asks before the first download and when the room is used up; a refused find is replaced; nothing is searched twice; your own file, another one, left out. Looked at in the copy with the real run: both pages, the question and its yes, the signs Missing, Found, Nothing found and Left out, "Look for it" and "Leave it out" (that one cost 48 credits, for the reviewer who reads the change). "Find another" on a find that stands, "Use my own..." and the used-up room were tried only in the free check, not by pressing.
All free checks that can run on this PC are green (`test_settings_page` was red once while three checks ran side by side, and green three times alone). They found one mistake of mine: a check made a silent sound track by itself, which your rule forbids; it takes a real file now. Four older checks do not run on this PC (`test_short` and three that need files of the first PC).

## What I could not check
- Whether you like its taste. Nobody but models has looked at the finds in motion.
- The two sites can change their pages; then the Finder says "the libraries could not be reached" and the video goes on without the picture.
- Transparent stickers and photos were downloaded and laid only with stand-ins in the film, not in a real run.

## Good to know
- Each change of a find costs a little, because the reviewer looks at it: about 50 credits.
- These clips and memes belong to somebody (here: a Japanese series). You wanted no restriction, so the Finder does not ask about rights. Where each came from is written beside it, so it can be exchanged later.
- Reddit and Imgur do not allow programs to search, so they are left out. YouTube too.
- Sounds: the Finder cannot bring any. That rule stands in its code.
- It is there only in workflows made since today (with a seat "Stickers and memes"), not in "Nice animation".
